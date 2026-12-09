---
name: roblox-networking
description: "Trigger: Roblox client-server boundary and anti-exploit work: RemoteEvent/RemoteFunction/UnreliableRemoteEvent design, a shared Remotes register, server-side validation of remote arguments, Touched, ProximityPrompt, ClickDetector and DragDetector reward handlers, rate limiting (token bucket), NaN/inf/type spoofing, network ownership, atomic state transitions and resets, exploit review checklist. Guardian-owned validation layer. Not saving data (roblox-data) or platform policy (roblox-policy)."
---

# Roblox networking and server validation

Guardian-owned. Serves fastfood station 1 (guardian `write`: the `Remotes` register + validation layer) and station 3 gate **R5 g** (every remote / `Touched` / `ProximityPrompt` / `ClickDetector` reward handler validated server-side: distance, rate, state; atomic reset) and the guardian `sign` reachability proof (R3). Data saved by these handlers: `roblox-data`. Text that players send: also `roblox-policy` (filter + 60 s limit).

## Principle
A player controls their whole client: fire any remote with any arguments at any rate, trigger `Touched`/`ProximityPrompt`/`ClickDetector` events from any distance, edit local properties, take network ownership of nearby unanchored parts and move their character. The server owns state, rules and rewards; the client sends input and renders. Design so the abuse is impossible or worthless (sequential checkpoints, server-computed damage, server cooldowns), not detected after the fact.
Keep logic, data and secrets in `ServerScriptService`/`ServerStorage`; anything in `ReplicatedStorage`/`Workspace` and any replicated script can be read.

## Channel choice
| Need | Use |
|---|---|
| Client request, game event, UI update | `RemoteEvent` (reliable, ordered) |
| Continuous or superseded data (aim, cosmetic FX) | `UnreliableRemoteEvent` (may drop/reorder; payload over 1000 bytes is dropped; include a sequence number if order matters) |
| Client asks, server answers | `RemoteFunction` (`InvokeServer` only) |
| State clients read | Attributes / replicated properties set by the server |
Never `InvokeClient` for anything the server depends on: it throws if the client leaves and yields forever if the client returns nothing. Client-to-server remotes are throttled (about 500/s per client per remote type): do not fire them per frame.
Functions cannot cross the boundary; tables are copied (identity, metatables lost); values only visible to the sender arrive as `nil`; avoid `nil` holes in tables.

## Remotes register (one module)
One server module creates every remote, declares its argument check, rate limit and handler. Handlers never connect `OnServerEvent` directly.
```luau
--!strict
-- ServerScriptService/Remotes.luau
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")

type Check = (...any) -> (boolean, ...any) -- returns ok, then the cleaned args
local Remotes = {}
local buckets: { [string]: { [number]: { tokens: number, last: number } } } = {}

local function allow(name: string, userId: number, capacity: number, window: number): boolean
	local per = buckets[name]
	if not per then
		per = {}
		buckets[name] = per
	end
	local now = time()
	local b = per[userId]
	if not b then
		b = { tokens = capacity, last = now }
		per[userId] = b
	end
	b.tokens = math.min(capacity, b.tokens + (now - b.last) * capacity / window)
	b.last = now
	if b.tokens < 1 then return false end
	b.tokens -= 1
	return true
end

Remotes.allow = allow -- other server code (prompts, click handlers) shares the same buckets

function Remotes.define(name: string, check: Check, capacity: number, window: number, handler: (Player, ...any) -> ())
	local remote = Instance.new("RemoteEvent")
	remote.Name = name
	remote.Parent = ReplicatedStorage
	buckets[name] = {}
	remote.OnServerEvent:Connect(function(player: Player, ...: any)
		if not allow(name, player.UserId, capacity, window) then return end
		local ok, a, b, c = check(...)            -- type/shape/range; reject silently
		if not ok then return end
		handler(player, a, b, c)                  -- handler re-checks CONTEXT (alive, distance, state)
	end)
end

Players.PlayerRemoving:Connect(function(p: Player)
	for _, per in buckets do per[p.UserId] = nil end
end)
return Remotes
```
Validation helpers every `check` uses: `typeof(x) == "number" and math.isfinite(x)` (NaN and inf are numbers and pass `<`/`>` range checks), integer/range bounds (quantity >= 1), `typeof(s) == "string" and #s <= MAX`, enums as closed string sets, Instances only if `typeof(i) == "Instance"` AND `i:IsDescendantOf(trustedFolder)` (tables can mimic Instances). Look prices/stats up on the server by id; never accept price, damage or reward amount from the client.

## Context validation (in the handler)
Alive character and humanoid health, player owns the thing, enough resources, distance from the server-side character to the target (with latency tolerance), state allows the action (round running, not already claimed, cooldown elapsed, not mid-reload). Distance uses server-side positions (`HumanoidRootPart.Position`), never a position the client reports. Combat: the client reports origin and target; the server checks origin near the character, target near the reported part, static-geometry raycast, fire rate, ammo, team, alive.

