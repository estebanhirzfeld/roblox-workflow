"""report.py: deterministic analysis of collected snapshots (no network, no LLM). Output is evidence for the model.

Run:  python3 -I report.py --data ~/.local/share/roblox-trends [--top 15] [--json]
Uses the newest snapshot; if an older one exists at least ~6 h earlier it also reports growth between them.
Metrics (all computed here, never by the model): like ratio, age in days, playing, visits, favorites per 1k visits,
growth of concurrent players, genre share of the top, and a fixed-rule BREAKOUT list.
"""
import argparse
import datetime
import glob
import json
import os
import sys

MIN_GAP_HOURS = 6
BREAKOUT_MAX_AGE_DAYS = 90
BREAKOUT_MIN_PLAYING = 3000
BREAKOUT_MIN_LIKE = 0.80


def load(path):
    with open(path) as f:
        return json.load(f)


def parse_ts(text):
    return datetime.datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)


def find_snapshots(data):
    files = sorted(glob.glob(os.path.join(os.path.expanduser(data), "*", "*.json")))
    return files


def age_days(created, now):
    if not created:
        return None
    c = datetime.datetime.fromisoformat(created.replace("Z", "+00:00"))
    return round((now - c).total_seconds() / 86400, 1)


def game_rows(snap):
    now = parse_ts(snap["collectedAt"])
    rows = {}
    for uid, d in snap["details"].items():
        v = snap["votes"].get(uid, {})
        up, down = v.get("up") or 0, v.get("down") or 0
        visits = d.get("visits") or 0
        rows[uid] = {
            "universeId": int(uid),
            "name": d.get("name"),
            "genre": d.get("genre"),
            "playing": d.get("playing") or 0,
            "visits": visits,
            "favorites": d.get("favoritedCount") or 0,
            "likeRatio": round(up / (up + down), 3) if up + down else None,
            "votes": up + down,
            "ageDays": age_days(d.get("created"), now),
            "daysSinceUpdate": age_days(d.get("updated"), now),
            "favPer1kVisits": round(d.get("favoritedCount", 0) / visits * 1000, 2) if visits else None,
            "maxPlayers": d.get("maxPlayers"),
            "sorts": [],
        }
    for sort_id, s in snap["sorts"].items():
        for g in s.get("games", []):
            r = rows.get(str(g["universeId"]))
            if r is not None:
                r["sorts"].append(f"{sort_id}#{g['rank']}")
    for r in rows.values():
        r["sorts"].sort()
    return rows


def build(snap, prev=None):
    rows = game_rows(snap)
    if prev:
        before = {uid: d.get("playing") or 0 for uid, d in prev["details"].items()}
        hours = (parse_ts(snap["collectedAt"]) - parse_ts(prev["collectedAt"])).total_seconds() / 3600
        for uid, r in rows.items():
            if uid in before and before[uid] > 0:
                r["playingGrowthPct"] = round((r["playing"] - before[uid]) / before[uid] * 100, 1)
                r["growthWindowHours"] = round(hours, 1)
    ordered = sorted(rows.values(), key=lambda r: (-r["playing"], r["universeId"]))
    breakout = [
        r
        for r in ordered
        if r["ageDays"] is not None
        and r["ageDays"] <= BREAKOUT_MAX_AGE_DAYS
        and r["playing"] >= BREAKOUT_MIN_PLAYING
        and (r["likeRatio"] or 0) >= BREAKOUT_MIN_LIKE
    ]
    genres = {}
    for r in ordered:
        genres.setdefault(r["genre"] or "unknown", []).append(r["playing"])
    share = sorted(
        ({"genre": g, "games": len(v), "playing": sum(v)} for g, v in genres.items()),
        key=lambda x: (-x["playing"], x["genre"]),
    )
    total = sum(x["playing"] for x in share) or 1
    for x in share:
        x["playingSharePct"] = round(x["playing"] / total * 100, 1)
    return {
        "collectedAt": snap["collectedAt"],
        "comparedWith": prev["collectedAt"] if prev else None,
        "gamesSeen": len(ordered),
        "rules": {"breakout": f"age<={BREAKOUT_MAX_AGE_DAYS}d, playing>={BREAKOUT_MIN_PLAYING}, likeRatio>={BREAKOUT_MIN_LIKE}"},
        "breakout": breakout,
        "genreShare": share,
        "topByPlaying": ordered,
    }


def render(rep, top):
    out = [f"# Roblox trends ({rep['collectedAt']})", f"Games seen: {rep['gamesSeen']}. Growth baseline: {rep['comparedWith'] or 'none (single snapshot)'}.", ""]
    out.append(f"## Breakout ({rep['rules']['breakout']})")
    for r in rep["breakout"][:top]:
        out.append(f"- {r['name']} [{r['genre']}] playing {r['playing']}, like {r['likeRatio']}, age {r['ageDays']}d, fav/1k visits {r['favPer1kVisits']}, {', '.join(r['sorts'])}")
    if not rep["breakout"]:
        out.append("- none")
    out += ["", "## Genre share of concurrent players"]
    for x in rep["genreShare"][:10]:
        out.append(f"- {x['genre']}: {x['playingSharePct']}% ({x['games']} games)")
    out += ["", f"## Top {top} by concurrent players"]
    for r in rep["topByPlaying"][:top]:
        g = f", growth {r['playingGrowthPct']}% in {r['growthWindowHours']}h" if "playingGrowthPct" in r else ""
        out.append(f"- {r['name']} [{r['genre']}] {r['playing']} playing, like {r['likeRatio']}, age {r['ageDays']}d, updated {r['daysSinceUpdate']}d ago{g}")
    return "\n".join(out)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", required=True)
    p.add_argument("--top", type=int, default=15)
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    files = find_snapshots(a.data)
    if not files:
        print("no snapshots: run collect.py first", file=sys.stderr)
        return 2
    snap = load(files[-1])
    prev = None
    for f in reversed(files[:-1]):
        cand = load(f)
        if (parse_ts(snap["collectedAt"]) - parse_ts(cand["collectedAt"])).total_seconds() >= MIN_GAP_HOURS * 3600:
            prev = cand
            break
    rep = build(snap, prev)
    print(json.dumps(rep, indent=1, sort_keys=True) if a.json else render(rep, a.top))
    return 0


if __name__ == "__main__":
    sys.exit(main())
