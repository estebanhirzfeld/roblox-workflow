---
name: roblox-manifesto
description: "Trigger: need the design criteria for a Roblox game (dopamine pillars, MVP/proven loop, metrics, polish fixes, juicy button, thumbnail/CTR checklist, human plugin kit). Loaded by fastfood stations 0/2/4 and the critic. Criteria only: no build or run trigger."
---

# Roblox manifesto (design criteria)

Condensed from four Spanish manifestos, respected as written (FOMO included; only Roblox platform policy limits it: guardian `policy`). Figures without a source are HEURISTICS, never gates. Studio plugins are a human kit; agents get code equivalents. Use at: station 0 (pillars, MVP, loop), 2 (polish, button), 4 (thumbnails), critic (lenses + pillars). Detail and the button script: `references/criteria.md`.

## Philosophy
- Roblox runs on dopamine: design inside-out from the player's desire, then build the infrastructure.
- MVP rule: build only the core loop, launch early, read real player response. Sunk cost is no reason to continue a concept.
- Shots on goal: simple, polished launches every few weeks beat one dream game. Not AI slop: put effort where it matters.
- Proven loops + a unique twist (theme or superior polish) beat false originality.

## Five dopamine pillars
1. Progression: after 10 minutes the game must not feel the same; every click shows forward motion (XP bars, multipliers, prestige/rebirth).
2. Status: rare skins, shiny pets, titles, visible leaderboards/kill counts.
3. FOMO: daily rewards, limited-time events, login streaks. Message as written: instead of "Here is your daily reward", say "You will lose this exclusive reward if you don't come back tomorrow."
4. Mastery: crafting, combo chains, hidden strategies; "I figured out how to master this."
5. Community: trading, raids on bosses, group quests, clans. Heuristic (unsourced): ~99% of single-player experiences fail.

## Research method
Lurk in hit games (where players walk, what they press/ignore); read community language (TikTok, YouTube, Discord); reverse-engineer the loop: Trigger -> Action -> Reward.

## Metrics
| Metric | Diagnoses |
|---|---|
| D1 retention | first impression and initial loop |
| D7 retention | depth of long-term systems (progress, status, community) |
| Play time | immersion; strength of the dopamine loop |
| Bounce rate | immediate failure: loading, UI, first tutorial instruction |
Traffic trackers (e.g. CCU Check) find emerging niches. No numeric thresholds in the source: declare them in the contract.

## 5 polish fixes
| Fix | Do |
|---|---|
| Z-fighting | offset one of the two coplanar parts by 0.1 studs |
| Fake UI / emojis | professional vector icons; no emoji text, no icons made of composed primitives (circles for money, triangle+squares for a house) |
| Real VFX | ParticleEmitters for sparkles, Beams for directed glow; no static translucent white rectangles |
| Tutorial | <= 4 words per prompt + chevrons from the character to the objective; no text slides |
| Action-reaction | every click: Sound + scale Pop + subtle Shake (UI or camera) |

## Juicy button (pattern)
Layers: `ImageButton` (transparent) > `UIAspectRatioConstraint` 1:1 > `CanvasGroup` 100% (color, `UICorner`, `UIStroke`) > lighter top `Frame` as highlight (same `UICorner`) > vector icon + `TextLabel` with its own `UIStroke`. Behaviour: `UIScale` tweened (0.15 s, Quad, Out): hover 1.1, press 0.95, release 1.1; `hover`/`click` Sounds. Slanted arcade buttons: designed in Figma (skewed square, gradient, halftone Soft Light, blurred Overlay stripe, Lean/Gleam on hover).

## Thumbnail / CTR checklist
- Readable in 0.5 s at feed size: 2-3 giant shapes, no fine detail.
- One giant central object; a readable face with a clear emotion; <= 3 giant words (Max, Run, Noob, Pro); thick black outline.
- Use real game assets and a detailed brief (position, light, scale, style); never lie about the content.
- Test 3 promises (e.g. heist, surprise, noob-to-pro). Heuristics (unsourced): 36 variations, ~$12/day per campaign, 2% -> 4.7% CTR case. Ignore early spikes; wait 2-3 days of data.
- Funnel rule: the thumbnail brings players to the door; retention keeps them.

## Human plugin kit -> agent code equivalents
| Human plugin | Agent equivalent |
|---|---|
| Archimedes (curves/circles) | CFrame math in a build script (`CFrame.Angles`, radius/arc loops) |
| Lighting presets plugin | `Lighting` + post effects from `art/style.json` values, verified by capture |
| CFS (catalog clothing for NPCs) | `HumanoidDescription` applied to NPC rigs |
| Moon Animator 2 | human only |
| Context Tools (properties at cursor) | n/a (workflow convenience) |

## Golden rule
Engineering, graphic precision and player psychology converge: create the desire to play, market it, decide with real metrics, polish every interaction.