## World triggers (not remotes, same rigor)
- `ProximityPrompt`: exploiters fire events at any range, even when `Enabled` is false on the server; `Enabled`, `MaxActivationDistance`, `RequiresLineOfSight`, `HoldDuration` can be changed client-side; only `Triggered` gets a server distance check (hold/end events get none; hold events are accepted even if server `HoldDuration` is 0).
- `ClickDetector`: no server checks at all; any distance, even disabled or unparented to a clickable part. `DragDetector`: click events unchecked; only `Enabled` and `PermissionPolicy` respected for drags.
- `Touched`: clients can fake or suppress touches (physics owner) and fling parts.
```luau
--!strict
-- Reward on a ProximityPrompt: re-derive everything on the server.
local Remotes = require(game:GetService("ServerScriptService").Remotes)
local MAX_DISTANCE = 12 -- studs: prompt range + latency margin; tune per prompt
prompt.Triggered:Connect(function(player: Player)
	if not prompt.Enabled then return end                       -- server-side intent
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local hum = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	if not root or not hum or hum.Health <= 0 then return end   -- alive, character exists
	if (root.Position - prompt.Parent.Position).Magnitude > MAX_DISTANCE then return end
	if not Remotes.allow("claim", player.UserId, 1, 2) then return end  -- rate / min interaction time
	claim(player)                                               -- atomic claim below
end)
```
If the part is unanchored, a client can take ownership and move it onto their character, defeating distance checks: anchor reward parts or `SetNetworkOwner(nil)`. Real-input tolerance (guardian `sign`): test held jump, airborne or fast crossings, diagonal approach and stale replicated position with margins, plus non-number and hostile values; a margin that rejects honest play is a bug too.

## Atomic state transitions
- Handlers start in order but a yielding handler lets the next one start before it finishes. Check and set shared state with NO yield between them (claim flag, ledger entry, currency deduction), then yield.
- Claim first, grant second: `if claimed[id] then return end; claimed[id] = true; ...yielding work...`. On failure roll back explicitly.
- Reset/round end: set the state `closed`, finish yielding rebuilds and spawns, only then set `open`. Never reopen the claim path while a rebuild is in flight (this is the atomic reset of R5 g).
- Server-side cooldown or token bucket on every client-triggered path; also expensive broadcasts.
- Client-to-client relay (FireAllClients from a client request): server is a gatekeeper (type, rate, permission), not a relay.
- Sub-places: set Access Control for Places to "Secure within universe only" so clients cannot teleport into restricted places.

## Exploit checklist (before `sign`)
- [ ] No client-decided reward, price, damage, currency or target; amounts come from server config.
- [ ] Every `OnServerEvent`/`OnServerInvoke` goes through the register: type, finite, bounds, length, Instance trust, rate.
- [ ] Every `Touched`/`ProximityPrompt`/`ClickDetector`/`DragDetector` reward handler checks enabled state, alive, distance, state, rate.
- [ ] Reachability: `grep` the call sites of each validated entry point; a handler only tests call is a defect.
- [ ] No remote takes a path, instance or code reference to delete, load or `require`.
- [ ] No yield between check and set; claim before grant; atomic reset.
- [ ] Reward parts anchored or ownership controlled; no secrets in replicated containers.
- [ ] Per-player tables cleared on `PlayerRemoving`; no `InvokeClient`; no per-frame remotes.

## Unverified (from third-party pack)
Dropped unless re-checked against docs: bandwidth/CPU budgets, latency-compensation numbers, token-bucket sizes and cooldown values (heuristics, tune per game), movement-speed validation thresholds, the code-review severity table (moved to architecture), honeypot/ban heuristics, device-trust attestation details (official page exists: server-side-detection and device-trust under scripting/security).

## Sources
- Securing the client-server boundary (validation layers, NaN, rate limiting, token bucket, ProximityPrompt/ClickDetector/DragDetector, relay): https://create.roblox.com/docs/scripting/security/client-server-boundary
- Security tactics (never trust the client, server as source of truth, threat model): https://create.roblox.com/docs/scripting/security/security-tactics
- Defensive design: https://create.roblox.com/docs/scripting/security/defensive-design
- Network ownership and movement: https://create.roblox.com/docs/scripting/security/network-ownership
- Access control, replication, secure teleports: https://create.roblox.com/docs/scripting/security/access-control
- Server-side detection: https://create.roblox.com/docs/scripting/security/server-side-detection
- Remote events and callbacks (delivery, ordering, argument limits, InvokeClient risks): https://create.roblox.com/docs/scripting/events/remote
- RemoteEvent throttling (~500/s per client) and UnreliableRemoteEvent 1000-byte limit: https://create.roblox.com/docs/reference/engine/classes/RemoteEvent , https://create.roblox.com/docs/reference/engine/classes/UnreliableRemoteEvent
