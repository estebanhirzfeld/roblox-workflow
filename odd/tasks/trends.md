# Roblox trends collection (deterministic collection, model-side analysis)
Request (user, 2026-11-30): "me gustaria un agente skill o algo que scrapee tendencias de roblox, juegos y eso para ver que funciona, proponer ideas y demas. todo lo que sea determinista mejor tambien, osea el thinking sera un llm pero la recoleccion y eso digo". Then: "toca usar playwrigth", "u algun aproach similar sino". Sources chosen by the user: YouTube, Google Trends, TikTok, Roblox + DevForum + Rolimons, plus https://www.roblox.com/charts/top-trending; access "los 3" (official API, Playwright, assistant's choice).

## Specs
S1 Collection is deterministic: scripts write snapshots to disk, the model never drives a browser or invents numbers.
S2 Etiquette: public endpoints, descriptive User-Agent, pauses, backoff on 429, no login, no evasion; a blocking site is recorded as blocked, not bypassed.
S3 Report computes metrics (breakout rule, genre share, growth) in code; the model reasons over the report.

## Source status (observed 2026-11-30 on this Mac)
| Source | Method | Result |
|---|---|---|
| Roblox Explore API (5 sorts) + games/votes | HTTP JSON | WORKS: 327 games in 28.8 s, ~15 requests (collect.py) |
| DevForum top topics | HTTP JSON | WORKS (collect_http.py devforum) |
| Rolimons game list | HTTP JSON | WORKS: 8034 games (collect_http.py rolimons) |
| Reddit r/roblox RSS | HTTP | 404, blocked; needs OAuth: not collected |
| Google Trends | Playwright (Chrome channel, headless) | BLOCKED: HTTP 429 on first request. Not retried (S2). Alternative: pytrends (unofficial, same 429 risk) or manual CSV export by the human |
| TikTok /tag/roblox | Playwright | HUNG until the 75 s hard limit, no page. Treated as blocked (S2). Official Research API needs approval |
| roblox.com/charts/top-trending | Playwright | goto domcontentloaded timed out (25 s) twice-class; curl gets the static shell (70 KB) |
| YouTube search | Playwright | goto domcontentloaded timed out (25 s); retry with `commit` pending |
Setup: venv ~/.local/share/roblox-trends/venv with playwright (no browser download; uses installed Google Chrome via channel="chrome"). macOS has no `timeout`: use `perl -e 'alarm N; exec @ARGV'`.

## Tasks
T7 collect.py, collect_http.py, report.py, 12 offline tests, skill roblox-trends - done c98cfb5
T7c probe browser sources - in progress (YouTube and charts retry)
T7d browser collectors for sources that respond - pending
T7e skill update with the browser sources and final status - pending

## Log
L1 user request quoted above.
L2 Found by running, not by tests: `python3 -I` does not add the script dir to sys.path, so `from collect import fetch` failed; fixed and pinned by a subprocess test.
