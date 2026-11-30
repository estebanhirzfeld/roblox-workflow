# Out-of-the-box capabilities for the Roblox workflow
Goal (user, L1): get what Metain promises (not what it is): a prompt gives a playable slice in minutes that really works with players, then iterate. Our edge is correctness and fun, not generation speed. Four capabilities, each with keep/discard criteria decided BEFORE building, then one trial game (a REAL tycoon) to keep or drop each.
Related: odd/tasks/playtest-bot.md (Rehearse spike, paused), odd/tasks/roblox-workflow-v3-1.md.

## Specs
S1 Monetization + economy: "mercado y marketing tiene que ver mas tambien en como se disena el juego para la rentabilidad, piensa y propone mecanismos de recompensas, puntos de dolor y demas para anadir compras en robux dentro del juego".
- Deliver a skill `roblox-economy-monetization`: sources/sinks templates, reward loops, friction points, purchase placements in the loop, reference price tiers.
- Stance (human's choice per game, recorded in contracts): `fair` or `aggressive`. Platform rules hold in both (exact odds + PolicyService for paid random items, no fake scarcity, no pushy copy, idempotent receipts); the skill separates them from fair-only rules (guardian `policy` checks the platform rules; stance risks are notes).
- Deterministic economy simulation (Lune, no physics, no Studio): "how many minutes until a free player reaches upgrade N" as a test with exact numbers.
- Keep if (measurable): in the trial tycoon the sim flags at least one real pacing defect that the human confirms in a playtest, OR the playtested time to the first three upgrades is within 25% of the sim's numbers; AND guardian `policy` returns `clear`. Discard if the playtest contradicts the sim by more than 50%.
S2 Game-design lenses: knowledge for the critic and the fun verdict (MDA, game feel, difficulty curves, first-minute and session arc). Not a new skill: a reference file the critic reads.
- Keep if (measurable): the human marks at least one lens-based finding as 'I would not have noticed this' (the lens requirement alone does not count: the critic must cite a lens in every finding). Discard otherwise.
S3 Blender headless: scripts `blender -b --python` (bpy) producing meshes at exact stud scale with a triangle budget, UVs, FBX export and an `assets/manifest.json` entry. Blender.app exists at /Applications/Blender.app.
- Keep if: one prop is generated, imported to Studio and its measured size (Part.Size or bounding box via execute_luau) is within 2% of the report's size, in under 10 minutes of operator time; discard if the import changes scale or loses MeshId the way `generate_mesh` did. Scripts today produce exact size, triangle budget and report; UVs are the primitive's defaults and the manifest entry is manual.
S4 Verified systems library (the Metain-like part): pieces (coin collector, shop, data save, rounds, checkpoints, tycoon droppers) each guardian-signed with a Rehearse or Lune spec, assembled and configured from a prompt.
- Keep if (measurable): before assembling, the operator writes down an estimate in minutes of writing each piece from scratch; the trial assembles >= 2 pieces in less than half those estimates, and every piece's tests pass in the game. Today zero pieces meet the verification bar.
S5 Determinism rule for any bot or test: "siempre y cuando sea determinista, si tiene que ir sacando screnshots controlado por un agente, no sirve, para eso que lo haga un humano". No screenshot loops or model decisions inside a run; screenshots/fun/look verdicts are human.
S6 Trial: "hacer una prueba para ver que se queda y que se descarta": a real tycoon (data, purchases, rejoin) exercising S1-S4 and the paused bot.

## Tasks
T1 S2 lenses reference file + critic reads it - done 9ec1057 (GLOBAL_OK; not yet exercised by a real critic run)
T2 S1 research + skill + Lune economy sim template - built: global/skills/roblox-economy-monetization (SKILL.md + templates/economy-sim.luau). Verified: sim exit 0 on the sample economy (first buys 10/90/234 s, x2 boost 2.11x) and exit 1 with ECONOMY_FAIL on a deliberate cost wall; a first run found a real bug (`process` needs require("@lune/process")), fixed. Sources: Roblox Creator Hub monetization, paid-random-items policy, recommended strategies; idle-game math (Kongregate, GDC Pecorella). NOT yet validated: guardian `policy` on a real game and the keep criterion (sim catches a real defect in the trial tycoon) -> T6.
T3 S3 Blender spike - built and verified on disk, NOT in Studio: templates/blender/make_prop.py + verify_fbx.py (Blender 4.5.2). Crate 4x3x4 studs, 44 tris: generator report == re-imported FBX bbox; budget violation -> exit 1; calibration cube 10x10x10 ok. A first run caught my own Y/Z axis mix-up (size must be Roblox axes). OPEN (human): upload/import the calibration cube and measure it in Studio to confirm import scale; keep criterion (prop in Studio at the right scale in < 10 min) is unproven until then.
T4 S4 library - contract docs/piece-contract.md + pilot piece. Decision (user, "dale"): pieces live in roblox-starter `pieces/`. Pilot: roblox-starter ce2d44a pieces/checkpoints (from tycoon-mini 8912a84), `sh tools/check-piece.sh checkpoints` -> PIECE_OK (CHECK_OK; Lune 8+37+89+45 pass); negative checks fail as intended (gate ABOVE=20 and =6). OPEN: UNSIGNED by the guardian (needs consent to run it in the starter repo), extraction not run in Studio, keep criterion (>= 2 pieces assembled faster than writing them) only measurable in T6.
T5 playtest bot: resume driver (odd/tasks/playtest-bot.md Handoff) - pending, deferred by the user
T6 S6 trial tycoon with keep/discard report - specified in odd/tasks/tycoon-trial.md (slice 1, stance aggressive); pending

## Slice boundary
2026-11-30: feat/v3-1-evidence passed ~400 authored lines (506) at commit 5314ca2. Slice 1 = v3.1 rules (01fa7eb, bf8da27); slice 2 = playtest spike docs; slice 3 = lenses, economy skill, Blender templates, piece contract. Choose the delivery shape (one PR vs chained PRs) when publishing.

## Log
L1 (user, 2026-11-30): "la idea con este workflow es conseguir lo que promete Metain (lo que promete no lo que es) como lo ves?"
L2 (user): "queda para desp, me interesa lo otro" -> asked which; answer "todo" (all four capabilities).
L3 (user, earlier): quoted in S1 and S5.
