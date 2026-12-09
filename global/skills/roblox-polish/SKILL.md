---
name: roblox-polish
description: "Trigger: fastfood station 2 (Polish), polish pass, juicy button, tutorial prompt with chevrons, FOMO/streak reward copy, action-reaction feedback, z-fighting/fake-UI/VFX fixes. Executable checklist with operator capture checks. APIs live in roblox-feel and roblox-ui; criteria in roblox-manifesto."
---

# Roblox polish (station 2 checklist)

Box: 1 day (default, human may change). Criteria and the reasoning live in `roblox-manifesto` (link, do not copy); APIs live in `roblox-feel` (VFX, audio, tween feel) and `roblox-ui` (layout, input). This skill is the ordered checklist: what the builder does, how the operator proves it.

Roles: builders edit code/build scripts on their `## Allowed edit surfaces` (R7); the operator is the only Studio driver and writes the evidence (R2, R6); the art director critiques captures; the asset artist only by hand-off. Builders never see images: they get text fixes from the operator. Numbers a builder writes are `unverified until a capture`.

## Evidence rules (all items)
- Capture in **Play**, never Edit (Edit proves nothing about look). Place captures in `artifacts/<slice>/polish/`, named `<item>-before.png` / `<item>-after.png`.
- Space captures with `bash sleep` (codemode has no timers). Reject magenta/blank/partial frames and retry.
- Item = `pass | fail | unverified`; an unverified item is reported, never assumed. 2 fix passes max per station (R1), then ask the human: ship / continue / cut.
- One batch at a time for lighting/post (before/after timed captures); no effect stacking. Start from a preset in `roblox-world` `references/lighting-presets.md` (e.g. Cartoon pop).

## Checklist

| # | Item | Agent does | Operator verifies |
|---|---|---|---|
| 1 | Z-fighting | Find coplanar overlapping parts (build script query over Parts with equal face planes); offset one by 0.1 studs (manifesto value; a heuristic until a capture shows flicker gone) | Play capture at 2 distances + 1 moving-camera pair of frames on each fixed surface: no shimmering/striping |
| 2 | Fake UI / emojis | Replace emoji text and primitive-built icons with vector/image icons (`ImageLabel`); no emoji in any `Text` property (grep gate) | Grep finds no emoji codepoints in scripts/UI builders; phone captures (2 aspect ratios) show crisp icons, no tofu boxes |
| 3 | Real VFX | `ParticleEmitter` for sparkles/bursts, `Beam` for directed glow; no static translucent white rectangles (see `roblox-feel`) | Capture at t=2/10/30 s while the effect fires: motion visible across frames, nothing blown out, no stuck emitter after the trigger ends |
| 4 | Tutorial | Prompt <= 4 words per step; chevrons (guide arrows) from the character toward the objective; no text slides; disappears when the step is done | Operator plays as a fresh player: first prompt is readable in 10 s, chevrons point at the real objective, prompt count/length check (word count of each string <= 4); tutorial never re-shows after completion (rejoin) |
| 5 | Action-reaction | Every click/pickup/purchase: Sound + scale Pop + subtle Shake (UI or camera), keyed to the server-confirmed result, not the raw input | Frame pair (before/during) of the action: pop visible; audio line present in `console.txt` or the human confirms by ear once (the human listens to audio once); shake stops, camera/UI returns to rest |
| 6 | Juicy buttons | Layer stack and tween behaviour as in `roblox-manifesto` (`UIScale` tween 0.15 s Quad Out: hover 1.1, press 0.95, release by hover state; hover/click sounds). Button only requests; server validates | 2 phone captures: a tapped button never stays at 1.1 on touch (no hover on touch); pressed state captured; icon + label inside the rounded frame |
| 7 | FOMO / streak copy | Reward and streak UI copy as the manifesto states: "You will lose this exclusive reward if you don't come back tomorrow." instead of "Here is your daily reward". Timers/streak shown by server time. Guardian `policy` still clears timers/limited offers | Capture of the reward popup with the exact copy; rejoin check (R5 e) that the streak persists; copy and timers go to guardian `policy` at station 3 |

## How to run
1. Operator runs the sync probe, captures a `before` set per item.
2. Operator writes one text fix list (item, file hint, expected visible change). Builders apply items 1-2, 4-7 on their surfaces; asset artist hands off meshes/audio for 3/5 when needed.
3. Re-run captures; art director (`critique`) reads the contact sheet; operator marks each item pass/fail/unverified.
4. Hand to station 3 with the polish captures in the evidence folder.

## Sources
- Feedback after every action, onboarding hints/highlights: https://create.roblox.com/docs/production/game-design/onboarding-techniques
- UI classes used by the button stack: https://create.roblox.com/docs/reference/engine/classes/UIScale , .../UICorner , .../UIStroke , .../CanvasGroup , .../UIAspectRatioConstraint
- Effects: https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter , .../Beam ; tweening: .../TweenService
- Manifesto (user-owned, respected as written, FOMO included; values are heuristics): `roblox-manifesto`.

## Unverified (from third-party pack)
Dropped from roblox-animation-audio-feedback: generic "anticipation/impact/recovery" stack, mobile particle/light budgets and audio "language" rules (no official numbers; budgets belong to `roblox-performance`). The 0.1 stud z-fighting offset and the exact 0.15 s / 1.1 / 0.95 tween numbers come only from the manifesto: heuristics.
