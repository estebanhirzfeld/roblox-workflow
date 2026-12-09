---
name: roblox-feel
description: "Trigger: add game feel to Roblox: animation (Animator, AnimationTrack, priorities, markers, tweens), audio (Audio API AudioPlayer/Wire/AudioEmitter, classic Sound/SoundGroup), VFX (ParticleEmitter, Beam, Trail, Highlight), and juice (sound + pop + shake on every action, rewards, hits). Polish station 2 and the R4 feel check."
---

# Roblox feel (animation, audio, VFX, juice)

Serves fastfood station 2 (Polish: manifesto "action-reaction" fix: every click = Sound + scale Pop + subtle Shake) and the advisory **feel** row of R4 (motion, FX, audio read as alive). Button layering/hover scales: `roblox-manifesto` + `roblox-ui` (structure). Station 1 only wires the trigger points; the polish pass adds the layers.

## Juice recipe (one action, all layers)
Anticipation/pop + sound + particles + UI delta, each short:
1. **Pop**: tween `UIScale.Scale` (UI) or part Size/CFrame (anchored world objects) [1][2].
2. **Sound**: one-shot on the client that earned it [3][4].
3. **Burst**: `ParticleEmitter:Emit(n)` for one-shot bursts, not a high Rate [5].
4. **Shake**: offset the camera CFrame for a few frames (heuristic, see Unverified); never shake on every tiny action; honor reduced motion if the game offers it.
5. **Counter tick/bar fill** for rewards. Feedback must clarify state, not hide it; keep rare rewards distinct without long animations.
Trigger on the client from server-confirmed state (attribute/remote). Cosmetics never decide rewards (guardian-owned).

## Animation
- Load on the character's `Animator` (`animator:LoadAnimation(animation)` -> `AnimationTrack`); `Humanoid:LoadAnimation` also exists but use the Animator [6].
- Priority order (low to high): `Core < Idle < Movement < Action < Action2 < Action3 < Action4`; a higher priority overrides lower on the same joints; default Animate scripts use Core/Idle/Movement, so gameplay clips use `Action` [7].
- Markers: define in the Animation Editor, react with `track:GetMarkerReachedSignal("Name")` (hit frame, footstep, sound cue) [8].
- Replace default animations by editing the `Animate` script's animation ids on spawn [6].
- Procedural: `IKControl` / procedural animation docs before hand-written joint math [9].
- Tween only anchored parts or UI with `TweenService`; physics objects use constraints [10]. Visual-only tweens run per client (server tweening replicates every frame) (heuristic).
- Animation assets must be accessible to the place owner; verify in a live server, not just Studio (see Unverified).
- Moon Animator and similar plugins are human-only (manifesto kit).

## Audio
- **Audio API** (new work): `AudioPlayer` (set `Asset`; `AssetId` is deprecated) -> `Wire` (`SourceInstance`/`TargetInstance`) -> `AudioDeviceOutput` for 2D; for 3D wire to an `AudioEmitter` on a part/attachment and a listener to the output [11].
- **Classic `Sound`** is still supported (parent to a part for 3D, `SoundService`/UI for 2D); route volume by setting `Sound.SoundGroup` and give players separate music/SFX volume [12].
- Pick one system per feature; follow what the project uses.
- Where to play: a client-started `Sound` is heard only by that client while `SoundService.RespectFilteringEnabled` is true (default); use that for UI/local feedback, and have the server tell clients to play shared sounds [13].
- Preload only critical sounds with `ContentProvider:PreloadAsync`; do not preload everything [14].
- Import limits: single track mp3/ogg/wav/flac, < 20 MB, < 7 min, <= 48 kHz; uploads enter moderation; Creator Store free-to-use audio is the licensed default [15]. Record creator + id in `assets/manifest.json`; guardian `policy` before use; the human listens once (station 2).
- Audio cue language: consistent sounds for success, danger, rarity, purchase, unlock. Do not stack loops.

## VFX
- `ParticleEmitter`: max 400 particles/s per emitter, 100/s on mobile; lifetime capped at 20 s; keep Rate low; large or overlapping transparent particles cost fill-rate/overdraw; fade Transparency at start/end to avoid popping [5].
- Flipbook textures cost memory; clients may disable them on low-memory devices (older phones): the effect must read without them [5].
- `Beam` and `Trail` need `Attachment0` AND `Attachment1` to draw [16][17].
- `Highlight`: Studio shows at most 255 at once on a client [18].
- Spawn cosmetic effects on clients; destroy or reuse them (`Debris:AddItem` is fine).
- No static translucent white rectangles as glow; use real emitters/beams (manifesto).

## Checks
Operator captures at t=2/10/30 s in Play (R6); FX read at phone size; no effect stacking that hides the objective; audio loudness balance is a human listen. Frame cost goes to `roblox-performance`.

## Sources
1. https://create.roblox.com/docs/reference/engine/classes/UIScale
2. https://create.roblox.com/docs/reference/engine/classes/TweenService
3. https://create.roblox.com/docs/audio
4. https://create.roblox.com/docs/reference/engine/classes/Sound
5. https://create.roblox.com/docs/effects/particle-emitters
6. https://create.roblox.com/docs/animation/using
7. https://create.roblox.com/docs/reference/engine/enums/AnimationPriority
8. https://create.roblox.com/docs/animation/events
9. https://create.roblox.com/docs/animation/inverse-kinematics , /animation/procedural-animation
10. https://create.roblox.com/docs/reference/engine/classes/TweenService
11. https://create.roblox.com/docs/audio/objects , https://create.roblox.com/docs/reference/engine/classes/AudioPlayer
12. https://create.roblox.com/docs/reference/engine/classes/SoundGroup
13. https://create.roblox.com/docs/reference/engine/classes/SoundService (RespectFilteringEnabled)
14. https://create.roblox.com/docs/reference/engine/classes/ContentProvider
15. https://create.roblox.com/docs/audio/assets
16. https://create.roblox.com/docs/effects/beams
17. https://create.roblox.com/docs/effects/trails
18. https://create.roblox.com/docs/effects/highlighting

## Unverified (from third-party pack)
Not in official docs, heuristics only: camera-shake recipe (offset camera CFrame in `BindToRenderStep`), pop timings/easing (0.15 s Quad), loudness targets (-16 LUFS), ducking compressor values, ZOffset 0.001, beam CurveSize maths, footstep stride/volumes, "animations must be owned by the experience owner or silently fail" (widely reported; confirm in a live server), acoustic simulation and `Sound` beta wiring, `ParticleEmitter2D` UI particles, Animation Graph state machines, haptics-like feedback beyond `HapticEffect` on gamepads (docs: /input/gamepad).
