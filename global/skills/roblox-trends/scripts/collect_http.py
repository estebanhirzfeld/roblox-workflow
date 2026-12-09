"""collect_http.py: deterministic snapshots from public JSON sources that need no browser.

Run:  python3 -I collect_http.py --out ~/.local/share/roblox-trends --source devforum|rolimons [--sleep 1.0]
Writes <out>/<source>/<YYYY-MM-DD>/<HHMMSS>.json. Same exit codes as collect.py (0 ok, 1 request failed, 2 bad args).
- devforum: top topics (weekly and monthly) from the Roblox Developer Forum (Discourse): what creators ask for and what the platform ships.
- rolimons: the full game list with concurrent players (an independent second count next to the Roblox API).
"""
import argparse
import datetime
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python -I does not add the script dir
from collect import fetch  # noqa: E402

DEVFORUM = "https://devforum.roblox.com"
ROLIMONS = "https://api.rolimons.com/games/v1/gamelist"


def collect_devforum(sleep, getter=fetch):
    out = {}
    for period in ("weekly", "monthly"):
        data = getter(f"{DEVFORUM}/top.json?period={period}", sleep)
        topics = []
        for rank, t in enumerate(data.get("topic_list", {}).get("topics", []), start=1):
            topics.append(
                {
                    "rank": rank,
                    "id": t.get("id"),
                    "title": t.get("title"),
                    "views": t.get("views"),
                    "likes": t.get("like_count"),
                    "posts": t.get("posts_count"),
                    "createdAt": t.get("created_at"),
                    "categoryId": t.get("category_id"),
                    "tags": sorted(x.get("name") if isinstance(x, dict) else str(x) for x in t.get("tags", [])),
                }
            )
        out[period] = topics
    return {"schema": 1, "source": "devforum", "periods": out}


def collect_rolimons(sleep, getter=fetch, keep=500):  # keep=0 stores every game
    data = getter(ROLIMONS, sleep)
    if not data.get("success"):
        raise RuntimeError("rolimons reported success=false")
    games = [{"placeId": pid, "name": v[0], "playing": v[1]} for pid, v in data.get("games", {}).items()]
    games.sort(key=lambda g: (-g["playing"], g["placeId"]))
    return {"schema": 1, "source": "rolimons", "gameCount": data.get("game_count"), "games": games[:keep] if keep else games}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--source", required=True, choices=["devforum", "rolimons"])
    p.add_argument("--sleep", type=float, default=1.0)
    p.add_argument("--keep", type=int, default=500, help="rolimons: store the top N games by players (0 = all ~8000)")
    p.add_argument("--now")
    a = p.parse_args()
    now = datetime.datetime.fromisoformat(a.now) if a.now else datetime.datetime.now(datetime.timezone.utc)
    try:
        snap = collect_devforum(a.sleep) if a.source == "devforum" else collect_rolimons(a.sleep, keep=a.keep)
    except RuntimeError as err:
        print(f"collect failed: {err}", file=sys.stderr)
        return 1
    snap["collectedAt"] = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    folder = os.path.join(os.path.expanduser(a.out), a.source, now.strftime("%Y-%m-%d"))
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, now.strftime("%H%M%S") + ".json")
    with open(path, "w") as f:
        json.dump(snap, f, indent=1, sort_keys=True, ensure_ascii=False)
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
