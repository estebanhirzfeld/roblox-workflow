---
name: roblox-architecture
description: "Trigger: deciding project layout or where code/assets go (client/server split, containers, RunContext, modules, tags/attributes, streaming-safe client code), setting up the sync/build/check toolchain, writing or running tests (Lune, Jest Lua, Studio playtest/scenario tests), or reviewing Roblox code with the checklist."
---

# Roblox architecture, tooling, testing, review

Serves: station 0 (contract: module APIs, `## Allowed edit surfaces`), station 1 (layout, disjoint builder surfaces R7, project check), station 3 (review checklist feeding gates R5 a/e/f/g with the guardian). Language idioms: `roblox-luau`. Profiling: `roblox-performance`. Driving Studio: `roblox-studio-mcp`. Sourced in `## Sources`.

## Model
Server = authority (runs Scripts, owns DataStores). Each client renders and reads input. Client requests, server validates and decides, state replicates, clients render. Client changes to `ReplicatedStorage` persist locally but do not replicate to the server (the server can overwrite them). Treat every client as hostile.

## Where things go
| Container | Put here |
|---|---|
| `ServerScriptService` | server Scripts and server-only ModuleScripts (never replicated) |
| `ServerStorage` | server-only assets/templates (maps, big models: keeps join traffic low). Scripts there do not run but SSS scripts can require modules in it |
| `ReplicatedStorage` | shared modules, remotes, assets clients clone. Everything here downloads to every client (join time, visible to exploiters): no secrets, admin lists, thresholds |
| `ReplicatedFirst` | loading screen only |
| `StarterPlayer.StarterPlayerScripts` / `StarterCharacterScripts` / `StarterGui` | copied per player (LocalScripts, or client-RunContext Scripts); `StarterGui` ScreenGuis honor `ResetOnSpawn` |
| `Workspace` | the 3D world; do not attach scripts to world parts |

`Script.RunContext`: `Legacy` (default: server Script, runs only in server containers), `Server`, `Client`. Docs recommend: one `Script` RunContext=Client in `ReplicatedStorage`, one RunContext=Server in `ServerScriptService`, everything else ModuleScripts each exposing `start()`; shared code in `ReplicatedStorage` modules. A `Script` with RunContext=Client placed in a Starter container runs twice, from the original location and from the per-player cloned copy, so keep RunContext scripts outside Starter containers (e.g. `ReplicatedStorage`).

## Layout (do not assume Rojo)
Logical layout is the same whatever builds the place:
```text
server/   -> ServerScriptService.Server   (entry Script + Services/<System>.luau)
client/   -> client entry + Controllers/<System>.luau
shared/   -> ReplicatedStorage.Shared      (types, config, pure logic, remote definitions)
```
Symmetric names (`ShopService`/`ShopController`). One entry per side; the entry requires modules, then calls each `start()` after all are loaded (no framework needed). Where each module lives, which builder owns which path, and the remote registry go in the contract (`## Allowed edit surfaces`, one writer per path).

Build/sync options (S7: pick what the game already uses; compare later in T6):
- Rojo project (`default.project.json`, `rojo serve`/`rojo build`): file system is source of truth. Pin versions with Rokit (`rokit.toml`). `$ignoreUnknownInstances = true` on services also edited in Studio, else Rojo deletes Studio-only content; `servePlaceIds` blocks syncing into the wrong place.
- Studio Script Sync: Studio stays source of truth, scripts mirror to disk (<= 10,000 scripts per synced root, <= 128 roots). Only scripts/folders sync; do not sync scripts that carry attributes/tags.
- Project build script (e.g. Python or Lune emitting `.rbxlx`): re-run the build and reopen the place. Same layout rules apply; the build is the sync.
Never assume which one: read the repo (`default.project.json`, build script, `tools/check.sh`).

## Components, attributes, state
- Tag instances (`CollectionService`) and attach behavior in one module: `GetTagged` once + `GetInstanceAddedSignal`/`RemovedSignal`; clean up per instance on removal.
- Configure instances with attributes (`GetAttribute`, `GetAttributeChangedSignal`) rather than Value children.
- Same-side communication: module calls or a Signal module (not `_G`/`shared`). Client-to-server only through validated remotes (see `roblox-networking`).

## Player lifecycle
Handle players already in game (`Players:GetPlayers()` loop) plus `PlayerAdded`; rebuild per-character state on `CharacterAdded`; clear player-keyed tables on `PlayerRemoving`; `game:BindToClose` gets 30 s before shutdown. Do not store per-player data in the character.

## Streaming-safe client code
`StreamingEnabled` is on by default in new places. Client code `WaitForChild`s (with timeout if optional) or nil-checks Workspace content; `Model.ModelStreamingMode` Atomic/Persistent for models scripts need whole; full-world queries on the server; `Player:RequestStreamAroundAsync(pos)` before teleporting a character.

## Toolchain (starter reference: `tools/check.sh`, `tools/test-all.sh`)
- Check = type check + lint + format check, one command printing a final marker. Starter: `rojo sourcemap default.project.json -o sourcemap.json`, then `luau-lsp analyze --definitions=globalTypes.d.luau --sourcemap=sourcemap.json src`, `selene src` (`std = "roblox"`), `stylua --check src tests`. Non-Rojo games: generate `sourcemap.json` yourself or skip sourcemap-resolved requires; run `luau-lsp analyze --help` for flags.
- Lune runs pure Luau outside Roblox (`lune run <script>`; `@lune/roblox` reads/writes place and model files). It has no engine services, physics or networking.
- Packages (Wally/pesde) are community tools: follow the repo's lockfile; do not add dependencies unprompted.

