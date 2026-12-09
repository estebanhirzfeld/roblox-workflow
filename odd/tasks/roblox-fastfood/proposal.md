# Proposal: "Fastfood" Roblox workflow for Gentle Shell (multi-agent)

Status: PROPOSAL under Judgment Day. Nothing implemented yet.

## Goal (user's words, Spanish, verbatim)
- "estoy queriendo tener un entorno para crear juegos de roblox con ia, la idea es trabajar como se trbaja desarrollo convencional con gentle-shell, pero orientado a roblox"
- "ya que gentle tiene mucha ceremonia y los juegos de roblox tienen que estar listos en poco tiempo"
- "La idea es no quemar los toques, sino tener algo más pulido con agentes múltiples y demás, así como venimos trabajando. Pero bueno, que se ajuste a este manifiesto"
- "Primero que tenemos que rehacer, el tema de las skills, el tema del workflow, no sé si el template o lo que sea, pero ordenamos todo eso primero y después lo incluimos a lo que es este desarrollo de Ice Cream Chaos."
- Ceremony answer: "tiene que ser fastfood"

## Decisions already made by the user (NOT open for judging)
- D1. One single own family of Roblox skills, versioned in the workflow repo (replace the 3 overlapping families).
- D2. The manifesto is respected as written, including FOMO messaging ("Perderás esta recompensa exclusiva si no vuelves mañana"). Only Roblox platform policy limits it.
- D3. Unsourced numbers in the manifesto (99% single-player fail, 2%->4.7% CTR, 36 thumbnails, $12/day) are heuristics, not gates.
- D4. Studio plugins (Archimedes, Context Tools, Lighting Shading, CFS, Moon Animator 2) are a human kit; agents get code equivalents.
- D5. Rojo vs the existing Python->.rbxlx build of Ice Cream Chaos is decided LATER (task T6), not now.
- D6. Multi-agent is kept (the user wants agents, not a single inline writer).
- D7. (added after round-1 discovery, user decision) Only OUR skills are installed. The third-party packs (scenario-roblox-*, the 23 Ice-Cream-Chaos project skills, the 9 unversioned design-pack skills) were never reviewed: they become read-only source material. Each of our skills is written by reading the mapped sources and keeping only what is verified against official Roblox documentation.

## Source material (read these)
- Manifestos: /Users/macpro/Desktop/manifiesto-final-juego-viral-roblox.md, /Users/macpro/Desktop/manifiesto-desarrollador-roblox.md, /Users/macpro/Desktop/guia-pulido-juegos-roblox.md, /Users/macpro/Desktop/optimizacion-ctr-miniaturas-roblox.md
- Current 15-stage pipeline skill: /Users/macpro/Desktop/a/roblox-workflow/global/skills/roblox-gentle-pipeline/SKILL.md (installed copy: /Users/macpro/.agents/skills/roblox-gentle-pipeline/SKILL.md)
- Workflow repo: /Users/macpro/Desktop/a/roblox-workflow (README.md, docs/, tools/, global/agents/, global/skills/, odd/tasks/)
- Starter template: /Users/macpro/Desktop/a/roblox-starter (tools/check.sh, tools/test-all.sh, pieces/, docs/contracts.md, art/style.json)
- Profile: /Users/macpro/.gentle-shell/config/gentle-ai/profiles.json (entry "roblox") and profile-fallbacks.json
- Skill families today (49 total): /Users/macpro/.agents/skills/roblox-* (12), /Users/macpro/.agents/skills/scenario-roblox-* (14), /Users/macpro/Documents/Projects/Ice-Cream-Chaos/.agents/skills/roblox-* (23)
- Target game (later adoption): /Users/macpro/Documents/Projects/Ice-Cream-Chaos (Python builds .rbxlx, ~9.2k Luau lines, no Rojo/lint, Studio/Lupa scenario tests)

## Known facts from exploration
- F1. Profile doc (docs/profile-roblox.md) says builder/worker = glm; profiles.json uses deepseek-v4-flash.
- F2. Critic fallback goes to Gemini (same family as art director), contradicting the documented rule.
- F3. Only piece in the starter (checkpoints) is not guardian-signed and never ran in Studio.
- F4. Only 3 of the 12 ~/.agents/skills/roblox-* are versioned in the workflow repo; roblox-exito (loaded by the pipeline) is not.

