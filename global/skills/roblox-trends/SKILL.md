---
name: roblox-trends
description: Trigger: what is trending in Roblox, which games or genres work, find ideas, competitor or market research, "tendencias", what to build next. Deterministic collectors snapshot public data to disk; the model only analyzes the evidence and proposes ideas.
---

# Roblox trends (collect deterministically, think with the model)

Split of work: **scripts collect and compute** (no model, same input gives the same output, files on disk); **you read the report and reason** (patterns, gaps, ideas). Never invent numbers: every figure you cite comes from a report or snapshot file, with its snapshot time. Pairs with `roblox-game-ideas`, `roblox-genre-patterns`, `roblox-economy-monetization` and `roblox-gentle-pipeline` stage 1.

## Where data lives
`~/.local/share/roblox-trends/` (override with `--out`). Roblox API snapshots: `<out>/<date>/<time>.json`; other sources: `<out>/<source>/<date>/<time>.json`. Scripts are in this skill's `scripts/` (installed at `~/.agents/skills/roblox-trends/scripts/`). Run them with `python3 -I`.

## Commands
| Goal | Command | Needs |
|---|---|---|
| Roblox discovery snapshot (Top Trending, Up-and-Coming, Top Playing Now, Top Revisited, Fun with Friends): players, votes, visits, favorites, genre, age | `python3 -I scripts/collect.py --out <dir>` (~15 requests, about 30 s) | nothing |
| Analysis of the newest snapshot (breakout list, genre share, growth vs an older snapshot at least 6 h earlier) | `python3 -I scripts/report.py --data <dir> [--top 15] [--json]` | a snapshot |
| Roblox Developer Forum top topics (what the platform ships, what creators ask for) | `python3 -I scripts/collect_http.py --out <dir> --source devforum` | nothing |
| Rolimons game list, an independent second player count for ~8000 games | `python3 -I scripts/collect_http.py --out <dir> --source rolimons` | nothing |
| YouTube videos of the last N days for 8 Roblox queries, with views, likes and comments (official API, about 810 of 10,000 daily quota units) | `YOUTUBE_API_KEY=<key> python3 -I scripts/collect_youtube.py --out <dir> [--days 7] [--query "..."]` | the human's key, exported in THEIR shell; the agent never reads or handles the key, so the human runs this one |
| YouTube x Roblox cross report: videos matched to games by title words and hashtags, views per game, fastest videos naming no game, shorts share, channel concentration | `python3 -I scripts/report_youtube.py --data <dir> [--top 12] [--json]` | a YouTube snapshot and a Roblox snapshot |
| Tests (offline, synthetic data) | `python3 -I scripts/test_trends.py` | nothing |

Schedule: `sh scripts/schedule.sh` PRINTS a launchd job (every 6 h: Roblox, DevForum, Rolimons) and the two commands to load or remove it; it installs nothing. Growth needs time: take a snapshot, take another 6 h or more later, then `report.py` shows `playingGrowthPct`. One snapshot shows level, not momentum. A schedule (launchd or cron) is the human's decision; never install one unasked.

## Source status (tested 2026-11-30; re-test before relying on a source)
Works: Roblox Explore API, DevForum, Rolimons. Not collected: **Google Trends** (HTTP 429 from headless Chrome), **TikTok** (page hangs, no data), **YouTube** (renders but never completes in headless Chrome), **Reddit** (RSS 404), **roblox.com/charts** (redundant: its list comes from the Explore API). Playwright works in this setup (venv `~/.local/share/roblox-trends/venv`, installed Google Chrome with `channel="chrome"`, no browser download) and is the tool for a future JS-only source, but these sites currently give no usable data. YouTube is covered by `collect_youtube.py` (official API; the human runs it with their own key). Google Trends: manual CSV export by the human. Do not claim external-demand evidence (YouTube, TikTok, search) without a snapshot from the matching source. A video title often does not name its game: in the first real snapshot only 18% of videos matched a game, and the fastest videos were story/skit shorts naming none. Matching is approximate text matching (generic names like Tycoon are ignored); say so, and never read YouTube views as demand for a game without the Roblox player count next to it.

## How to analyze (the model's part)
1. Run the collectors if the newest snapshot is older than a day (check `collectedAt`).
2. Read `report.py` output. Separate **level** (who is big) from **momentum** (who is growing) and from **age** (who is new). Big and old games are the competition and the benchmark; new, liked and growing games are the signal.
3. Look for **patterns**, not single games: shared loop, genre share, session length hints (max players, favorites per 1k visits), update cadence (`daysSinceUpdate`), like ratio vs votes (few votes make the ratio unreliable; say so).
4. Cross-check with a second source (Rolimons count, DevForum platform changes) before claiming a trend. Mark single-source claims as such.
5. Propose 3-5 ideas. For each: the loop in one sentence, the evidence (game, number, snapshot time), why a small team can build a slice in days, the monetization angle through `roblox-economy-monetization` (fair offers only), the first-minute hook, and the biggest risk. Say what you could not see (retention, revenue, and who actually plays are NOT in this data).

## Limits to state every time
Concurrent players, votes, visits and favorites are visible; **revenue, retention, session length and player age are not**. Sponsored slots can sit in rankings (`isSponsored`). Genre labels from Roblox are coarse (many top games are `All`). Rankings are per day, device and country (collected: computer, all countries). A like ratio over few votes is noise.

## Etiquette
Public endpoints, a descriptive User-Agent, a pause between requests, retry with backoff on 429, no login, no evasion. If a source blocks, record it as blocked and stop; do not add stealth or proxies.
