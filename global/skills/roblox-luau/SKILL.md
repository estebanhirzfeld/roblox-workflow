---
name: roblox-luau
description: "Trigger: writing, fixing or reviewing Luau code (syntax, types, --!strict, task library, require, pcall, events, cleanup/leaks, deprecated APIs, --!native). Language and idioms only; project layout, tests and review checklist live in roblox-architecture, profiling in roblox-performance."
---

# Roblox Luau (language and idioms)

Serves fastfood station 1 and 2 (every builder and guardian writing code) and gate R5(a) "console clean". Builders on flash models: apply these defaults to every file. Every non-obvious rule is sourced in `## Sources`.

## Defaults for every script
1. First line `--!strict` on new ModuleScripts (modes: `--!nocheck`, `--!nonstrict` = Luau default, `--!strict`; `Workspace.LuauTypeCheckMode` sets the Studio default). Type public function signatures.
2. Services via `game:GetService("Name")` at the top of the file.
3. `task.wait/spawn/defer/delay/cancel`. `wait`, `spawn`, `delay` are deprecated (superseded by `task.*`).
4. Create an Instance, set its properties, set `.Parent` LAST. Do not use `Instance.new(class, parent)`.
5. Yielding or fallible engine calls (DataStore, Marketplace, HTTP, Teleport, `*Async`) inside `pcall`; check the first return.
6. Disconnect or destroy what you create (see Cleanup).
7. Style used by the starter repo (StyLua): tabs, double quotes; `PascalCase` modules/types, `camelCase` locals/functions, `SCREAMING_SNAKE_CASE` constants.

## Syntax available (Luau, verified)
```luau
local n = 0
n += 1                                   -- += -= *= /= //= %= ^= ..=
local label = if n > 1 then "many" else "one"  -- if-expression; else is mandatory
print(`n={n} {label}`)                   -- string interpolation (backticks)
for i, v in {10, 20} do                  -- generalized iteration; no pairs/ipairs needed
	if v == 10 then continue end         -- continue statement
end
local half = 7 // 2                      -- floor division
local frozen = table.freeze({ Speed = 16 })  -- also: table.clone, table.create, table.clear, math.lerp
```
- `continue` is a statement, not a keyword (`continue` is still a valid identifier).
- Prefer `if a then b else c` over `a and b or c` (the idiom misfires when `b` is false/nil).
- `os.clock()` for benchmarks (sub-microsecond, unaffected by clock changes); `workspace:GetServerTimeNow()` for server-synced time; `os.time()` / `DateTime.now()` for wall clock.

## Types
```luau
--!strict
export type Item = { id: string, stack: number, tags: { string }? }  -- ? = optional
type Rarity = "Common" | "Rare"                                     -- literal union
local function first<T>(list: { T }): T? return list[1] end           -- generics
local part = workspace:FindFirstChild("Door") :: BasePart?            -- cast with ::
if part then print(part.Name) end                                    -- refine before use
```
- `typeof(v)` knows Roblox types (`"Vector3"`); plain `type(v)` reports them as `userdata`. Refine Instances with `IsA`.
- Class pattern: `export type Account = typeof(setmetatable({} :: AccountData, Account))`. Prefer plain modules of functions + data over inheritance.
- Avoid `any` except at trust boundaries (remote payloads, decoded JSON): validate, then narrow.
- `Workspace.UseNewLuauTypeSolver` selects the solver; write code that checks cleanly under it and fix reported errors, do not silence them with `any`.

## Modules and require
- A ModuleScript runs once per environment and returns one cached value. A module in `ReplicatedStorage` required by both sides runs separately on server and each client.
- Circular requires fail with `Requested module was required recursively`: break cycles with injection or events.
- Instance path: `require(ReplicatedStorage:WaitForChild("Mod"))`. String paths: `./` = `script.Parent`, `../` = `script.Parent.Parent`, `@self/` = `script`, `@game/` = `game`. String require does NOT wait: if the module is absent it errors.
- Do not yield at module top level: every requirer blocks until the module returns.

