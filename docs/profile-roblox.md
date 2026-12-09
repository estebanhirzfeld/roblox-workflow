# Gentle Shell "roblox" profile (paste-ready)

Mirror of the live roblox profile (2026-12-09, applied on the user's request). Policy: Claude only (Sonnet by default, Opus where a mistake is expensive: guardian, judge A, review-risk, and the fallbacks); Gemini only for the art director while its quota lasts; no nan models (not available this month).

- Profiles: `~/.gentle-shell/config/gentle-ai/profiles.json` -> `profiles.roblox`
- Fallbacks: `~/.gentle-shell/config/gentle-ai/profile-fallbacks.json` -> `profiles.roblox`

Since workflow v3 the `roblox-*` agent files no longer pin `model:` in their frontmatter. The profile is the single source of truth, so every `roblox-*` role must appear here.

## profiles.roblox

```json
{
  "orchestrator":         { "model": "claude-bridge/claude-sonnet-5-5", "thinking": "medium" },
  "roblox-art-director":  { "model": "antigravity/gemini-4-hydrogen", "thinking": "high" },
  "roblox-asset-artist":  { "model": "claude-bridge/claude-sonnet-5-5", "thinking": "medium" },
  "roblox-builder":       { "model": "claude-bridge/claude-sonnet-5-5", "thinking": "medium" },
  "roblox-critic":        { "model": "claude-bridge/claude-sonnet-5-5", "thinking": "medium" },
  "roblox-guardian":      { "model": "claude-bridge/claude-opus-5-5", "thinking": "medium" },
  "claude-sonnet-5-5":    { "model": "claude-bridge/claude-sonnet-5-5", "thinking": "medium" },
  "gentle-ai-explore":    { "model": "claude-bridge/claude-sonnet-5-5", "thinking": "medium" },
  "gentle-ai-worker":     { "model": "claude-bridge/claude-sonnet-5-5", "thinking": "medium" },
  "gentle-ai-verify":     { "model": "claude-bridge/claude-sonnet-5-5", "thinking": "medium" },
  "jd-judge-a":           { "model": "claude-bridge/claude-opus-5-5", "thinking": "medium" },
  "jd-judge-b":           { "model": "claude-bridge/claude-sonnet-5-5", "thinking": "high" },
  "jd-fix-agent":         { "model": "claude-bridge/claude-sonnet-5-5", "thinking": "high" },
  "review-risk":          { "model": "claude-bridge/claude-opus-5-5", "thinking": "medium" },
  "review-reliability":   { "model": "claude-bridge/claude-sonnet-5-5", "thinking": "medium" },
  "review-readability":   { "model": "claude-bridge/claude-sonnet-5-5", "thinking": "medium" },
  "review-resilience":    { "model": "claude-bridge/claude-sonnet-5-5", "thinking": "medium" },
  "review-refuter":       { "model": "claude-bridge/claude-sonnet-5-5", "thinking": "medium" },
  "review-validator":     { "model": "claude-bridge/claude-sonnet-5-5", "thinking": "medium" }
}
```

The `deepseek-v4-flash-medium` and `glm-5.3-flash-medium` named presets remain in the live file but no roblox role uses them.

The pinned writer for large or shared-file edits is the existing agent `claude-sonnet-5-5`. The skill routes those edits to it by name.

## profile-fallbacks.roblox

```json
{
  "*":                    [ { "model": "claude-bridge/claude-sonnet-5-5", "thinking": "medium" }, { "model": "claude-bridge/claude-opus-5-5", "thinking": "medium" } ],
  "orchestrator":         [ { "model": "claude-bridge/claude-opus-5-5", "thinking": "medium" } ],
  "roblox-art-director":  [ { "model": "antigravity/gemini-3.8-flash", "thinking": "high" }, { "model": "claude-bridge/claude-sonnet-5-5", "thinking": "medium" } ],
  "roblox-builder":       [ { "model": "claude-bridge/claude-opus-5-5", "thinking": "medium" } ],
  "roblox-critic":        [ { "model": "claude-bridge/claude-opus-5-5", "thinking": "medium" } ],
  "roblox-guardian":      [ { "model": "claude-bridge/claude-sonnet-5-5", "thinking": "medium" } ],
  "roblox-asset-artist":  [ { "model": "claude-bridge/claude-opus-5-5", "thinking": "medium" } ]
}
```

## Provider quotas (known limits)

- **Gemini (antigravity) quota is per account.** On 2026-11-28 it ran out with `RESOURCE_EXHAUSTED (code 429): Individual quota reached ... Resets in 162h`. Every `antigravity/*` model shares that quota, so `gemini-3.8-flash` is not a real fallback for `gemini-4-hydrogen`.
- **While Gemini is out, nothing in the profile can generate images.** Claude and nan models can read and judge images but not create them. The art director's `bible`, `assets` and `target` modes are blocked. Its `critique` mode can run on Claude.
- **Studio-side generation still works.** Roblox's own `generate_mesh`, `generate_material` and `generate_texture`, used by the asset artist, do not depend on the Gemini quota.
- **Spend Gemini only on image generation.** Do not use it for text writers or code; Claude and nan cover those. Keep the art-director budget for the target-look image and 2D assets.
- **Claude bridge quota** resets on its own window (about 5 hours). When it is out, the orchestrator falls back as listed above, and guarded work pauses.

## Why each change

- **Operator and asset artist fall back to Opus.** Both run Studio and judge captures, so they need vision and reliable tool use. In the test run a flash model returned "completed" with no edit.
- **The critic has no Gemini fallback.** The art director is Gemini, and a critic of the same family would judge its own art. If Claude is out, the skill pauses visual judging and uses owner captures instead.
- **The guardian never degrades to a flash model.** If both Claude models are out, the skill pauses guarded work (data, purchases, the validation layer) and the rest of the slice continues.
- **The `*` fallback is Sonnet then Opus.** With nan unavailable, a Claude-bridge outage pauses the line; the human decides whether to wait.
- **Judge B is Sonnet (high), judge A Opus:** same family this month, so Judgment Day loses family diversity; say so in the verdict.
- **If the art director falls back to Claude, the critic is the same family:** judge art from owner captures and say so in the report.