## Proposed design

### The line (6 stations, each time-boxed)
The ORCHESTRATOR is the Studio OPERATOR (vision-capable): the only Studio driver and the only capture/evidence owner unless it explicitly hands Studio to the asset artist (see R2).

| # | Station | Who | Output |
|---|---|---|---|
| 0 | Order (Pedido) | orchestrator + roblox-trends | Proven loop + unique twist + 1-page contract (manifesto MVP rule) |
| 1 | Assembly (Armado) | builders in parallel + verified pieces; guardian `write` for any guarded code not covered by a verified piece | Playable slice, full core loop |
| 2 | Polish (Pulido) | builders + art director; asset artist (meshes/audio, by Studio hand-off) | Manifesto checklist: 5 polish fixes, juicy buttons, <=4-word tutorial with chevrons, FOMO/streak, action-reaction (sound+pop+shake) |
| 3 | Control | operator produces evidence; critic (1 pass) judges; guardian ALWAYS runs `policy` + exploit review, and `sign` for guarded code | Evidence on disk + blocking gates (R5) + policy `clear` |
| 4 | Storefront (Vitrina) | art director | Icon + thumbnails per CTR checklist (3 promises), publish with human OK |
| 5 | Register (Caja) | orchestrator + analytics | D1/D7/playtime/bounce/CTR -> kill / iterate / scale |