## Testing
1. Rules in pure ModuleScripts (inputs to outputs, no services), dependencies injected so tests pass fakes (DataStore, remotes, `Players`).
2. Lune specs for pure logic. Jest Lua (`jsdotlua/jest-lua`) runs only inside Roblox (Studio/test place), not under Lune.
3. Studio playtest: Test/Run, **Server & Clients** (up to 8 clients; any rule with >1 player per server needs >= 2). Scripted: `StudioTestService` (multi-client), `StudioDeviceSimulatorService`, `VirtualInput`. Device Simulator (beta) and Network Simulator for phone/latency checks. Studio stop resets all instances to pre-test state.
4. Headless: Open Cloud Luau Execution (`POST .../places/{place}/versions/{version}/luau-execution-session-tasks`, key scope `universe.place.luau-execution-session:write`, subject to rate limits); needs the user's go and a saved place version. Use Studio MCP for agent-driven runs (`roblox-studio-mcp`).
5. Fastfood scenario test = contract `## Session Scenario`: real-input steps plus hostile cases (spam, wrong state, malformed args), evidence under `artifacts/<slice>/`.
Hostile case list per remote: wrong type, NaN/inf, huge string, table where an Instance is expected, out-of-range, spam, wrong player state.

## Review checklist (workflow severity; report `file:line, severity, what breaks, fix`)
- **Critical**: client-authoritative rewards/currency/damage; remote args not validated (type, structure/size, `math.isfinite`, Instance via `IsA` and expected ancestry, permission/context); handlers for `Touched`/ProximityPrompt/ClickDetector that do not re-check distance, enabled state, player state and rate on the server; server logic or secrets in `ReplicatedStorage`; unanchored critical parts left client-ownable (network ownership).
- **High**: leaks (connections, player-keyed tables, Player objects not cleaned); data loss paths (see `roblox-data`); infinite yields (`WaitForChild` on optional instances without timeout); per-frame remotes; streaming-unsafe indexing.
- **Medium**: deprecated APIs (list in `roblox-luau`); `wait/spawn/delay`; polling loops; server-side TweenService (replicates every frame: tween on the client); missing `pcall`; late-joiner and respawn handling.
- **Low**: types, naming, dead code.
Fix without changing behavior beyond the bug; re-run the project check and tests.

## Unverified (from third-party pack)
Dropped (no official source found): version pins in the `rokit.toml` examples, `selene generate-roblox-std`, the Jest Lua `FFlagEnableLoadModule` flag, Open Cloud rate "5 tasks/min", `run-in-roblox` CLI, darklua/roblox-ts recipes (roblox-ts is evaluated in T6), `scenario-roblox-tooling` Open Cloud publish/CI templates.

## Sources
- Client-server runtime: https://create.roblox.com/docs/projects/client-server ; containers: https://create.roblox.com/docs/projects/data-model
- Script types, RunContext, single-entry `start()` recommendation: https://create.roblox.com/docs/scripting/locations
- Replication order (`ReplicatedFirst`): https://create.roblox.com/docs/scripting/attributes
- Streaming (default on, Atomic/Persistent, RequestStreamAroundAsync): https://create.roblox.com/docs/workspace/streaming
- `BindToClose` 30 s: https://create.roblox.com/docs/reference/engine/classes/DataModel#BindToClose
- Security (validation, NaN, rate limit, prompts/ClickDetector, network ownership, visibility): https://create.roblox.com/docs/scripting/security/client-server-boundary and .../access-control
- Server-side tween cost: https://create.roblox.com/docs/performance-optimization/improve#networking-and-replication
- Script Sync limits/caveats: https://create.roblox.com/docs/scripting/sync ; Rojo in Roblox docs: https://create.roblox.com/docs/projects/rojo ; file-based workflows: https://create.roblox.com/docs/projects/file-based-workflows
- Rojo project format (`$path`, `$ignoreUnknownInstances`, `servePlaceIds`) and file mapping: https://rojo.space/docs/v7/project-format/ , https://rojo.space/docs/v7/sync-details/ ; `rojo sourcemap`: https://github.com/rojo-rbx/rojo/blob/master/CHANGELOG.md
- luau-lsp (`analyze`, sourcemaps): https://github.com/JohnnyMorganz/luau-lsp ; StyLua `--check`: https://github.com/JohnnyMorganz/StyLua ; selene std: https://kampfkarren.github.io/selene/usage/std.html
- Lune CLI and Roblox library: https://lune-org.github.io/docs
- Jest Lua (runs inside Roblox): https://github.com/jsdotlua/jest-lua
- Playtesting, Server & Clients, `StudioTestService`: https://create.roblox.com/docs/studio/testing-modes ; Device Simulator (beta): https://create.roblox.com/docs/studio/device-simulator
- Luau Execution API: https://create.roblox.com/docs/cloud/reference (endpoints `luau-execution-session-tasks`)
