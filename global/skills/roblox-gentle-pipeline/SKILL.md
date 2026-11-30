---
name: roblox-gentle-pipeline
description: Trigger: building any Roblox game with Gentle Shell's "roblox" profile or the roblox-art-director, roblox-builder, roblox-critic, roblox-guardian, roblox-asset-artist agents. Runs the 15-stage (0-14) slice-by-slice pipeline - environment/slice 0, contracts, art bible, graybox, guarded modules, build, assets, target look, look, juice, playtest, 8-gate judge, fix, policy, deliver - with an explicit Studio operator and lease.
---

# Roblox Pipeline (Gentle Shell `roblox` profile)

Genre-neutral. Ship in vertical slices; never generate a whole game in one pass. "Done beats perfect" everywhere EXCEPT player data, purchases and input/remote validation. Load `roblox-exito` for design and `scenario-roblox-expert` for Studio MCP usage. Slice-0 base: a game repo created from the `roblox-starter` template with `roblox-new-game <name>` (stage 0 step 1), then fill `docs/contracts.md` and `art/style.json`.

## Roles

| Role | Agent | Owns | Never |
|---|---|---|---|
| Studio operator + director | Orchestrator (MUST be vision-capable) | Concept, `docs/contracts.md`, Rojo sync, build scripts, lighting/post calibration, playtest, captures, git checkpoints, lease hand-off | Bulk Luau (>1 module); skipping parent verification |
| Pinned writer | agent `claude-sonnet-5-5` (model from the profile) | Edits to existing/shared files >~200 lines, guarded call sites, `default.project.json`, escalated flash failures | Studio MCP; guarded logic unless guardian-approved |
| Art director | `roblox-art-director` | `art/bible.md`, `art/concepts/`, 2D assets, `art/style.json`, target restyles, critiques | `src/`, Studio MCP, git, uploads |
| Builders | `roblox-builder` (flash) | New self-contained modules, idempotent `src/build/` scripts | Studio MCP, shared/large files, data/purchases |
| Asset artist | `roblox-asset-artist` | Meshes, materials, store assets/audio, `assets/manifest.json` | `src/`, git, running while the operator holds the lease |
| Guardian | `roblox-guardian` | Data, purchases, validation layer, Lune tests, `sign`, `policy` | Studio MCP, publishing, non-guardian modules |
| Critic | `roblox-critic` | Independent 8-gate verdict from disk artifacts | Edits, Studio MCP, delegation |
| Human | User | `rojo serve`, Save-to-File, `LightingStyle` only when the applier cannot write it, published place, listening to audio, fun verdicts (stages 3, 12), ship/cut | - |

**Studio lease.** One `studio_owner` at a time; the operator holds it by default. Hand-off: operator stops all Studio calls, names the holder and mode (Edit) in the task, holder returns it with `studio_state`, operator verifies (staging cleaned, mode Edit) before resuming. Only the asset artist ever borrows it.

## Stages

Every stage lists Owner, `studio_owner`, Do, Done when. Work in slices; re-enter stages 3-12 per slice.

### 0. Environment + slice 0
- **Owner**: operator + human. **studio_owner**: operator.
- **Do** (slice-0 checklist):
  1. New game bootstrap. If the session is not in a game repo made from the starter (no `tools/check.sh` + `default.project.json`), ask the human with `ask_user_choice` before anything else: "Create a new game from the roblox-starter template?" (options: create it, use the current folder, cancel), then ask the repo name and private/public. On "create", run `roblox-new-game <name> [--public]` (it creates the GitHub repo from the template, clones it to `~/Desktop/<name>` and sets the noreply identity), relay its next steps, and tell the human to open Gentle Shell in the new folder; continue stage 0 there, not here (subagent consent, memory and relative paths depend on the session root). Never copy the starter by hand.
  2. Human runs `rojo serve` in a separate terminal; agents never start/stop it unless the human explicitly asks for a background job. A `/reload` can kill background jobs: run the Rojo-alive probe (Cross-cutting) before every Studio stage.
  2b. Rename `"name"` in `default.project.json` and `"game"` in `art/style.json`.
  3. Clean the template in Edit mode: delete `Baseplate`, default `SpawnLocation`, ALL template post effects (Bloom, SunRays, DepthOfField, ColorCorrection, Atmosphere). Appliers keep exactly one of each effect (find-or-create singletons).
  4. Confirm `.gitignore` has anchored `/build/` (never `build/`, which hides `src/build`).
  5. Human does Save-to-File once (`save_place` only works after that).
  6. `Lighting.LightingStyle` (`Realistic` | `Soft`; `Lighting.Technology` no longer exists) lives in `art/style.json`; the applier sets it via pcall. Read it back in Play: only if it does not match, give the human the manual step (MCP-capability protocol).
  7. Data/purchase games: see "Phone, multiplayer, data procedures".
  8. Run `bash tools/check.sh` (fetches `globalTypes.d.luau`); capture at t=0 and t=+10 s.