### Fixed line rules
- R1. Max 2 fix passes per station, then ship.
- R2. Studio has one driver: the operator. The asset artist uses Studio only by explicit hand-off: the operator stops capturing, the asset artist works in Edit mode and returns `studio_state` (mode Edit, AssetStaging clean, save_place ok); the operator verifies it before resuming. No other agent touches Studio. Every station that touches Studio starts with the sync probe (Rojo alive or the project's build re-run, plus one recently changed file confirmed in Studio); on failure STOP, never debug code first.
- R3. Data and purchase safety is non-negotiable (guardian owns DataStore/ProcessReceipt/currency and the validation layer). Guarded code needs guardian `sign` on the exact commit after a fresh green test run + check; any later edit voids the signature; guarded code written by anyone else counts as UNSIGNED. Unsigned guarded code blocks station 3.
- R4. Old gates 3 (perf), 5 (visual bar), 7 (session arc), 8 (feel) become advisory, not blocking.
- R5. Station 3 blocking gates: (a) console clean, (b) loop played by human, (c) phone HUD in 2 aspect ratios, (d) first minute clear, (e) data persistence + rejoin Verified whenever the game saves anything (streaks/daily rewards included), (f) 2-3 client test whenever >1 player per server, (g) guardian `policy` clear + every remote/Touched/ProximityPrompt/ClickDetector reward handler validated server-side (exploit review), for every game regardless of data. An unverified blocking gate blocks pass.
- R6. Evidence on disk: the operator writes `artifacts/<slice>/` with console.txt, stats.json, timed captures (t=2/10/30 s) per camera, the 2 phone captures, one labelled contact sheet. Gates are judged only from these files and the human's own report, never from worker prose.
- R7. Worker safety: parallel builders only on disjoint `## Allowed edit surfaces` declared in the contract; one writer per path. After EVERY worker the parent runs `git status --porcelain`, `git diff --stat` and the project check; an empty or out-of-surface diff is rejected even if the worker says completed. A flash-model failure escalates that task to the pinned writer. Shared/large files and guarded call sites go to the pinned writer.

### Single skill family (17 installed, versioned in roblox-workflow/global/skills)
- Flow (4): roblox-fastfood (replaces roblox-gentle-pipeline + roblox-exito), roblox-manifesto (criteria + human kit), roblox-launch (thumbnails, publish, metrics/analytics), roblox-polish.
- Technical (11): roblox-luau, roblox-architecture (+tooling+testing+code review), roblox-data (+purchases/ProcessReceipt), roblox-networking (+security/exploits), roblox-ui (+input), roblox-gameplay (systems, npc, physics), roblox-world (building, lighting, environment, assets), roblox-performance, roblox-studio-mcp, roblox-feel (animation, audio, VFX: ParticleEmitter/Beam/Trail, Audio API), roblox-policy (Community Standards, paid random items/PolicyService/odds, TextService filtering of player text, FOMO/timer limits, store/audio licensing).
- Kept (2): roblox-trends, roblox-economy (from roblox-economy-monetization).

Source map (every existing skill -> destination; per D7 sources are read-only inputs):
| Source | Destination |
|---|---|
| project roblox-analytics-liveops | roblox-launch |
| project roblox-architecture, scenario-roblox-architecture | roblox-architecture |
| project roblox-audio, roblox-characters-animation; scenario-roblox-animation, scenario-roblox-vfx-audio; global roblox-animation-audio-feedback | roblox-feel (+ roblox-polish checklist) |
| project roblox-code-review | roblox-architecture (review checklist) + roblox-networking (exploit checklist) |
| project roblox-data-stores, scenario-roblox-data | roblox-data |
| project roblox-game-systems, roblox-npc-ai, roblox-physics; scenario-roblox-gameplay | roblox-gameplay |
| project roblox-input, roblox-ui; scenario-roblox-ui; global roblox-game-ux | roblox-ui |
| project roblox-luau, scenario-roblox-luau | roblox-luau |
| project roblox-monetization, scenario-roblox-monetization | roblox-data (receipts) + roblox-policy (paid random) + roblox-launch (analytics, pricing) |
| project roblox-networking, roblox-security; scenario-roblox-networking | roblox-networking |
| project roblox-performance, scenario-roblox-performance | roblox-performance |
| project roblox-studio-mcp, scenario-roblox-expert | roblox-studio-mcp |
| project roblox-testing, roblox-tooling; scenario-roblox-tooling | roblox-architecture |
| project roblox-text-chat; global roblox-policy-compliance | roblox-policy |
| project roblox-world-building; scenario-roblox-environment, scenario-roblox-assets; global roblox-world-level-design | roblox-world |
| project roblox-open-cloud, roblox-teleport-matchmaking | deferred: reference only until a game needs them |
| global roblox-exito, roblox-game-ideas, roblox-genre-patterns | roblox-fastfood (station 0) |
| global roblox-quest-progression-systems, roblox-retention-monetization | roblox-manifesto (progression/FOMO pillars) + roblox-economy |
| global roblox-economy-balancing, roblox-economy-monetization | roblox-economy |
| global roblox-trends | roblox-trends |
| global roblox-gentle-pipeline | archived (Q1); its design-lenses.md and templates/blender move into roblox-fastfood |

Third-party installs are removed only after our replacement for that topic exists (staged, with backup). The Ice-Cream-Chaos project copies are untouched until T7.

### Agents
Keep the 5 roles mapped to stations above: builder (1, 2), art director (2, 4), asset artist (2, by hand-off), critic (3), guardian (1 `write`, 3 `policy`+exploit review+`sign`).

### Tasks
- T1 roblox-fastfood skill + manifesto as reference
- T2 write our skill family per the source map, update install-global.sh
- T3 adjust agents to stations
- T4 fix profile drift (F1, F2)
- T5 starter pieces menu: currency, save, daily reward, juicy button, tutorial arrow. Each piece must meet the full bar in roblox-workflow/docs/piece-contract.md (check-piece, check, Lune tests with hostile cases, guardian `sign` for guarded pieces, one Studio Play run, restart-safe). An unverified piece is not used at station 1; guarded code is then written by the guardian and signed per R3.
- T6 compare Rojo vs Python build (later)
- T7 adopt Ice Cream Chaos

## RESOLVED QUESTION (both judges: archive)
Q1. What happens to the current 15-stage pipeline: (a) delete it (git history keeps it), or (b) archive it under references/ as a "graduation" path for games that prove traction. Each judge MUST answer this with one SUGGESTION row whose evidence_claim starts with "Q1: delete" or "Q1: archive" and gives the reason.
