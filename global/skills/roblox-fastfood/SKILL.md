---
name: roblox-fastfood
description: "Trigger: run or plan a Roblox game with the fastfood line (6 time-boxed stations: Order, Assembly, Polish, Control, Storefront, Register), the roblox profile, or the roblox-art-director/builder/critic/guardian/asset-artist agents. Process only; design criteria live in roblox-manifesto."
---

# Roblox fastfood line

Fast, polished, multi-agent. Ship a playable slice per station; "done beats perfect" everywhere EXCEPT player data, purchases and remote/input validation. Genre-neutral: game facts live in the game repo (`docs/contracts.md`), never here.

Load: `roblox-manifesto` (stations 0, 2, 4 and the critic), `roblox-trends` (0), `roblox-economy-monetization` (0, 1), `roblox-polish` (2), `roblox-launch` (1 for AnalyticsService instrumentation, 4, 5) when they exist (until roblox-launch exists, station 1 instruments the station-5 events by hand with `AnalyticsService` funnel/custom events listed in the contract); `references/design-lenses.md` frames the fun verdict.

## The line

The ORCHESTRATOR is the Studio OPERATOR (vision-capable): the only Studio driver and the only capture/evidence owner (see R2). Default time boxes below; the human may change them per game.

| # | Station | Box | Who | Output |
|---|---|---|---|---|
| 0 | Order | 1 h | orchestrator + `roblox-trends` | Proven loop + unique twist + 1-page contract (MVP rule) |
| 1 | Assembly | 1-2 days | builders in parallel + verified pieces; guardian `write` for guarded code no verified piece covers | Playable slice, full core loop, fun verdict |
| 2 | Polish | 1 day | builders + art director; asset artist by Studio hand-off | Manifesto checklist: 5 polish fixes, juicy buttons, <=4-word tutorial with chevrons, FOMO/streak, action-reaction (sound + pop + shake) |
| 3 | Control | half day | operator evidence; critic (1 pass); guardian `policy` + exploit review + `sign` | Evidence on disk + blocking gates (R5) + policy `clear` |
| 4 | Storefront | half day | art director | Icon + thumbnails per CTR checklist (3 promises); publish only with human OK |
| 5 | Register | 3-7 days of live data | orchestrator + human | D1/D7/playtime/bounce/CTR -> kill / iterate / scale |

### Station 0 Order
Pick a proven loop with demonstrated demand (`roblox-trends` report, never invented numbers) plus one unique twist. Fill `templates/contracts.md` (1 page). Declare the monetization stance and the station-5 metric window here. Human approves the contract before station 1.

### Station 1 Assembly
Primitive-first (see Building style). Server-authoritative core loop; builders on disjoint surfaces only (R7); verified pieces (`docs/piece-contract.md`) before new code; an unverified piece is never used here. Instrument `AnalyticsService` events (via `roblox-launch`) now, for station 5.
**Fun verdict (end of station 1)**: the human plays the loop and answers "would you play this loop again?" (`yes | no | unsure`, framed by the design lenses). `no`/`unsure` stops the line before polish: change the mechanic or cut.

### Station 2 Polish
Apply the manifesto polish checklist; lighting/post one batch at a time with before/after timed captures (values stay "uncalibrated" until a capture verifies them; moderate bloom, threshold >= 1.3 under `Realistic`, no effect stacking). Asset artist: meshes/materials/audio by hand-off; `assets/manifest.json` stays the persistence record; the human listens to audio once.

### Station 3 Control
Operator writes the evidence (R6); critic judges from disk (1 pass); guardian ALWAYS runs `policy` + exploit review and `sign` for guarded code. Gates below.

### Station 4 Storefront
Art director: icon + thumbnails with the manifesto CTR checklist (real game assets, 3 promises, never misleading). The human approves each upload and the publish.

### Station 5 Register
Data source: Creator Hub analytics plus the `AnalyticsService` events from station 1. The window and thresholds were declared in the contract before publish. The human reads the Creator Hub numbers into the report; agents never invent them. Decision: kill, iterate or scale. Heuristic numbers from the manifesto are not thresholds.

## Rules