- **Done when**: check passes, template stripped, place saved, LightingStyle in `art/style.json` and confirmed by a Play read, both captures show no burn-out.

### 1. Concept + contracts
- **Owner**: operator + human. **studio_owner**: operator.
- **Do**: fill `docs/contracts.md`: core loop, session goal, return reason, module APIs, remotes, attributes/tags, guardian-owned list, and a `## Session Scenario` (exact scripted steps from join to reset, plus rejoin if data exists).
- **Scenario rule**: every step names the real player input that triggers it (walk onto, jump across, press a key, tap a button) and the observable result. A scenario script drives that input (character movement, `user_keyboard_input`); it never calls the validated entry point (remote handler, claim function) directly, or it passes while no real input path exists. Add hostile movement cases next to the happy path: held jump, fast/airborne crossing, diagonal approach, skipping a step.
- **Done when**: human approves; every module, remote and scenario step is specified.

### 2. Art bible + style.json
- **Owner**: `roblox-art-director` (`bible`). **studio_owner**: none.
- **Do**: `art/bible.md`, 3-6 concepts, `art/style.json` (palette, materials, `lighting` incl. `LightingStyle` + `human_step`, `prompt_style`, scale, UI, cameras). All image-model numbers tagged "targets, uncalibrated". Any non-default look (dark, night, interior) goes into `style.json` here, before any look capture: the applier overwrites Edit-only lighting at every Play start.
- **Done when**: style.json covers every visual role in the contracts; human approves direction.

### 3. Graybox (judged ONLY on the loop)
- **Owner**: operator + 1-2 builders. **studio_owner**: operator.
- **Do**: server-authoritative core loop with primitive Parts. No assets, no lighting polish, no visual critique.
- **Done when**: the Session Scenario runs end to end through real input, and the human gives an explicit fun verdict (`fun: yes | no | unsure`, after playing it themselves: do I want to repeat it? does the core mechanic create decisions?). `no` or `unsure` stops polishing: change the mechanic or cut.

### 4. Guarded modules
- **Owner**: `roblox-guardian` (`write`). **studio_owner**: operator (sync only).
- **Do**: data, purchases, currency, `Remotes` register API + validation layer with Lune tests.
- **Done when**: `bash tools/check.sh` and `lune run tests` pass and the guardian wrote or reviewed every guarded module. Any guarded module written by someone else stays UNSIGNED. The signature itself is stage 5/12 (`sign` needs a fresh green stage-10 run), so stage 4 never waits for it.

### 5. Build batch
- **Owner**: builders / pinned writer. **studio_owner**: none (operator verifies).
- **Do**: modules in parallel only on disjoint paths; remotes via the shared API; Touched/prompt/click rewards go through validation; verify after every worker (below). Every visual number a builder writes (light brightness/range, particle rate/size, colors) is `unverified until a capture`: the handoff says so, and the operator captures it in Play before the slice can pass gate 5.
- **Done when**: all modules pass check; guarded diffs are signed.