## Errors
- `pcall(fn, ...)` returns `ok, result|err`; errors inside are not propagated. Wrap only calls that fail for reasons outside your code (network/services), not everything.
- Retry with backoff around DataStore/HTTP/Marketplace calls (the guardian owns data code; see the project's data skill).
- `xpcall(fn, debug.traceback)` keeps the stack.

## Events and scheduling
- `RunService.Heartbeat/PreSimulation/PostSimulation` (per frame, receive `deltaTime`), `PreRender` / `BindToRenderStep` (client). Do not run `while true do task.wait() end` for per-frame logic and do not run expensive work every frame; throttle or use events.
- `Workspace.SignalBehavior`: `Deferred` is recommended and set in template places; `Default` currently behaves as `Immediate` but will switch. Handlers then run at the next resumption point, not inside `:Fire()`: never rely on a handler's side effect being visible right after firing (yield first). Re-entrancy limit is 10.
- `task.wait()` resumes on the next Heartbeat without throttling; `task.defer` runs at the end of the current resumption cycle.

## Cleanup (leaks)
- Connections are not garbage collected while their instance lives: `:Disconnect()`, `:Once()` for one-shot, or `:Destroy()` the instance (Destroy disconnects its connections, locks Parent).
- A leaving `Player` and its character are NOT auto-destroyed: disconnect `CharacterAdded`-style connections, clear tables keyed by Player/Instance on `PlayerRemoving`; optionally enable `Workspace.PlayerCharacterDestroyBehavior`.

## Legacy to current
| Avoid | Use |
|---|---|
| `wait/spawn/delay` | `task.wait/spawn/delay` |
| `Humanoid:LoadAnimation` | `Animator:LoadAnimation` |
| `Model:SetPrimaryPartCFrame` | `Model:PivotTo` / `GetPivot` |
| `workspace:FindPartOnRay` | `workspace:Raycast(origin, dir, RaycastParams)` |
| `BodyVelocity` / `BodyPosition` / `BodyGyro` | `LinearVelocity` / `AlignPosition` / `AlignOrientation` |
| `BasePart.Velocity` | `AssemblyLinearVelocity` |
| `Player:LoadCharacter`, `MarketplaceService:GetProductInfo`, `BadgeService:AwardBadge`, `Player:GetRankInGroup`, `Player:IsInGroup` | the `...Async` variants |
| `GuiObject.Draggable` | `UIDragDetector` |
| `Chat` service | `TextChatService` |
| `PathfindingService:FindPathAsync` | `CreatePath()` + `Path:ComputeAsync()` |
| client `TeleportService:Teleport` | server `TeleportAsync` (engine docs) |
| `getfenv` / `setfenv` | nothing (deprecated, also blocks native codegen) |

Full deprecation list: the `Deprecated` tag on each member in the Engine API reference (grep the member name there); do not memorize it.

## Native codegen (only after measuring)
`--!native` (whole script) or `@native` (one function; not recursive to inner functions). Supported for server scripts and client scripts on Android only. Costs compile time, memory and a global native-code limit: use on hot numeric/`buffer` code, measure with the Script Profiler. Wrongly typed arguments to typed functions de-optimize it.

## Unverified (from third-party pack)
Dropped from the install, not confirmed in official docs; do not use unless re-verified: Studio-beta syntax (`if local`, `export` modularity, cyclic requires), `buffer.readvectorf32x3` speed ratios, `SerializationService:SerializeValue`, "tick() is discouraged", "since Studio 747 native re-specializes", the `GroupService:GetRolesInGroupAsync` replacement for `GetRankInGroup` (docs say `Player:GetRankInGroupAsync`).

## Sources
- Syntax (continue, compound assignment, if-expression, generalized iteration, interpolation, `//`): https://luau.org/syntax
- Type modes, `::`, optional, literal types, generics, OOP typing: https://luau.org/types and https://create.roblox.com/docs/luau/type-checking
- `@native` / `--!native` limits (server + Android client): https://create.roblox.com/docs/luau/native-code-gen and https://luau.org/performance
- table/math/os/buffer/vector libraries: https://luau.org/library and https://create.roblox.com/docs/reference/engine/libraries/os
- `require`, ModuleScript caching, circular error: https://create.roblox.com/docs/scripting/module ; string paths (`./`, `@self/`, `@game/`, non-blocking): https://create.roblox.com/docs/reference/engine/globals/LuaGlobals#require
- `typeof` vs `type`: https://create.roblox.com/docs/reference/engine/globals/RobloxGlobals#typeof ; `Instance.new` parent last: https://create.roblox.com/docs/reference/engine/datatypes/Instance#new
- task library and deprecated `wait/spawn/delay`: https://create.roblox.com/docs/reference/engine/libraries/task and https://create.roblox.com/docs/reference/engine/globals/RobloxGlobals
- Deferred events, resumption points, re-entrancy 10: https://create.roblox.com/docs/scripting/events/deferred
- Connection/Player leaks, `PlayerCharacterDestroyBehavior`, `Destroy` semantics: https://create.roblox.com/docs/performance-optimization/improve#script-memory-usage and https://create.roblox.com/docs/reference/engine/classes/Instance#Destroy
- Deprecations (each member's deprecation_message): https://create.roblox.com/docs/reference/engine/classes/Humanoid#LoadAnimation , .../Model#SetPrimaryPartCFrame , .../WorldRoot#FindPartOnRay , .../BodyVelocity , .../GuiObject#Draggable , .../BasePart#Velocity , .../Player#GetRankInGroup , .../Chat , .../PathfindingService#FindPathAsync , .../TeleportService#Teleport
- `Workspace.LuauTypeCheckMode`, `UseNewLuauTypeSolver`, `SignalBehavior`: https://create.roblox.com/docs/reference/engine/classes/Workspace
