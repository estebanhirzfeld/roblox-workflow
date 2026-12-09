# Roblox fastfood workflow
Replace the 15-stage pipeline with a fast multi-agent "fastfood" line and one own skill family; then adopt Ice Cream Chaos.
Approved design (Judgment Day APPROVED, 2 blind judges, 1 fix round, 10/10 severe rows verified): `odd/tasks/roblox-fastfood/proposal.md` (frozen rows and fix diff alongside). Read it fully: it is the normative design; the specs below point into it.

## Specs
S1 Goal: "estoy queriendo tener un entorno para crear juegos de roblox con ia, la idea es trabajar como se trbaja desarrollo convencional con gentle-shell, pero orientado a roblox" / "ya que gentle tiene mucha ceremonia y los juegos de roblox tienen que estar listos en poco tiempo" / "tiene que ser fastfood" / "La idea es no quemar los toques, sino tener algo más pulido con agentes múltiples y demás, así como venimos trabajando. Pero bueno, que se ajuste a este manifiesto".
S2 Manifesto sources (respected as written; FOMO included, "no, se respeta el manifiesto"; unsourced numbers are heuristics, "me parece bien mantenerlo como heuristica"): /Users/macpro/Desktop/manifiesto-final-juego-viral-roblox.md, /Users/macpro/Desktop/manifiesto-desarrollador-roblox.md, /Users/macpro/Desktop/guia-pulido-juegos-roblox.md, /Users/macpro/Desktop/optimizacion-ctr-miniaturas-roblox.md. Studio plugins listed there are a human kit; agents get code equivalents.
S3 The line, rules R1-R7, gates and agents: exactly as in proposal.md "Proposed design", amended by S8.
S4 Skills: "a lo mejor deberiamos crear y quedarnos con las nuestras nomas" (D7). Install only our 17 skills (proposal.md "Single skill family" + source map). Third-party packs are read-only sources; keep only what is verified against official Roblox docs. Remove a third-party install only after our replacement for that topic exists, with backup. Ice-Cream-Chaos project skills untouched until T7.
S5 Old pipeline: archived (both judges), not deleted; no frontmatter trigger; its references/design-lenses.md and templates/blender move into roblox-fastfood.
S6 Pieces: full bar of docs/piece-contract.md; an unverified piece is never used at station 1.
S7 Build tooling: "desp lo vemos, mi amigo trabajo con chatgpt sin rojo, de paso ahora vemos cual es mejor" -> T6, decided later; until then the fastfood skill must not assume Rojo only (sync probe = "Rojo alive OR the project's build re-run").
S8 Judgment Day warnings folded in (informational rows, owner's resolution):
- R1 amended: after 2 fix passes on a station with a blocking gate still failing, stop and ask the human: ship, continue (name the pass) or cut. Advisory gates are reported in that question.
- Time boxes per station are stated in the skill (default proposal: Order 1 h, Assembly 1-2 days, Polish 1 day, Control half day, Storefront half day, Register 3-7 days of live data); the human may change them per game.
- Fun verdict: at the end of station 1 the human answers "would you play this loop again?"; no/unsure stops the line before polish (change the mechanic or cut). Design lenses frame the verdict.
- Contract template keeps: module APIs, Remotes register API, attributes/tags, guardian-owned list, monetization stance, `## Session Scenario` (real-input steps, hostile cases), Allowed edit surfaces per builder.
- Session arc stays advisory but atomic reset (no reopen before yielding rebuilds finish) is part of the guardian exploit review (gate g).
- Asset artist: assets/manifest.json stays the persistence record; human listens to audio once.
- Station 5: data source = Creator Hub analytics (and AnalyticsService events instrumented at station 1 via roblox-launch); window and thresholds declared in the contract before publish; the human reads Creator Hub numbers into the report.
- Flow-skill triggers are disjoint: roblox-fastfood = run/plan the line; roblox-manifesto = design criteria only (loaded by fastfood/critic, no build trigger); roblox-polish = station 2 checklist; roblox-launch = thumbnails/publish/metrics.
- T2 updates install-global.sh, check-global.sh and test-all.sh together; suite stays ALL_OK/GLOBAL_OK.
- T4 is a human paste (profile files are human-controlled); re-derive F1/F2 from the live file first.
S9 Building style (user observation, 2026-12-09): many hit experiences look built from Studio primitives, not textured Blender meshes. Default = primitive-first: Parts/WedgeParts/CSG + built-in Materials/MaterialVariants, no upload step; MeshParts/uploaded textures only when a shape cannot be built well from primitives (count, silhouette, performance). Uploaded meshes, images and audio go through Roblox moderation (official asset docs; Asset Manager shows moderation status), so they are planned, not improvised. Forma (headless 3D mesh engine with an MCP server, new) is NOT in the manifestos; evaluate it only as an optional mesh source later, never as a default.

## Tasks
T1 S2,S3,S5,S7,S8,S9: write global/skills/roblox-fastfood (SKILL.md + references/manifesto.md + moved design-lenses + templates/blender + contract template) and global/skills/roblox-manifesto; archive roblox-gentle-pipeline under roblox-fastfood/references/archive/ without trigger; keep test-all/check-global green. Route: worker. Commit: -
T2 S4,S8: write the remaining own skills per the source map (polish, launch, policy, data, networking, luau, architecture, ui, gameplay, world, feel, performance, studio-mcp, economy rename) in slices; update install-global/check-global/test-all; staged removal of third-party global installs with backup. Route: workers per topic group. Commit: -
T3 S3,S8: adjust the 5 agents to stations (guardian always at station 3: policy + exploit review + sign; critic reads manifesto + lenses; operator rules). Route: worker. Commit: -
T4 S8: profile drift: human paste block + docs/profile-roblox.md update. Route: inline + human. Commit: -
T5 S6: starter pieces menu (currency, save, daily reward, juicy button, tutorial arrow) to the piece-contract bar. Route: workers + guardian. Commit: -
T6 S7: compare Rojo vs Python build on Ice Cream Chaos. Route: explore + human. Commit: -
T7 S4: adopt Ice Cream Chaos (contract, gates, project skills replaced). Route: later. Commit: -

## Log
L1 (user, original request): "estoy queriendo tener un entorno para crear juegos de roblox con ia, la idea es trabajar como se trbaja desarrollo convencional con gentle-shell, pero orientado a roblox / ya que gentle tiene mucha ceremonia y los juegos de roblox tienen que estar listos en poco tiempo, para eso cree el profile roblox y estoy viendo de crear skill y demas o como deberia encararlo? tenemos tambien un starter y un workflow, pero nose si es lo optimo, / aca estuve recopilando informacion que me parecio util tambien /Users/macpro/Desktop/guia-pulido-juegos-roblox.md /Users/macpro/Desktop/optimizacion-ctr-miniaturas-roblox.md /Users/macpro/Desktop/manifiesto-final-juego-viral-roblox.md /Users/macpro/Desktop/manifiesto-desarrollador-roblox.md / hice un primer "manifiesto" con el contenido de una fuente y luego hice el "manifiesto definitivo" uniendo varias, realmente no son definitivos, pero creo que tiene criterio relevante"
L2 (user): Ice Cream Chaos is a friend's game built with GPT alone; "lo primero es pulir ... ordenamos todo eso primero y después lo incluimos a lo que es este desarrollo de Ice Cream Chaos". Answers: one own skill family; "tiene que ser fastfood"; build decision later.
L3 (user): "defini con un j-day" for the design and the old pipeline. Judgment Day APPROVED; Q1 archive (both judges).
L4 (user): "Perfecto, hace todo". Branch feat/fastfood created from feat/v3-1-evidence (pre-existing uncommitted change in odd/tasks/tycoon-trial.md left untouched, not ours).