### 6. Asset phase
- **Owner**: `roblox-asset-artist`. **studio_owner**: asset artist (explicit Edit-mode lease).
- **Do**: shape-donor meshes (max 2 tries, then Parts/CSG or a store asset), materials, audio/store assets; every accepted asset recorded in `assets/manifest.json`.
- **Done when**: manifest complete, `save_place` ok, `AssetStaging` clean, lease returned with `studio_state`, store/audio passed guardian `policy`, human listened to audio once.

### 7. Target look image
- **Owner**: `roblox-art-director` (`target`). **studio_owner**: operator (takes the capture).
- **Do**: real capture from a `style.json` camera -> restyled image, same camera, plus ranked property changes labelled `style-only` or `gameplay-touching`.
- **Done when**: image and ranked list delivered; gameplay-touching items routed to the critic/human.

### 8. Look phase
- **Owner**: operator. **studio_owner**: operator.
- **Do**: apply style-only lighting/post one batch at a time with before/after timed captures. Values stay "uncalibrated" until a capture verifies them.
- **Done when**: timed captures match the target mood with no burn-out; verified values written back to `style.json`.

### 9. Life / juice phase
- **Owner**: builders / pinned writer + operator. **studio_owner**: operator.
- **Do**: tag-driven motion (bob/spin), pickup/interaction FX, audio cues, toggleable ambience, clear end-of-session feedback.
- **Done when**: check passes; timed captures or video show the motion, FX and audio hooks running.

### 10. Integrate + playtest
- **Owner**: operator + guardian (tests). **studio_owner**: operator.
- **Do**: sync Rojo, run build scripts, `lune run tests` (required for a valid signature), `bash tools/check.sh`. Run the contracts' Session Scenario by script. Capture per camera at t=2, 10, 30 s (or short video); phone and multiplayer procedures below; save `console.txt`, `stats.json`, one labelled contact sheet.
- **Done when**: fresh artifacts and logs exist on disk.

### 11. Judge (8 gates)
- **Owner**: `roblox-critic`. **studio_owner**: none.
- **Do**: read raw artifacts and captures; score gates 1-8; at most 8 property-level fixes.
- **Done when**: verdict written; see Gates.

### 12. Fix
- **Owner**: builders / pinned writer / guardian. **studio_owner**: operator.
- **Do**: apply fixes, repeat 10-11. Count passes per gate type.
- **Done when**: gates pass and the human repeats the fun verdict on the fixed slice, or the iteration budget triggers a human decision.

### 13. Policy
- **Owner**: `roblox-guardian` (`policy`). **studio_owner**: none.
- **Do**: audit monetization, reward timers, random rewards, social features, store assets, uploads. The human approves each upload explicitly before it happens.
- **Done when**: `clear` with no blockers.

### 14. Deliver
- **Owner**: operator + art director (`assets`) + human. **studio_owner**: operator.
- **Do**: icon + 3 thumbnails, title/description/devices, rejoin check (Verified/Assumed), final commit, `.rbxl` backup.
- **Done when**: human gives an explicit publish go-ahead.

## Cross-cutting rules

### Worker verification and routing
- Flash builders: new self-contained modules and build scripts. Pinned Sonnet writer: edits to existing or shared files over ~200 lines, guarded call sites, `default.project.json`; also the default when unsure.
- After EVERY worker the parent runs `git status --porcelain`, `git diff --stat` inside the allowed surface, and `bash tools/check.sh`. Empty or out-of-surface diff = reject, even if the worker says "completed". One failure from a flash model escalates that task to the Sonnet writer.
- Builders never receive images: they read `art/style.json`, `assets/manifest.json` and text fixes only.
- Handoff packet: role/mode, `## Allowed edit surfaces`, contracts section, `style.json`/manifest, check command, skill paths, required return block (`files_changed`, `diff_stat`).

### MCP-capability protocol
When Studio MCP cannot read or set something (e.g. Save-to-File; `LightingStyle` when a Play read shows the applier could not write it), STOP, give the human one numbered manual step, record the value in `style.json`, verify by capture. Never assume a capability is missing from an old note: try it once and read it back. `execute_luau` reports any syntax error only as "Failed to parse command code" with no line: keep scripts short and bisect.

