"""collect.py: deterministic snapshot of Roblox discovery data (public endpoints, no key, no LLM).

Run:  python3 -I collect.py --out ~/.local/share/roblox-trends [--sorts top-trending up-and-coming ...] [--sleep 1.0]
Writes <out>/<YYYY-MM-DD>/<HHMMSS>.json. Same responses -> byte-identical file (sorted keys, no extra clock reads
except the timestamp, which --now can pin). Low volume by design: ~15 requests per snapshot, sleeps between them.
Exit codes: 0 ok, 1 a request kept failing after retries, 2 bad arguments.
"""
import argparse
import datetime
import json
import os
import sys
import time
import urllib.error
import urllib.request
import uuid

UA = "roblox-workflow-trends/0.1 (research, low volume)"
EXPLORE = "https://apis.roblox.com/explore-api/v1"
GAMES = "https://games.roblox.com/v1/games"
DEFAULT_SORTS = ["top-trending", "up-and-coming", "top-playing-now", "top-revisited", "fun-with-friends"]
BATCH = 50


def fetch(url, sleep, retries=4):
    """GET JSON with polite retry on 429/5xx. Raises RuntimeError after the last attempt."""
    delay = 2.0
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                body = json.load(resp)
            time.sleep(sleep)
            return body
        except urllib.error.HTTPError as err:
            if err.code in (429, 500, 502, 503, 504) and attempt < retries:
                retry_after = err.headers.get("Retry-After")
                time.sleep(float(retry_after) if retry_after and retry_after.isdigit() else delay)
                delay *= 2
                continue
            raise RuntimeError(f"HTTP {err.code} for {url}") from err
        except (urllib.error.URLError, TimeoutError) as err:
            if attempt < retries:
                time.sleep(delay)
                delay *= 2
                continue
            raise RuntimeError(f"network error for {url}: {err}") from err
    raise RuntimeError(f"unreachable: {url}")


def collect(sorts, sleep, getter=fetch):
    session = str(uuid.uuid4())
    listed = getter(f"{EXPLORE}/get-sorts?sessionId={session}&device=computer&country=all", sleep)
    available = {s.get("sortId"): s.get("sortDisplayName", "") for s in listed.get("sorts", [])}
    ranked, universes = {}, []
    for sort_id in sorts:
        if sort_id not in available:
            ranked[sort_id] = {"error": "sort not offered today", "games": []}
            continue
        content = getter(f"{EXPLORE}/get-sort-content?sessionId={session}&sortId={sort_id}&device=computer&country=all", sleep)
        games = []
        for rank, g in enumerate(content.get("games", []), start=1):
            games.append(
                {
                    "rank": rank,
                    "universeId": g.get("universeId"),
                    "rootPlaceId": g.get("rootPlaceId"),
                    "name": g.get("name"),
                    "playerCount": g.get("playerCount"),
                    "totalUpVotes": g.get("totalUpVotes"),
                    "totalDownVotes": g.get("totalDownVotes"),
                    "genreL1": g.get("genreL1"),
                    "contentMaturity": g.get("contentMaturity"),
                    "isSponsored": g.get("isSponsored"),
                }
            )
            if g.get("universeId") not in universes:
                universes.append(g.get("universeId"))
        ranked[sort_id] = {"displayName": available[sort_id], "games": games}
    details, votes = {}, {}
    for i in range(0, len(universes), BATCH):
        ids = ",".join(str(u) for u in universes[i : i + BATCH])
        for d in getter(f"{GAMES}?universeIds={ids}", sleep).get("data", []):
            details[str(d["id"])] = {
                k: d.get(k)
                for k in ("name", "playing", "visits", "favoritedCount", "genre", "created", "updated", "maxPlayers", "price", "creator")
            }
        for v in getter(f"{GAMES}/votes?universeIds={ids}", sleep).get("data", []):
            votes[str(v["id"])] = {"up": v.get("upVotes"), "down": v.get("downVotes")}
    return {"schema": 1, "sorts": ranked, "details": details, "votes": votes}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--sorts", nargs="+", default=DEFAULT_SORTS)
    p.add_argument("--sleep", type=float, default=1.0)
    p.add_argument("--now", help="ISO timestamp to pin (tests)")
    a = p.parse_args()
    now = datetime.datetime.fromisoformat(a.now) if a.now else datetime.datetime.now(datetime.timezone.utc)
    try:
        snap = collect(a.sorts, a.sleep)
    except RuntimeError as err:
        print(f"collect failed: {err}", file=sys.stderr)
        return 1
    snap["collectedAt"] = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    folder = os.path.join(os.path.expanduser(a.out), now.strftime("%Y-%m-%d"))
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, now.strftime("%H%M%S") + ".json")
    with open(path, "w") as f:
        json.dump(snap, f, indent=1, sort_keys=True, ensure_ascii=False)
    print(f"wrote {path} ({len(snap['details'])} games, {len(snap['sorts'])} sorts)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
