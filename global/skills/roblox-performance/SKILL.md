---
name: roblox-performance
description: "Trigger: lag, low FPS, stutter, memory growth/OOM crash, long join time, ping/replication cost, mobile or low-end device budgets, MicroProfiler/Script Profiler/Developer Console/Scene Analysis, streaming settings, Parallel Luau, or deciding whether to optimize. Measurement and budgets only; language idioms in roblox-luau."
---

# Roblox performance (profiling, budgets, mobile)

Serves the ADVISORY gate "performance" in fastfood R4 (station 2 polish and station 3 control) and the phone half of gate R5(c) (HUD in 2 aspect ratios). Never block the line on numbers from desktop Studio. Sourced in `## Sources`.

## Rule 1: measure, then fix one thing
Classify first: frame rate (client CPU/GPU, server heartbeat), memory (client OOM, server memory), join time, or ping. Then use the matching tool. Optimization without a measurement is a defect.

| Tool | How | Use |
|---|---|---|
| Developer Console | F9 (works in live servers) | errors, memory by category (`PlaceMemory`: `GraphicsMeshParts`, `GraphicsTexture`, `Sounds`), network, server stats, launch client/server MicroProfiler |
| MicroProfiler | Ctrl+Alt+F6 (Cmd+Opt+F6) | per-frame task timing, spikes, dump a frame; runs on device |
| Script Profiler | Studio / Dev Console | which Luau functions cost time (also compares native vs not) |
| Scene Analysis | Studio | script memory, unparented instances (leaks), instance composition, audio/animation memory, triangles |
| Performance Stats / Debug Stats | Ctrl+Alt+F7 / Shift+Ctrl+F1..F5 (client: Shift+F2 render, Shift+F5 summary) | live FPS, memory, draw calls |
| Network Simulator | Studio | latency, jitter, packet loss |
| Performance dashboard | Creator Hub | live FPS, server heartbeat, memory, crash rate by device |

Label your own code so it shows in the profilers:
```luau
debug.setmemorycategory("EnemyAI")   -- memory allocated by this thread is attributed here; debug.resetmemorycategory() to clear
debug.profilebegin("EnemyAI.think")  -- named bar in the MicroProfiler
-- work
debug.profileend()
```

