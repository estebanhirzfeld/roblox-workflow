---
name: roblox-gameplay
description: "Trigger: write Roblox core gameplay systems: server-authoritative loop, rounds/state machine, spawners, pickups, combat hits, currency/progression hooks via the guarded API, NPC/enemy AI and PathfindingService, raycasts/overlap queries, collision groups, physics constraints, network ownership; 2-3 client gate f and reward-handler gate g."
---

# Roblox gameplay systems

Serves fastfood station 1 (core loop, builders on their allowed edit surfaces), and blocking gates **f** (2-3 client test when >1 player per server) and **g** (every reward-granting remote/Touched/ProximityPrompt/ClickDetector validated server-side: distance, rate, state; atomic reset). Data, purchases, currency storage, `ProcessReceipt` and the validation layer are guardian-owned: see "Guarded API".

## Contract for every system
1. State lives on the server in one module that owns it; clients send intents and render replicated state (attributes, remotes) [1].
2. Validate every client value (type, range, finite number) and every action's distance/timing/permission; rate-limit each trigger path, including Touched, ProximityPrompt and ClickDetector [1].
3. Config (tunables) in a data module, not magic numbers in handlers. Numbers you pick are heuristics until playtested.
4. Lifecycle-safe: late joiners, respawn (character is recreated), leaving mid-action, server shutdown.
5. Reuse a verified piece (`docs/piece-contract.md`) before writing new code; an unverified piece is not used at station 1.

## Guarded API (currency, data, purchases)
- Never write `DataStore`, `ProcessReceipt`, currency balances or reward grants from gameplay code. Call the guardian-owned module (add/spend returning success) and treat `false`/`nil` as "denied": no reward, no UI change.
- Gameplay only decides WHEN a reward is earned; the guarded module decides if it is valid. Code that bypasses it counts as UNSIGNED (R3) and blocks station 3.
- Log earn/sink moments with `AnalyticsService:LogEconomyEvent` / `LogFunnelStepEvent` / `LogCustomEvent` for station 5 [2].

## Rounds / state machine (design pattern, not a doc rule)
States such as `Intermission -> Running -> Results`, one server-side owner, state exposed as an attribute. **Atomic reset (gate g)**: do not reopen the game state (start accepting input/rewards) until every yielding rebuild, spawn and cleanup of the previous round has finished; late events from the old round are rejected by a round id.

## Spatial queries (prefer over Touched for decisions)
- `workspace:Raycast(origin, direction, params)`; the direction's length is the range. Swept volumes: `Spherecast`, `Blockcast`; overlaps: `GetPartBoundsInRadius/InBox` with `OverlapParams` [3].
- Reuse one `RaycastParams`/`OverlapParams`; use `ExcludeInstances`/`IncludeInstances` (they supersede `FilterDescendantsInstances`) [3].
- `Touched` fires only from physical contact, can fire repeatedly, and is not hit detection: debounce and validate server-side; set `CanTouch=false` on parts that need no events [4].
- `CanQuery=false` hides debug/decoration parts from casts. Collision groups: `workspace:RegisterCollisionGroup`, `CollisionGroupSetCollidable`, `part.CollisionGroup = "Name"`; max 32 groups [4][5].
- Impact data (FX/audio by speed): `BasePart:BindToCollisionSummaries`; it reports only where the part is simulated, so replicate through your own validated remote [4].

## NPCs and pathfinding
- NPC logic on the server; one manager loop over tagged NPCs (`CollectionService`), not a script + `while` per NPC. Cosmetics may run on clients.
- `PathfindingService:CreatePath({AgentRadius, AgentHeight, AgentCanJump, AgentCanClimb, WaypointSpacing, Costs})`, then `path:ComputeAsync(a, b)` inside `pcall` and check `path.Status`; `ComputeAsync` yields, so never every frame for every NPC [6].
- Limits: 3,000 studs start-to-goal and a 20,000-node budget; both fail as a bad Status. Use intermediate goals [6].
- `Path.Blocked` to recompute; `PathfindingModifier` (Label matched in `Costs`, `PassThrough`) and `PathfindingLink` shape routes [6].
- `Humanoid:MoveTo` times out after 8 s: re-issue for long walks and handle "not reached" [7]. `Humanoid:TakeDamage` respects `ForceField` [7].
- State machine for behaviour (`Idle -> Chase -> Attack -> Return`), fixed think rate, leash range, line-of-sight raycast before pathfinding. Ranges/rates are heuristics: tune by playtest.

## Physics
- Movers: `LinearVelocity`, `AlignPosition`, `AlignOrientation`, `VectorForce` replace deprecated BodyMovers; each needs an `Attachment` [8].
- Weld with `WeldConstraint`; anchor static geometry; move models with `PivotTo`.
- **Network ownership**: the server auto-assigns unanchored parts to a nearby client, which can then manipulate them (exploit). Server-side `part:SetNetworkOwner(nil)` for gameplay-critical objects; `SetNetworkOwner(player)` for a driven vehicle; anchored parts are always server-owned; do not flip every frame [9].

## Gate f (2-3 clients)
Operator runs `Test > Clients and Servers` with 2-3 clients: each client sees consistent state, rewards go to the right player, leaving mid-round leaves no stuck state. Evidence per R6.

## Sources
1. https://create.roblox.com/docs/scripting/security/client-server-boundary (validate everything, rate limiting)
2. https://create.roblox.com/docs/reference/engine/classes/AnalyticsService
3. https://create.roblox.com/docs/reference/engine/classes/WorldRoot , https://create.roblox.com/docs/reference/engine/datatypes/RaycastParams
4. https://create.roblox.com/docs/workspace/collisions
5. https://create.roblox.com/docs/reference/engine/classes/PhysicsService (GetMaxCollisionGroups: 32)
6. https://create.roblox.com/docs/characters/pathfinding
7. https://create.roblox.com/docs/reference/engine/classes/Humanoid (MoveTo, TakeDamage)
8. https://create.roblox.com/docs/physics/mover-constraints
9. https://create.roblox.com/docs/physics/network-ownership

## Unverified (from third-party pack)
Dropped or heuristic only: think rate 10/s, path budget 30/s, detect/attack/leash ranges, combo timings/knockback numbers, car suspension/drive values, "100 NPCs at 60 fps" measurements, `Shapecast` Margin/SizeGradient, `AuthorityMode = Server` details (check `projects/server-authority` docs before adopting), `Character Controller Library` (beta), obby/inventory/shop recipes (not in docs).