### Asset persistence
`assets/manifest.json` (name, meshId, textureId, size, source, tris, status; plus creator/assetId for store/audio) is the record. The build rebuilds MeshParts with `InsertService:CreateMeshPartAsync` once at server start into cached templates and clones them. `.rbxm` export is a backup only (it can lose MeshId).

### Uncalibrated numbers and safe ranges
Image-model palette, lighting and post numbers are targets, uncalibrated. Only the operator applies lighting/post, one batch at a time, with before/after timed captures. Safe ranges: moderate bloom, threshold >= 1.3 under `Realistic`, no effect stacking.

### Temporal evidence
Per camera a timed sequence (t=2, 10, 30 s) or short video; one still hides burn-out and float/spin. Look evidence counts only from Play: Edit mode does not run the applier or the build scripts. Codemode has no timers, so space timed captures with `bash sleep` between separate calls. In Edit, `require` of a module can return the cached pre-sync value: read synced config in Play. Reject magenta/blank/partial frames and retry later. Owner captures are first-class. One labelled contact sheet per slice for vision reviewers.

### Gates
| # | Gate | Pass |
|---|---|---|
| 1 | Console | no errors, no repeating warnings |
| 2 | Loop | contracts' Session Scenario passes driven by real player input, hostile movement cases included. Until a deterministic real-input driver exists (see `odd/tasks/playtest-bot.md`: the Rehearse driver does not pass yet) the human plays the scenario and reports; a scripted run counts only as `assumed` unless a focus probe proved the input arrived |
| 3 | Performance | desktop-Studio proxy: p95 <= 20 ms, worst <= 33.3 ms |
| 4 | Phone | HUD readable, clear of jump button/top bar, touch targets usable, 2 aspect ratios |
| 5 | Visual bar | landmark visible, singleton lighting, matches style.json, no burn-out/blank frames, scale right |
| 6 | First minute | goal clear, first feedback fast |
| 7 | Session arc | start, activity, atomic end/reset, next session works |
| 8 | Feel | motion, FX, audio read as alive |

Each is pass | fail | unverified; **an unverified gate blocks pass**. The perf figure is a desktop proxy, never phone proof.

### Phone, multiplayer, data procedures
- Phone: Device Emulator, 2 aspect ratios (one tall, one wide); capture HUD and primary interaction in each.
- Multiplayer: any game with >1 player per server needs `Test > Clients and Servers` with 2-3 clients and a report; otherwise "assumed".
- Data and purchases: slice 0 publishes a private place, enables Studio access to API services, creates placeholder products/passes. Rejoin is verified in a real session and labelled Verified or Assumed.

### Security
- `Touched`, `ProximityPrompt` and `ClickDetector` rewards are client input: validate distance, rate and state server-side, like remotes.
- State transitions never reopen before yielding rebuilds/spawns finish (atomic reset).
- Builders register remotes only through the shared `Remotes` API. Guardian signs ONLY guardian-owned modules (validation layer, currency, purchases, data). `lune run tests` at stage 10 is required for a valid signature; any later edit to guarded code voids it.
- A guarded module written by anyone but the guardian (operator, writer, side thread) counts as unsigned until guardian `sign`. The author's own scenario or test run never substitutes for the signature: independent signing is what finds the defects the author's scripts pass over.

### Iteration budget
After 2 fix passes per gate type, stop and ask the human: ship, continue (name the next pass), or cut.

### Blender headless (controlled props)
For props that need an exact size, a triangle budget or UVs, generate them with `templates/blender/make_prop.py` (`/Applications/Blender.app/Contents/MacOS/Blender -b --python make_prop.py -- --name X --size X Y Z --max-tris N --out dir`; 1 Blender unit = 1 stud, size in Roblox axes, base-centre pivot). It exits 1 and writes NO FBX when the budget or size is violated (the report is always written); UVs are the primitive's default only and the manifest entry is written by the operator from the report; `verify_fbx.py <fbx> <report.json>` re-imports the FBX and compares triangle count and bounding box with the report (exit 1 on mismatch). It cannot prove axis or unit metadata (Blender's importer undoes them): only the Studio calibration measurement does. `generate_mesh` stays a shape donor only. Upload/import and the Roblox import scale are human steps: before the first prop of a game, import `--calibrate` (a 10x10x10 cube), measure it in Studio and record the scale in the manifest; until then `import_scale_verified_in_studio` is false and sizes are `assumed`. Record every accepted prop in `assets/manifest.json` with its report.