## Budgets
- Official: client targets 60 FPS = 16.67 ms/frame with proper pacing; server heartbeat is the server's equivalent (a low heartbeat slows every client).
- Official: Studio stats are skewed by Studio (server + client on one machine), and the device emulator is not accurate for memory. Read frame rate and memory on the client / a real device.
- Official: pick at least one low-end baseline device and stay inside its limits; find them by testing (docs' example: < ~1,000 draw calls and < ~1,000,000 triangles on one baseline phone, derived from that device, not a universal limit). Crash rate above ~2-3% in the dashboard warrants investigation.
- Official: keep server memory below 50% of `6.25 GiB + 100 MiB x largest player count`; servers do not release memory when players leave.
- Workflow heuristic (NOT a Roblox number): fastfood R4 uses a desktop-Studio proxy of p95 <= 20 ms and worst <= 33.3 ms per frame. It is a regression alarm, never proof for phones. Report as advisory with the capture.

## Mobile
Most players are on lower-spec phones (docs: Android is ~65% of a typical player base; most Android players have 2-8 GB RAM). Test the baseline device, a 10-15 minute session (watch for thermal throttling), touch target size and readability on a real screen, cellular latency, speaker audio. Use Device Simulator/emulator only for aspect ratio and controls.

## Symptom to fix
| Symptom | Usual cause | Fix |
|---|---|---|
| memory grows | connections left connected, tables keyed by Player/Instance, Player/character not destroyed after leaving, unparented instances | disconnect/destroy; clear on `PlayerRemoving`; `Workspace.PlayerCharacterDestroyBehavior`; Scene Analysis "unparented instances" |
| server lag | per-frame handlers, heavy remote handlers, many simulated assemblies | event-driven code; throttle `RunService` work; spread work with `task.wait`; anchor static parts |
| client FPS | too many draw calls / dense objects, many shadow-casting lights, particles/decals/transparency overdraw, `RenderFidelity=Precise` everywhere | reuse identical meshes (same MeshId + texture/material instance in one draw call), fewer unique assets, `CastShadow=false` on small parts, `Light.Shadows` off where unseen, fewer lights, avoid partial Transparency, `RenderFidelity` Automatic/Performance |
| spikes | big `Clone`s, deep-copy/serialize of large tables, synchronized loops | stagger, spread across frames, pool |
| ping / rubber banding | remotes every frame, large payloads, sending whole inventory per change, creating huge instance trees at runtime, server-side TweenService | send changes only, throttle, chunk trees, tween and make VFX on the client |
| long join | no streaming, heavy `ReplicatedStorage`/`ReplicatedFirst`, `PreloadAsync` of everything, heavy startup scripts | enable streaming, move bulk to `ServerStorage`, preload only loading-screen/menu/spawn assets |
| high texture memory | memory = pixel count (1024x1024 = 4x 512x512); duplicate uploads get new IDs | upload once and reuse; typical images <= 512x512 (minor ones < 256); built-in Materials cost far less than custom textures |

## Physics
Anchor everything that does not need simulation. Default stepping is adaptive (60/120/240 Hz); a fixed mode forces 240 Hz and costs more. `MeshPart.CollisionFidelity`: Box/Hull for small or decorative, avoid Precise; custom invisible collision parts for large complex shapes; disable collision on pure decoration.

## Streaming
`Workspace.StreamingEnabled` (default for new places) is the highest-impact memory and join-time lever. Lower `StreamingMinRadius`/`StreamingTargetRadius`, reduce `ModelStreamingMode.Persistent`, `Model.LevelOfDetail = SLIM` for static world models. The lowest graphics level still draws at least 500 studs; do not design around exact draw distances. Do not branch visuals on `UserGameSettings.SavedQualityLevel`. Client code must tolerate streamed-out content (see `roblox-architecture`).

## Native and Parallel Luau (only after a profile)
- `--!native`/`@native`: see `roblox-luau` (server scripts and Android client only).
- Parallel Luau: scripts under different `Actor`s run in parallel only after `task.desynchronize()` or via `RBXScriptSignal:ConnectParallel`; scripts in the SAME actor run serially, so split work over many actors. No `require` and no instance writes in a parallel phase; each API member has a thread-safety level (unlisted = Unsafe). Cross-actor data: `Actor:SendMessage`/`BindToMessageParallel`, `SharedTable`. Bad fit: tiny tasks, instance-heavy work.
- `DataModel.ServerLowMemoryWarning` is best-effort: make the handler idempotent and cheap (free temporary effects, pause spawners); it can fire repeatedly and guarantees nothing.

## Unverified (from third-party pack)
Dropped: "client memory well under 1-1.5 GB on low-end", "1024x1024 max for most textures", "unions can be expensive", `BulkMoveTo` guidance, Studio-version-specific numbers, the `scenario-roblox-performance` audit scripts and "Studio memory is incorrect" quotes (the docs say only that Studio stats are skewed).

## Sources
- Overview, 60 FPS = 16.67 ms, heartbeat: https://create.roblox.com/docs/performance-optimization
- Design (baseline device, 500-stud draw distance, SavedQualityLevel, streaming, materials, transparency, event-driven code): https://create.roblox.com/docs/performance-optimization/design
- Tools table, Studio stats skewed, server memory formula, crash rate 2-3%, memory categories: https://create.roblox.com/docs/performance-optimization/identify
- Fixes (leaks, rendering/instancing/shadows, physics, networking/server tween, assets/textures, load times): https://create.roblox.com/docs/performance-optimization/improve
- On-device testing (Android share, thermal, touch): https://create.roblox.com/docs/performance-optimization/test-on-hardware
- MicroProfiler and custom labels: https://create.roblox.com/docs/performance-optimization/microprofiler ; `debug.profilebegin`/`setmemorycategory`: https://create.roblox.com/docs/reference/engine/libraries/debug
- Scene Analysis: https://create.roblox.com/docs/performance-optimization/scene-analysis
- Parallel Luau: https://create.roblox.com/docs/scripting/multithreading
- Native codegen: https://create.roblox.com/docs/luau/native-code-gen
- Streaming properties and SLIM: https://create.roblox.com/docs/workspace/streaming
- `ServerLowMemoryWarning`: https://create.roblox.com/docs/reference/engine/classes/DataModel#ServerLowMemoryWarning
