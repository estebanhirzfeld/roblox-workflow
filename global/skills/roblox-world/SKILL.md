---
name: roblox-world
description: "Trigger: build a Roblox world or props: primitive-first building (Parts, WedgeParts, CSG unions, built-in Materials, MaterialVariants), level layout and landmarks, Lighting/Atmosphere/post effects, Terrain, and planned asset uploads (MeshParts, textures, assets/manifest.json, Blender/Studio import, moderation)."
---

# Roblox world building

Serves fastfood station 1 (blockout of the slice, builders on disjoint surfaces), station 2 (lighting/material batch with before/after captures) and the asset-artist hand-off (R2). Gate-adjacent advisory: visual bar (R4). Look is judged only from Play captures (R6).

## Building style (S9): primitive-first
1. **Default**: `Part` (Block, Sphere, Cylinder), `WedgePart`, `CornerWedgePart`, `TrussPart`, plus CSG unions/negations, with built-in `Enum.Material` and `MaterialVariant`s. No upload step, no moderation wait [1][2].
2. **Escalate to a MeshPart/upload only when** a shape cannot be built well from primitives: part count, silhouette, or performance. Write the reason in the contract and the manifest entry.
3. **Uploads are planned, never improvised**: imported meshes, images and audio enter the moderation queue; Asset Manager shows status (Draft/Published, Violation filter); rejected assets do not load in-experience [3][4].
4. Forma (headless mesh engine) is not a default source; evaluate only as an optional mesh source later (T8).

## Parts, models, CSG
- Set properties first, parent last; anchor static geometry; group in `Model`s; move with `PivotTo` [1].
- Decorative parts: `CanCollide/CanTouch/CanQuery = false` (`CanTouch=false` saves events) [5]. Reuse meshes/textures by resizing/rotating rather than importing duplicates [6].
- CSG: Studio tools or `GeometryService:UnionAsync/SubtractAsync/IntersectAsync` (async, so no big loops in one frame). A result over 20,000 triangles is simplified; if that fails the operation errors. Keep results simple; prefer `CollisionFidelity` Default for door-like unions [2].
- Units: 1 stud = 28 cm (imported models are not converted) [7].

## Materials
- `MaterialVariant` (in `MaterialService`) = custom PBR look for a base `Enum.Material`; set `part.MaterialVariant`, or use a **material override** to restyle every use of a base material (including terrain) in the place [8].
- `SurfaceAppearance` on a MeshPart takes precedence over its MaterialVariant's texture maps [9].
- Texture size: up to 4096 px; guideline 256 px per 2x2x2 studs, 512 for 10x10, 1024 for 20x20 [10].

## Lighting and effects (station 2, one batch at a time)
- Starting presets (uncalibrated, capture-verified before writing to `art/style.json`): `references/lighting-presets.md` (Cartoon pop for bright primitive-built maps).
- `Lighting.LightingStyle`: `Realistic` (advanced lighting) or `Soft` (flat, retro look); `ShadowSoftness` applies only to `Soft`. Judge in the style you ship [11].
- `Atmosphere` (Density/Offset/Haze/Glare), `Sky`, post effects (`BloomEffect`, `ColorCorrectionEffect`, ...) [11][12]. Capture before/after in Play; values stay "uncalibrated" until a capture verifies them. Edit-mode captures prove nothing about look.
- Local lights: few with `Shadows = true`.

## Terrain
- `workspace.Terrain:FillBlock/FillBall/FillCylinder`; `Clear`; bulk via voxel read/write [13].
- Custom terrain materials (up to 62) need **Expanded Terrain** enabled per place (place reopens) [14].
- `StreamingEnabled` is a place property, not settable by script; plan zones as Models for streaming [15].

## Layout (design pattern, no doc rule)
Spawn faces the first objective; first action reachable in 10-30 s; readable silhouette and colour per zone; tall landmark; interactables louder than decoration; safe space before challenge; no clutter on the onboarding path.

## Assets + manifest (asset-artist hand-off)
- `assets/manifest.json` is the persistence record (schema: [references/asset-manifest.md](references/asset-manifest.md)). Every accepted mesh/texture/audio gets an entry with `status` (draft | moderation | published | rejected).
- Runtime creation of an uploaded mesh: `InsertService:CreateMeshPartAsync(meshId, collisionFidelity, renderFidelity)` (or `AssetService:CreateMeshPartAsync`) once at server start into cached templates, then clone [16]. Exporting `.rbxm` is a backup only (observed to lose MeshId in the archived pipeline; unverified in docs).
- Mesh limit: <= 20,000 triangles per mesh [17]; CSG inputs must be closed (every edge shared by exactly two triangles) [2]. Import through the Studio Importer (.fbx/.gltf/.obj) [18].
- Controlled props (exact size, tri budget): the Blender prop template in `roblox-fastfood` (`make_prop.py`); import scale stays `assumed` until a calibration cube is measured in Studio (fastfood "Building style").
- Audio and store assets: prefer Roblox-owned/Creator Store free-to-use; record creator + id; guardian `policy` before use; human listens once. Audio import: single track mp3/ogg/wav/flac, < 20 MB, < 7 min, <= 48 kHz [19].
- Studio is single-driver (R2): the asset artist works in Studio only by explicit hand-off and returns `studio_state`.

## Sources
1. https://create.roblox.com/docs/parts , /parts/models
2. https://create.roblox.com/docs/parts/solid-modeling
3. https://create.roblox.com/docs/projects/assets/manager (asset import enters the moderation queue)
4. https://create.roblox.com/docs/projects/assets/draft-status
5. https://create.roblox.com/docs/workspace/collisions (CanTouch)
6. https://create.roblox.com/docs/performance-optimization/design
7. https://create.roblox.com/docs/physics/units
8. https://create.roblox.com/docs/parts/materials
9. https://create.roblox.com/docs/parts/meshes
10. https://create.roblox.com/docs/art/modeling/texture-specifications
11. https://create.roblox.com/docs/environment/lighting
12. https://create.roblox.com/docs/environment/atmosphere , /environment/post-processing-effects
13. https://create.roblox.com/docs/parts/terrain
14. https://create.roblox.com/docs/parts/custom-terrain-materials
15. https://create.roblox.com/docs/workspace/streaming
16. https://create.roblox.com/docs/reference/engine/classes/InsertService , /reference/engine/classes/AssetService
17. https://create.roblox.com/docs/art/modeling/specifications
18. https://create.roblox.com/docs/studio/importer
19. https://create.roblox.com/docs/audio/assets

## Unverified (from third-party pack)
Heuristics only: z-fighting fix "offset 0.1 stud" (manifesto), doorway/hall >= 10 studs, Atmosphere/Exposure/Bloom numeric presets, Light `Range` clamp 120, 500 draw calls / 500k triangles phone budget, `ProceduralModel`, Editable Mesh/Image APIs (gated, beta-like), asset `&version=N` pinning, Blender import yaw/scale fixes, `.rbxm` losing MeshId.