### Audio and store assets
Prefer Roblox-owned or licensed. Record creator + id in the manifest. Human listens once before the slice passes. Store assets go through guardian `policy` before use.

### Ownership and escalation
Guardian fixes guardian-owned paths; builders (or the Sonnet writer) fix their own module. After two round-trips on one defect the parent asks the human.

### Quota resilience
- The operator and asset artist must stay vision-capable; never degrade them to a non-vision model.
- Critic stays a different model family from the art director; if unavailable, pause visual judging and use owner captures.
- Guardian never degrades to flash; if unavailable, pause guarded work.
- Any model change mid-slice forces a checkpoint first: commit, state summary, `save_place` if the place was saved.
- **Image quota fallback (art director).** When the art director returns `status: quota_exhausted`, the parent does not retry and does not switch silently. It asks the human with `ask_user_choice`: question "Gemini image quota is exhausted (resets in <time>). Switch to manual mode? I give you the exact prompt to paste in the Gemini web chat and where to save each image, then I continue." Options: `Manual mode` (relaunch the same task with `manual: approved`), `Wait for the quota` (mark the image stage blocked, keep working on stages that do not need images), `Skip this image` (continue without it and note it in the slice report). In manual mode the parent relays the numbered requests verbatim, waits for the human to say the files are saved, then resumes the art director to verify them. Other image-free work keeps running meanwhile.

### Rojo-alive probe
At the start of every stage that touches Studio: `pgrep -fl "rojo serve"` and confirm the plugin tree matches disk (one recently changed file is present in Studio with its new name/content). If Rojo is down or the tree is stale, STOP and ask the human to restart it or approve a background job, then to reconnect the plugin. Never debug "code not working" before this probe passes.

### Single writer
One writer per repo at a time: the orchestrator or the one worker it launched on a disjoint surface. Side threads (`/btw`, consults, second sessions) are read-only on the game repo; if one must change files, it waits for the main writer to commit and owns a named surface.

### Session hygiene
- Read order for any worker: the task, `docs/contracts.md`, `art/style.json`, `assets/manifest.json`, then the named skills.
- Commit a checkpoint after each passed slice and before any lease hand-off or model change.
- Keep contracts the single source of truth: change them first, then code. Specific game facts live in the game repo, never in this skill or the agents.
- Decide with evidence on disk (artifacts, captures, test output), not worker prose.

### Design lenses
`references/design-lenses.md` (MDA, core loop and decisions, game feel, difficulty and flow, first minute, session arc, pain points and fair friction, social). The critic cites a lens per finding; the operator uses it before the human's fun verdict at stages 3 and 12 and when designing economy or purchases (lens 7 red lines apply, guardian `policy` enforces them).

### Pieces (reusable verified systems)
`docs/piece-contract.md` in the roblox-workflow repo defines a piece and its verification bar; pieces live in the starter under `pieces/` and are checked with `sh tools/check-piece.sh <name>`. A piece counts as verified only when its `VERIFIED.md` says so (guarded pieces need guardian `sign` and a Studio run); today none meets that bar.

### Stage-to-agent quick map
- Modes: art director `bible` (2), `target` (7), `critique` (after 8/10), `assets` (14); guardian `write` (4), `sign` (5, 12; needs a fresh green stage-10 test run), `policy` (6 for store/audio assets, 13).
- Parallelism: builders only on disjoint paths; never run the asset artist while the operator needs Studio.
- Failure handling: blocked/partial worker -> read its return block, fix the contract or surface, re-dispatch once; a second failure escalates (flash -> Sonnet writer -> human).
- Run `git status` before ending a session so no work is left unsaved.
