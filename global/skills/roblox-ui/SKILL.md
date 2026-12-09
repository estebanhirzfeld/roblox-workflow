---
name: roblox-ui
description: "Trigger: build or fix Roblox HUD, menus, shops, inventories, tutorial prompts, responsive layout (Scale vs Offset, safe areas, UIListLayout/flex, StyleSheet), or touch/gamepad/keyboard input and on-screen buttons; phone HUD gate c. Not animation/sound juice (roblox-feel)."
---

# Roblox UI and input

Serves fastfood station 1 (HUD of the slice), station 2 (tutorial prompt, button structure) and blocking gates **c** (phone HUD readable in 2 aspect ratios) and **d** (first minute clear). Juice (pop, shake, sound, VFX) lives in `roblox-feel`; button layering pattern in `roblox-manifesto`.

## Rules (each verified, see Sources)
- UI is client-only. Put `ScreenGui`s in `StarterGui`; set `ResetOnSpawn = false` AND parent the ScreenGui directly under `StarterGui` (inside a Folder it still resets) [1].
- Size/position with **Scale** (`UDim2.fromScale`) plus constraints; Offset only for fixed details (padding, strokes). Scale = fraction of the parent, Offset = pixels [2].
- Keep shapes with `UIAspectRatioConstraint` (it overrides a layout's size on that object); bound text with `UITextSizeConstraint` (+ `TextScaled`) [3].
- Safe areas: `ScreenGui.ScreenInsets` defaults to `CoreUISafeInsets` (clears the Roblox top bar/notch); use `DeviceSafeInsets`/`None` only for full-bleed backgrounds [4].
- Layout, not hand-placed pixels: `UIListLayout` (+ `UIFlexItem` child with `FlexMode` Fill/Grow/Shrink), `UIGridLayout`, `UIPageLayout`, `UIPadding`, `UICorner`, `UIStroke`, `UIGradient` [5].
- Handle buttons with `GuiButton.Activated` (mouse, touch, gamepad), not `MouseButton1Click` [6].
- Decide prompts/layout from `UserInputService.PreferredInput` (Touch / KeyboardAndMouse / Gamepad) and its changed signal, not `TouchEnabled` alone [7].
- Phone orientation: default is landscape; `StarterGui.ScreenOrientation` sets the default, `PlayerGui.ScreenOrientation` changes it at runtime (`Sensor` allows portrait) [8].
- Any player-authored text shown to others: server `TextService:FilterStringAsync(text, fromUserId)` first [9]. Guardian `policy` owns the stance; this skill only places the call.
- Pop/scale feedback: tween `UIScale.Scale`, not `Size` (layout stays stable) [10]. `TweenService` runs on the client.
- Repeated styling: `StyleSheet` + `StyleLink` (rules, tokens, themes, `@` queries by screen size/input). Do not set in code a property a StyleRule owns [11].
- `ProximityPrompt` gives cross-platform interaction UI; its server handler still validates (gameplay gate g) [12].
- Hide closed menus with `Visible=false`/`Enabled=false`; do not rebuild every open. Do not update text/properties per frame when unchanged. (Heuristic, no doc: check MicroProfiler if a HUD costs frame time.)

## Input
- New controls use the **Input Action System**: `InputContext` > `InputAction` > `InputBinding` (`KeyCode`, `UIButton` links an on-screen `GuiButton`). A higher `Priority` context with `Sink` consumes inputs from lower ones (docs example: Priority 2000 + Sink for a menu) [13].
- Every action needs a keyboard, gamepad AND touch binding; no hover-only interaction (touch has none).
- Raw `UserInputService` handlers: honor `gameProcessedEvent` (typing in chat/UI) [14].
- Gamepad: `ButtonA` accepts, `ButtonB` cancels/closes, `Thumbstick1` moves, `Thumbstick2` camera by convention [15]. Menus need `Selectable` elements, `GuiService.SelectedObject` set on open, and `NextSelection*` where D-pad order matters [16].
- Input is client-side; send intent through a validated remote (`roblox-networking`).

## Gate c: phone HUD check
1. Operator opens the Device Emulator / Device Simulator (Studio) once tall (portrait, `Sensor` orientation) and once wide; captures both in Play [17].
2. Pass only if HUD does not overlap the top bar, jump/thumbstick zones or each other, and is readable at phone size. Verdict from the captures, never from worker prose.
3. Builders write UI as `unverified until a capture`.

## Gate d: first minute
Goal visible in 10 s, one prompt (<= 4 words, manifesto), first feedback fast. Deep menus optional in session 1; no popups over the core action.

## Mock-first (optional, T9 spike)
HTML/CSS mock to Roblox UI mapping: flex -> `UIListLayout`/`UIFlexItem`, border-radius -> `UICorner`, border -> `UIStroke`, gradient -> `UIGradient`, padding -> `UIPadding`. No box-shadow/grid in Roblox: use 9-slice images [18] / `UIGridLayout`. Compare CSS vs StyleSheet in [19].

## Sources
1. https://create.roblox.com/docs/ui/on-screen-containers (ResetOnSpawn: direct child of StarterGui)
2. https://create.roblox.com/docs/ui/position-and-size
3. https://create.roblox.com/docs/ui/size-modifiers
4. https://create.roblox.com/docs/reference/engine/classes/ScreenGui (ScreenInsets)
5. https://create.roblox.com/docs/ui/list-flex-layouts , /ui/grid-table-layouts , /ui/page-layouts , /ui/appearance-modifiers
6. https://create.roblox.com/docs/ui/buttons
7. https://create.roblox.com/docs/input (input type detection), /input/mobile, /input/gamepad, /input/mouse-and-keyboard
8. https://create.roblox.com/docs/input/mobile (device orientation)
9. https://create.roblox.com/docs/ui/text-filtering
10. https://create.roblox.com/docs/reference/engine/classes/UIScale , https://create.roblox.com/docs/ui/animation
11. https://create.roblox.com/docs/ui/styling
12. https://create.roblox.com/docs/ui/proximity-prompts , https://create.roblox.com/docs/scripting/security/client-server-boundary
13. https://create.roblox.com/docs/input/input-action-system
14. https://create.roblox.com/docs/reference/engine/classes/UserInputService (InputBegan, gameProcessedEvent)
15. https://create.roblox.com/docs/input/gamepad
16. https://create.roblox.com/docs/reference/engine/classes/GuiObject (Selectable, NextSelection*)
17. https://create.roblox.com/docs/studio/device-simulator (beta toolbar; "Device Emulator" in older docs, see /ui/styling/editor)
18. https://create.roblox.com/docs/ui/9-slice
19. https://create.roblox.com/docs/ui/styling/css-comparisons

## Unverified (from third-party pack)
Not found in official docs; treat as heuristics, never gates: touch target >= 44 px, text >= 11-14 px, contrast 4.5:1 (WCAG, not a Roblox rule; `Color3:GetContrastRatio` exists), Top-bar inset 58 px, phone cell sizes, "40% from top reachable", React/Fusion/Vide frameworks (match the project's), `ParticleEmitter2D` for UI (docs page `ui/2D-particle-emitters` exists; check status before use), `UIShadow`, `CanvasGroup` cost claims.
