---
name: roblox-economy
description: Trigger: designing a Roblox game economy, progression curve, rewards, pain points, game passes, developer products, shop or paid random items (gacha, loot boxes, spin wheels), or balancing a tycoon/simulator. Fair, policy-safe monetization design plus a deterministic economy simulation to run before building.
---

# Roblox economy and monetization (design first, simulate before building)

Pairs with `roblox-fastfood` (Order, Assembly and Control stations), the design lenses of `roblox-fastfood` (lens 7), and the guardian `policy` mode. The human decides the stance, what is sold and its price; this skill proposes and tests.

## Principle and stance
Revenue comes from players who enjoy the loop and want it smoother, faster, more expressive or more competitive. The **human chooses a stance per game** and records it in `docs/contracts.md` (`monetization stance: fair | aggressive`). Ask once at fastfood station Order if it is missing; never infer it.
- **Platform rules** (below) apply in BOTH stances: they are Roblox requirements or restrictions, not taste.
- **fair**: sell time, convenience and expression only; no paid random items; no purchase can hurt another player's progress.
- **aggressive**: also allows paid random items (with the mandatory disclosure), contextual skip offers, short overcharge boosts, and paid interference with other players that has free counterplay. It is a conversion-first design: expect more revenue per payer AND more downvotes, churn and moderation risk. State that trade-off to the human; do not hide it.
No revenue or conversion figure in this repository is measured: any "converts better" claim (including from other assistants) is unverified until the game's own funnel shows it. Instrument offers with `AnalyticsService` funnels and run A/B experiments before tuning prices.

## Process
1. **Name the loop and the return reason** (contracts). List the resources: sources (where they come from), sinks (where they go), and the time it takes a free player to feel progress.
2. **Map friction points**: each wait, grind, limit or inconvenience, with duration, the free path, and what a purchase could change. Keep a friction point only if it creates anticipation or a choice.
3. **Place purchases at friction, not before fun**: pick 3-6 offers from the menu below; every offer states what it changes (time, convenience, expression) and what the free player still gets.
4. **Simulate** (`templates/economy-sim.luau`, runs in Lune with no Studio and no physics): encode costs, income and the buyer policy; assert time-to-each-upgrade for a free player and for each purchase. Fix curves until the assertions hold; commit the sim as a test next to the game.
5. **Policy**: guardian `policy` returns `clear` on the platform rules before any offer ships; in aggressive stance it also lists the stance risks as notes (not blockers).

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

## Platform rules (both stances; guardian `policy` enforces)
- **Paid random items** (anything bought with Robux, directly or through paid currency such as gems or spin tickets, that yields a random outcome, including luck boosts and pity systems): list every outcome with its exact odds as percentages summing to 100% **before purchase** (a clickable details view when there are many; a lone (i) icon is not enough); update the odds per player when an outcome can be won only once; show boost effects numerically and update the odds while they are active; call `PolicyService:GetPolicyInfoForPlayerAsync` and honor `ArePaidRandomItemsRestricted` (provide an unpaid earnable path, a disclosed fixed order, a direct priced purchase, or hide or block it) and `IsPaidItemTradingAllowed`.
- **Claims must be true** (deceptive content used to drive monetization is prohibited): never claim "almost out of stock" or "limited time" if untrue; a countdown reflects a real end (server time or data); a discount is a real discount. FOMO wording from `roblox-manifesto` is allowed when the claim is true. Source: `roblox-policy`.
- Purchases are guardian-owned code: one idempotent `ProcessReceipt` backed by a persisted ledger, the grant saved before `PurchaseGranted`, no client-decided prices or grants, prices shown before every prompt.

## Fair-stance rules (taste; optional in aggressive)
- Stance notes, not verified Roblox prohibitions (guardian reports them as `notes`, never blockers): restarting countdowns, pushy copy toward minors (prefer "View Item", "See Price", "Open Shop" over "LAST CHANCE, ACT NOW"), permanent or seconds-long discounts.
- No progress, area or required item locked behind payment with no free path.
- No paid random items; no product that harms another player's progress or income.
- Appointment mechanics and timers that can be bought off are unpopular; a wait must be finishable by playing.

## Aggressive-stance design kit (what the stance adds, and its guards)
| Mechanic | How to do it | Guard that stays |
|---|---|---|
| Paid random egg or crate | Rarity tiers with disclosed odds; sell the roll, not a guaranteed grind-wall | Platform rules above; consider a pity or fixed-order path for restricted players; cap income multipliers so one roll cannot end the game |
| Contextual skip | Show "skip floor / unlock now" only when the player is close to the next cost, with the price visible | Neutral copy; never fake urgency |
| Overcharge | Short x10 income burst with loud feedback visible to the server | Cap stacking; simulate free vs overcharged time |
| Interference product | Paid meteor, toads or ragdoll aimed at a rival | Free counterplay (shield, cooldown, opt-out zone, no disabling of income for non-payers longer than a few seconds); never a way to block progress |
| Status goods | Visible auras, mounts, tags | None needed; safest revenue |
Aggressive does not remove the free path: a player who never pays must still be able to play and progress. The simulation's dead-end check asserts that every generator is reachable for a free player; it does NOT assert that the free pace is acceptable: that needs a human playtest.

## Simulation rules (deterministic)
- Pure Luau, fixed time step, no randomness (or a seeded PRNG written in the file). Same inputs, same outputs, exact numbers asserted.
- Model what actually matters: generators with `cost = base * growth^owned`, income per second, upgrades, boosts, and a buyer policy (greedy best payback is a good default "reasonable player").
- `templates/economy-sim.luau` asserts exactly: every generator is bought at least once by a free player within the simulated time (no dead end or wall); first generator bought by `MAX_FIRST_BUY` (60 s); last generator bought by `MAX_LAST_BUY` (1200 s) and not before `MIN_LAST_BUY` (120 s); each generator's first buy at least `MIN_STAGE_GAP` (5 s) after the previous one; an x2 boost speeds the last generator by 1.3x-2.5x. Tune these constants with the contracts' numbers. It does not model upgrades, prestige, or income outside the listed generators.
- Label results "model" until a real playtest confirms pacing; the sim proves the math, not the fun.

## Common balance defects the sim should catch
Within the modelled generators: untuned walls or dead ends (a generator never bought, or bought after the upper bound), a too-trivial curve (last generator bought before `MIN_LAST_BUY`, or stages skipped under `MIN_STAGE_GAP`), boosts outside the 1.3x-2.5x band, and first-purchase delay that is too long (aim: first upgrade within the first minute).
