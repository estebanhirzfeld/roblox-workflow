# T6 trial: floating-island dragon tycoon, slice 1
Purpose: the trial that decides keep/discard for the out-of-the-box capabilities (odd/tasks/out-of-the-box.md S1-S6) on a game with player data, purchases, rejoin and multiplayer. The game concept comes from the human (written with another assistant); the concept images are art direction, not a pass bar.

## Specs
S1 Concept (human's text, kept as the design source): "un Tycoon Absurdo con 'Fricción Divertida' + Dopamina Inmediata"; core loop: "Tus droppers no tiran cubos; tiran ingredientes ridículos (ej. Lágrimas de Noob, Uranio Arcano, Empanada Cósmica) hacia un caldero gigante"; social chaos: "Cada 3 minutos ocurre un 'Evento de Luna Rara' en el centro del mapa"; islands: "y si lo hacemos como islas flotantes en las que nos movemos con los dragones?"; early transport rule: "el jugador tiene que tener un dragón básico o puente mágico desde los primeros 2 minutos".
S2 Stance (human): "La agresiva de gemini (hay que corregir la skill)". Applied: roblox-economy-monetization now has `monetization stance: fair | aggressive`; platform rules (odds + PolicyService, no fake scarcity, no pushy copy, idempotent receipts) hold in both. This game: stance = aggressive.
S3 Scope (human): "Rebanada 1: isla base + economía + datos/compras". Slice 1 contains: one base plot with cauldron and 3 droppers, the cash loop, upgrades, server-authoritative economy, DataStore save and rejoin, Developer Products and passes with one idempotent `ProcessReceipt`, offers from the aggressive kit limited to: auto-collect pass, overcharge x10 for 2 min (product), contextual "skip floor" product, one cosmetic. NOT in slice 1: dragon flight, central island events, paid random egg, paid interference (sabotage, ragdoll), PvP.
S4 Economy first: a Lune simulation (templates/economy-sim.luau) with the real numbers, tuned before any build; its measured pacing is compared with a human playtest (keep criterion S1 of out-of-the-box).
S5 Guarded code (data, purchases, currency, remotes) is written or reviewed by the guardian and signed; the `checkpoints` piece is NOT used in slice 1 (no stages).
S6 Evidence: every claim is Verified/Assumed/Unverified with the command or capture; gates reported pass|fail|unverified; the human gives the `fun` verdict.

## Risks recorded up front
- No revenue, retention or conversion figure exists for this concept (unverified claims in the source text: "convierte bien", "vende el doble"). Instrument offers with AnalyticsService funnels.
- Market data (2026-11-30 snapshot, 327 games): only 3 titles contain "tycoon" (max 7,264 playing); the leaders are "steal"-style games (Steal An Egg 683,935). This concept is closer to those than to a passive tycoon; slice 1 does not test that.
- Flight (slice 2) is the largest technical risk (mobile control, network ownership, streaming pop-in); prototype it before building around it.
- Publishing a place and enabling API access are human steps; Studio operator and `rojo serve` human steps as in the pipeline.

## Tasks
T1 contracts.md for slice 1 - DONE as a drop-in draft: odd/tasks/tycoon-trial/rebanada-1-contracts.md, with numbers from odd/tasks/tycoon-trial/economy-sim.luau (lune run: ECONOMY_OK; first buys 25/213/538 s; x2 = 2.00x). Copy it to the new game's docs/contracts.md and re-run the sim there.
T2 economy numbers + Lune sim tuned - pending
T3 game repo from the starter (roblox-new-game), slice 0 (needs the starter pushed) - pending
T4 guarded modules: data, currency, purchases (guardian write) - pending
T5 build the base island and the cash loop - pending
T6 offers wired to ProcessReceipt, policy review, sign - pending
T7 playtest, gates, human fun verdict, keep/discard report - pending

## Log
L1 (human): "esto me tiro gemini" + concept text, image and screenshot (AI-generated mockups, not Roblox captures).
L2 (human): stance "La agresiva de gemini (hay que corregir la skill)"; scope "Rebanada 1: isla base + economía + datos/compras".
