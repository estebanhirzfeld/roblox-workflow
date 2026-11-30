"""report_youtube.py: deterministic cross report of a YouTube snapshot against the newest Roblox snapshot (no network, no LLM).

Run:  python3 -I report_youtube.py --data ~/.local/share/roblox-trends [--top 12] [--json]
A video is matched to a game when the game's normalized name appears in the title as whole words, or when the squashed
name equals one of the title's hashtags (#stealanegg for "Steal An Egg"). Matching is APPROXIMATE text matching: names under
MIN_NAME_CHARS are ignored, and generic names can still collide. Videos that match nothing are reported as "unmatched".
"""
import argparse
import datetime
import glob
import json
import os
import re
import sys

MIN_NAME_CHARS = 6
# Words that name a kind of game, not a game: a game whose name is only these cannot be told apart in a title.
GENERIC = {"tycoon", "simulator", "sim", "obby", "horror", "roleplay", "rp", "game", "games", "roblox", "the", "of", "and", "world", "city", "town", "battle", "tower", "defense", "survival", "adventure", "story", "update", "new", "fun", "race", "shooter", "fighting", "clicker", "life"}
MIN_AGE_DAYS = 0.5  # views per day never divides by less than half a day


def norm(text):
    return re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]|[^\w\s']", " ", text or "")).strip().lower()


def squash(text):
    return re.sub(r"[^a-z0-9]", "", norm(text))


def parse_ts(text):
    return datetime.datetime.fromisoformat(text.replace("Z", "+00:00"))


def latest(data, pattern):
    files = sorted(glob.glob(os.path.join(os.path.expanduser(data), pattern)))
    return json.load(open(files[-1])) if files else None


def game_index(roblox):
    index = {}
    for d in roblox["details"].values():
        n = norm(d.get("name"))
        if len(n) >= MIN_NAME_CHARS and not set(n.split()) <= GENERIC:
            index[n] = {"name": d.get("name"), "playing": d.get("playing") or 0, "genre": d.get("genre")}
    return index


def match(video, index):
    title = norm(video["title"])
    tags = {squash(t) for t in re.findall(r"#(\w+)", video["title"].lower())}
    found = []
    for n, g in index.items():
        if re.search(r"\b" + re.escape(n) + r"\b", title) or squash(n) in tags:
            found.append(g["name"])
    return sorted(set(found))


def build(yt, roblox):
    now = parse_ts(yt["collectedAt"])
    index = game_index(roblox)
    games, unmatched, rows = {}, [], []
    for vid, v in sorted(yt["videos"].items()):
        try:
            age = max((now - parse_ts(v["publishedAt"])).total_seconds() / 86400, MIN_AGE_DAYS)
        except (KeyError, TypeError, ValueError):
            age = None  # missing or malformed date: no velocity for this video
        row = {"id": vid, "title": v["title"], "channel": v["channelTitle"], "channelId": v.get("channelId") or v["channelTitle"], "views": v["views"], "likes": v["likes"], "ageDays": round(age, 1) if age else None,
               "viewsPerDay": round(v["views"] / age) if age else None, "short": "#short" in v["title"].lower()}
        hit = match(v, index)
        row["games"] = hit
        rows.append(row)
        if hit:
            for g in hit:
                e = games.setdefault(g, {"game": g, "videos": 0, "views": 0, "channels": set(), "playing": next(x["playing"] for x in index.values() if x["name"] == g)})
                e["videos"] += 1
                e["views"] += v["views"]
                e["channels"].add(v["channelTitle"])
        else:
            unmatched.append(row)
    game_rows = sorted(({**e, "channels": len(e["channels"])} for e in games.values()), key=lambda e: (-e["views"], e["game"]))
    total_views = sum(r["views"] for r in rows) or 1
    by_channel = {}
    for r in rows:
        by_channel[r["channelId"]] = by_channel.get(r["channelId"], 0) + r["views"]
    top_channels = sorted(by_channel.items(), key=lambda kv: (-kv[1], kv[0]))[:5]
    return {
        "collectedAt": yt["collectedAt"], "robloxSnapshot": roblox["collectedAt"], "videos": len(rows), "windowDays": yt["windowDays"],
        "matchedVideos": sum(1 for r in rows if r["games"]), "matchedSharePct": round(sum(1 for r in rows if r["games"]) / max(len(rows), 1) * 100, 1),
        "shortsHashtagSharePct": round(sum(1 for r in rows if r["short"]) / max(len(rows), 1) * 100, 1),
        "top5ChannelsSharePct": round(sum(v for _, v in top_channels) / total_views * 100, 1),
        "games": game_rows,
        "fastestUnmatched": sorted(unmatched, key=lambda r: (-(r["viewsPerDay"] or 0), r["id"]))[:10],
        "caveat": "Approximate title/hashtag matching; unmatched videos are mostly skits or stories that name no game.",
    }


def render(rep, top):
    out = [f"# YouTube x Roblox ({rep['collectedAt']}, Roblox snapshot {rep['robloxSnapshot']})",
           f"{rep['videos']} videos in {rep['windowDays']} d; {rep['matchedVideos']} matched to a game ({rep['matchedSharePct']}%); titles tagged #short(s) {rep['shortsHashtagSharePct']}%; top-5 channels hold {rep['top5ChannelsSharePct']}% of views.", rep["caveat"], "", "## Games by YouTube views"]
    for g in rep["games"][:top]:
        out.append(f"- {g['game']}: {g['videos']} videos, {g['views']} views, {g['channels']} channels; {g['playing']} playing now")
    if not rep["games"]:
        out.append("- none matched")
    out += ["", "## Fastest videos naming no game (views per day)"]
    for r in rep["fastestUnmatched"][:top]:
        out.append(f"- {r['viewsPerDay']}/day, {r['views']} views, {r['channel']}: {r['title'][:80]}")
    return "\n".join(out)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", required=True)
    p.add_argument("--top", type=int, default=12)
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    yt, rb = latest(a.data, "youtube/*/*.json"), latest(a.data, "2*/*.json")
    if not yt or not rb:
        print("need a youtube snapshot (collect_youtube.py) and a roblox snapshot (collect.py)", file=sys.stderr)
        return 2
    rep = build(yt, rb)
    print(json.dumps(rep, indent=1, sort_keys=True, default=list) if a.json else render(rep, a.top))
    return 0


if __name__ == "__main__":
    sys.exit(main())