- **R1** Max 2 fix passes per station. If a blocking gate still fails after 2, STOP and ask the human: ship, continue (name the pass) or cut. Advisory gates are reported in that question.
- **R2** Studio has one driver: the operator. The asset artist uses Studio only by explicit hand-off: the operator stops all Studio calls and names holder + mode (Edit); the asset artist returns `studio_state` (mode Edit, `AssetStaging` clean, `save_place` ok); the operator verifies it before resuming. No other agent touches Studio. Every station touching Studio starts with the sync probe; on failure STOP, never debug code first.
- **R3** Data and purchase safety is non-negotiable (guardian owns DataStore/ProcessReceipt/currency and the validation layer). Guarded code needs guardian `sign` on the exact commit after a fresh green test run + check; any later edit voids it; guarded code written by anyone else counts as UNSIGNED. Unsigned guarded code blocks station 3. The author's own test run never substitutes for the signature.
- **R4** Advisory (reported, not blocking): performance (desktop-Studio proxy p95 <= 20 ms, worst <= 33.3 ms; never phone proof), visual bar (landmark visible, singleton lighting, matches `art/style.json`, no burn-out/blank frames, scale), session arc (start, activity, end, next session works), feel (motion, FX, audio read as alive).
- **R5** Blocking gates at station 3; an unverified blocking gate blocks pass (each is `pass | fail | unverified`):
  - a. console clean (no errors, no repeating warnings)
  - b. loop played by the human
  - c. phone HUD readable in 2 aspect ratios (Device Emulator, one tall, one wide)
  - d. first minute clear (goal in 10 s, first feedback fast)
  - e. data persistence + rejoin Verified (else "Assumed") whenever the game saves anything, streaks/daily rewards included
  - f. 2-3 client test (`Test > Clients and Servers`) whenever >1 player per server
  - g. guardian `policy` clear + every remote/Touched/ProximityPrompt/ClickDetector reward handler validated server-side (distance, rate, state), for every game; includes atomic reset: state never reopens before yielding rebuilds/spawns finish
- **R6** Evidence on disk, written by the operator: `artifacts/<slice>/` with `console.txt`, `stats.json`, timed captures (t=2/10/30 s) per camera, the 2 phone captures, one labelled contact sheet. Gates are judged only from these files and the human's own report, never from worker prose. Edit mode proves nothing about look/build: capture in Play. Codemode has no timers: space captures with `bash sleep` between calls. Reject magenta/blank/partial frames and retry.
- **R7** Worker safety: parallel builders only on disjoint `## Allowed edit surfaces` declared in the contract; one writer per path. After EVERY worker run `git status --porcelain`, `git diff --stat` and the project check; an empty or out-of-surface diff is rejected even if the worker says completed. A flash-model failure escalates that task to the pinned writer. Shared/large files (>~200 lines) and guarded call sites go to the pinned writer; also the default when unsure. Side threads are read-only on the repo.

## Sync probe (before every Studio station)
Pass = (the project's sync is alive OR the project's build was re-run) AND one recently changed file is confirmed in Studio (new name/content).
- Rojo project: `pgrep -fl "rojo serve"`; the human runs `rojo serve`, agents never start/stop it unless asked.
- Build-script project (e.g. a script that emits `.rbxlx`): re-run the build, reopen/reload the place, confirm the changed file.
Never assume Rojo. Failure: STOP, ask the human to restart/reload, then re-probe.

## Building style (primitive-first)
Default: Parts/WedgeParts/CSG + built-in Materials/MaterialVariants. No upload step. Use MeshParts/uploaded textures only when a shape cannot be built well from primitives (count, silhouette, performance). Uploaded meshes, images and audio go through Roblox moderation (Asset Manager shows status): plan them, never improvise. Controlled props (exact size, tri budget): `templates/blender/make_prop.py` (exits 1 and writes no FBX on a budget/size violation; `verify_fbx.py <fbx> <report.json>` re-imports and compares); import scale is `assumed` until a `--calibrate` cube is measured in Studio. Forma (headless mesh engine) is NOT a default; evaluate only as an optional mesh source later. Audio/store assets: prefer Roblox-owned or licensed; record creator + id; guardian `policy` before use.

## Worker verification and routing
- Builders (flash): new self-contained modules and idempotent build scripts. Never Studio, shared/large files, data/purchases.
- Builders never receive images: they read `art/style.json`, `assets/manifest.json` and text fixes. Visual numbers they write are `unverified until a capture`.
- Handoff packet: role/mode, `## Allowed edit surfaces`, contract section, style/manifest, check command, skill paths, required return block (`files_changed`, `diff_stat`).
- Blocked/partial worker: read its return block, fix the contract or surface, re-dispatch once; the second failure escalates (flash -> pinned writer -> human).
- Decide from evidence on disk. Commit a checkpoint after each passed station and before any hand-off or model change.

## Quota and model families
- Operator and asset artist stay vision-capable; never degrade them to a non-vision model.
- Critic is a different model family from the art director; if unavailable, pause visual judging and use owner captures.
- Guardian never runs on a flash model; if unavailable, pause guarded work.
- Art director `status: quota_exhausted`: do not retry or switch silently; ask the human (manual mode with exact prompts / wait / skip image).

## Stage-to-agent map
| Station | Agents / modes |
|---|---|
| 0 | orchestrator (+ `roblox-trends`) |
| 1 | builders, pinned writer, guardian `write` |
| 2 | builders, art director (`critique`), asset artist (hand-off) |
| 3 | operator, critic, guardian `policy` + exploit review (R5 g) + `sign` |
| 4 | art director (`assets`), human publish OK |
| 5 | orchestrator + human |

## Graduation
A game that proves traction may adopt the heavier old pipeline: `references/archive/gentle-pipeline-15-stage.md` (reference only, no trigger).
