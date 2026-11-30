---
name: roblox-economy-monetization
description: Trigger: designing a Roblox game economy, progression curve, rewards, pain points, game passes, developer products, shop or paid random items (gacha, loot boxes, spin wheels), or balancing a tycoon/simulator. Fair, policy-safe monetization design plus a deterministic economy simulation to run before building.
---

# Roblox economy and monetization (design first, simulate before building)

Pairs with `roblox-gentle-pipeline` (stages 1, 4, 12, 13), `~/.agents/skills/roblox-gentle-pipeline/references/design-lenses.md` lens 7, and the guardian `policy` mode. The human decides what is sold and its price; this skill proposes and tests.

## Principle
Revenue comes from players who enjoy the loop and want it to be smoother, faster or more expressive. Sell **time, convenience and expression**. Never sell the only way forward. Roblox players downvote strategies they dislike, and Roblox itself warns against several patterns below.

## Process
1. **Name the loop and the return reason** (contracts). List the resources: sources (where they come from), sinks (where they go), and the time it takes a free player to feel progress.
2. **Map friction points**: each wait, grind, limit or inconvenience, with duration, the free path, and what a purchase could change. Keep a friction point only if it creates anticipation or a choice.
3. **Place purchases at friction, not before fun**: pick 3-6 offers from the menu below; every offer states what it changes (time, convenience, expression) and what the free player still gets.
4. **Simulate** (`templates/economy-sim.luau`, runs in Lune with no Studio and no physics): encode costs, income and the buyer policy; assert time-to-each-upgrade for a free player and for each purchase. Fix curves until the assertions hold; commit the sim as a test next to the game.
5. **Policy**: guardian `policy` returns `clear` before any offer ships (see Red lines).

## Offer menu (what to sell)
| Kind | Roblox product | Examples | Notes |
|---|---|---|---|
| Convenience | Pass (one time) | auto-collect, faster walk, extra inventory/plots, skip a tutorial gate | Permanent; must not remove the need to play |
| Multipliers | Pass or product | x2 income (pass) or 15-30 min boost (product) | Cap the stack; simulate free-vs-boosted time (boost should shorten, not replace, the curve) |
| Time packs | Developer product (repeatable) | currency pack equal to N minutes of current income | Price from the sim: N minutes of the player's current income, so it stays fair at every stage |
| Expression | Pass or product | cosmetics, trails, themes, name tags, pets that do not change power | Safest revenue; no balance risk |
| Access | Pass | VIP area with cosmetic/social value, private server | Not a power shortcut |
| Starter pack | Product (once) | small bundle of the above for new players | Roblox recommends it; keep it a good deal, not a trap |
| Season/long goals | Pass | tiered rewards earned by playing | A free track always exists |
Use several price points: Roblox notes this appeals to casual spenders and dedicated fans, and repeatable purchases have no spending ceiling.

## Rewards and return reasons
Short goal (this minute), mid goal (this session), long goal (this week). Daily/streak rewards are fine when they are a bonus, never a punishment for missing a day. Update cadence matters: small updates every 1-2 weeks, big ones every 2-3 months, with earned (not only bought) access to new content.

## Red lines (guardian `policy` enforces)
- No progress, area or required item locked behind payment with no free path.
- No fake scarcity: never claim "almost out of stock" or "limited time" if untrue; no countdown that restarts; discounts must be real, not permanent and not for seconds.
- No pushy copy aimed at minors: prefer "View Item", "See Price", "Open Shop"; never "LAST CHANCE, ACT NOW" or "BUY BEFORE IT'S GONE".
- Appointment mechanics and timers that can be bought off or skipped are unpopular and not recommended; if you use a wait, the free player must finish it by playing.
- **Paid random items** (anything bought with Robux, directly or via paid currency such as gems or spin tickets, that yields a random outcome, including luck boosts and pity systems): list every outcome with its exact odds as percentages summing to 100% **before purchase**; update odds per player when an outcome can only be won once; show boost effects numerically and update odds while active; call `PolicyService:GetPolicyInfoForPlayerAsync` and honor `ArePaidRandomItemsRestricted` (offer an unpaid earnable path, a disclosed fixed order, a direct priced purchase, or hide/block it) and `IsPaidItemTradingAllowed`. Default recommendation: avoid paid random items entirely unless the human asks for them.
- Purchases are guardian-owned code: one idempotent `ProcessReceipt`, grant saved before returning, no client-decided prices or grants.

## Simulation rules (deterministic)
- Pure Luau, fixed time step, no randomness (or a seeded PRNG written in the file). Same inputs, same outputs, exact numbers asserted.
- Model what actually matters: generators with `cost = base * growth^owned`, income per second, upgrades, boosts, and a buyer policy (greedy best payback is a good default "reasonable player").
- `templates/economy-sim.luau` asserts exactly: every generator is bought at least once by a free player within the simulated time (no dead end or wall); first generator bought by `MAX_FIRST_BUY` (60 s); last generator bought by `MAX_LAST_BUY` (1200 s) and not before `MIN_LAST_BUY` (120 s); each generator's first buy at least `MIN_STAGE_GAP` (5 s) after the previous one; an x2 boost speeds the last generator by 1.3x-2.5x. Tune these constants with the contracts' numbers. It does not model upgrades, prestige, or income outside the listed generators.
- Label results "model" until a real playtest confirms pacing; the sim proves the math, not the fun.

## Common balance defects the sim should catch
Within the modelled generators: untuned walls or dead ends (a generator never bought, or bought after the upper bound), a too-trivial curve (last generator bought before `MIN_LAST_BUY`, or stages skipped under `MIN_STAGE_GAP`), boosts outside the 1.3x-2.5x band, and first-purchase delay that is too long (aim: first upgrade within the first minute).
