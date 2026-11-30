# Contracts — tycoon-trial, slice 1 (copy to `docs/contracts.md` of the new game repo)
Draft for `roblox-new-game tycoon-magic`. Source: `odd/tasks/tycoon-trial.md` (spec) and the human's concept.
`monetization stance: aggressive` (human's choice; platform rules from `roblox-economy-monetization` still apply).
Every number below marked `model` comes from `economy-sim.luau` in this folder; re-run it after any change.

## Core loop
A mage owns a floating base with a cauldron. Three droppers drop absurd ingredients onto a conveyor that feeds the
cauldron; the cauldron pays Caos Cash. Cash buys more droppers and levels (buttons on the base floor). Slice 1 has no
flight and no PvP: the player stays on their island and grows it.
- Resources: Caos Cash (only currency in slice 1). Gems are shown in the concept but are NOT in slice 1.
- Return reason: next dropper level and a bigger island (progress), plus the offers below.

## First 60 seconds
1. Spawn on the base island, cauldron already trickling `1` cash/s (`model`).
2. The first dropper button is 25 cash away: the player presses it at ~25 s (`model`) and sees ingredients drop.
3. A second button ("Uranio Arcano", 300) is visible from the start so the goal is obvious without text.
4. No tutorial text; the toast on the first purchase is the only instruction (world-plus-HUD onboarding).

## Session scenario
Real input only. A step counts only if a person (or a driver that moves the character like a person) triggers it.
1. Join. Expect: `SessionState == "running"` on `Workspace`, `CaosCash == 0`, character on the base island pad.
2. Walk to the "Lágrimas de Noob" button and press it (ProximityPrompt, `E`). Expect: cash −25, dropper level 1, ingredients start dropping, cauldron income 1 → 2/s.
3. Stand still 30 s. Expect: cash grows ~2/s, the next button lights up when affordable.
4. Press the same button again. Expect: level 2, income +1.
5. Walk to "Uranio Arcano" and press it when affordable (`model`: ~213 s). Expect: level 1, income +12/s.
6. Buy the overcharge product (Studio test purchase). Expect: 2 minutes of x2 income, server-visible burst, price shown before the prompt.
7. Leave and rejoin. Expect: cash, dropper levels and owned passes restored; overcharge NOT restored if it expired.
8. Hostile input, each must change nothing: a remote claiming a purchase grant with another player's id; a
   ProximityPrompt pressed from 60 studs away; a rapid-fire prompt press 10x in 1 s; a client-set `CaosCash`.
9. Session end: no timer in slice 1 (open-ended). The restart path is exercised only if a slice-2 session is added.

## Modules and contracts
| Path | Contract |
|---|---|
| `src/shared/Config.luau` | all slice-1 numbers: dropper costs/growth/income, offer ids, overcharge duration. No magic numbers in services. |
| `src/shared/Economy.luau` | pure math: `cost(generator, level)`, `income(levels)`. Engine-free, Lune-testable. |
| `src/shared/Remotes.luau` (starter) | every remote registered through it |
| `src/server/EconomyService.server.luau` | server owns cash and levels; grants only through validated handlers; publishes `CaosCash` attribute and per-dropper `Level` attributes |
| `src/server/Offers.server.luau` (guardian) | one `ProcessReceipt`, ledger, overcharge, passes |
| `src/server/DataService.server.luau` (guardian) | versioned schema, save on leave and `BindToClose`, rejoin |
| `src/build/BaseIsland.server.luau` | idempotent build: island, cauldron, conveyor, 3 dropper buttons, ProximityPrompts; binds `ServerStorage.RebuildWorld` |
| `src/client/Hud.client.luau` | CaosCash, next-level cost, overcharge timer; mobile-safe (Scale, not Offset) |

## Economy (model, `economy-sim.luau`)
| Dropper | Base cost | Growth | Income/s per level | First buy (model) |
|---|---|---|---|---|
| Lágrimas de Noob | 25 | 1.18 | 1 | 25 s |
| Uranio Arcano | 300 | 1.20 | 12 | 213 s |
| Empanada Cósmica | 3500 | 1.22 | 140 | 538 s |
Cauldron trickle: 1/s. x2 overcharge speeds the last dropper by 2.00x. Bounds enforced: first buy ≤ 60 s, last dropper ≤ 20 min and ≥ 2 min, stages ≥ 5 s apart, each dropper reachable for a free player.
The model is the math, not the fun: a human playtest compares real pacing with these numbers (out-of-the-box S1 keep criterion).

## Offers (aggressive stance, slice 1 only)
| Kind | Name | What it does | Guard |
|---|---|---|---|
| Pass | Auto-Collect | collects the cauldron while you are away | does not remove the need to play; no income multiplier |
| Product | Overcharge x10 (2 min) | 10x income for 2 minutes with loud server-wide feedback | price shown before prompt; does not stack; `model`: 2.00x speed-up for x2, so state the x10 the same way and re-simulate |
| Product | Skip floor / unlock now | appears next to the next dropper when the player is within 80% of its cost | neutral copy ("Unlock now", price visible); never fake urgency |
| Pass | Cosmetic: wizard hat and dragon skin | expression only | none needed |
Not in slice 1: paid random egg, sabotage, ragdoll griefing, PvP. Each needs its own slice and the aggressive guards.

## Guardian-owned
`Offers.server.luau`, `DataService.server.luau`, the validation layer in `EconomyService.server.luau`, `Remotes` register API.
Guardian writes or reviews all of it and signs; any later edit voids the signature.

## Look flags (`src/shared/Config.luau`)
`REALISTIC_LIGHTING` from `art/style.json`; slice 1 uses the starter's defaults. The concept images are art direction
(AI-generated mockups, not Studio captures): never a pass bar.

## Non-goals (slice 1)
Dragon flight, central island events, gems, rebirth, PvP, trading, phone-specific UI beyond the emulator check,
multiplayer beyond a 2-client `Test > Clients and Servers` run.
