# assets/manifest.json (persistence record)

Source: archived 15-stage pipeline (own convention, not a Roblox format). One entry per accepted uploaded asset; primitives and built-in Materials need no entry.

| Field | Meaning |
|---|---|
| `name` | asset name used in code |
| `kind` | mesh, texture, audio, animation |
| `meshId` / `textureId` / `assetId` | Roblox asset ids (as numbers in the manifest) |
| `size` | stud size in Roblox axes (`assumed` until measured in Studio) |
| `tris` | triangle count (limit 20,000 per mesh) |
| `source` | Blender script/report path, Creator Store link, or creator |
| `creator` | required for store/audio assets |
| `status` | draft, moderation, published, rejected (Asset Manager shows moderation status) |
| `reason` | why a primitive build was not enough (mesh) |

Rules: builders read the manifest, never write ids by hand; the asset artist/operator updates it after each import; a rejected or moderation-pending id must not be required for the slice to run.
