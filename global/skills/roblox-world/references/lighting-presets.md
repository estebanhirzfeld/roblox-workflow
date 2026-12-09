# Lighting presets (starting points)

All values are UNCALIBRATED starting points: the operator applies one preset as one batch in Play, takes before/after timed captures (t=2/10/30 s), and only then writes the verified values to `art/style.json`. Never stack post effects; keep bloom moderate.

## Cartoon pop (bright, saturated, primitive-built maps)

Source: short-form creator video (user-supplied, 2026-12-09), heuristic, not Roblox docs. Quote: "Your map doesn't look bad, your lighting does. ... Select Lighting and set Ambient to a bright pink, then lower the brightness. Set Color Shift Top to Beige and Specular Scale to 0.3. For Outdoor Ambient, choose a dark lavender. Now add a colorful cartoon sky. A little color correction and we're done."

The video names colors, not numbers; the RGB values below are our translation.

| Studio property (UI name) | API property | Start value |
|---|---|---|
| Ambient ("bright pink") | `Lighting.Ambient` | `Color3.fromRGB(255, 170, 205)` |
| Brightness ("lower it") | `Lighting.Brightness` | one step below the current value (e.g. 3 -> 2) |
| Color Shift Top ("beige") | `Lighting.ColorShift_Top` | `Color3.fromRGB(245, 222, 179)` |
| Specular Scale ("0.3") | `Lighting.EnvironmentSpecularScale` | `0.3` |
| Outdoor Ambient ("dark lavender") | `Lighting.OutdoorAmbient` | `Color3.fromRGB(95, 80, 130)` |
| Sky ("colorful cartoon sky") | `Sky` child of `Lighting` | a licensed cartoon skybox (store asset -> guardian `policy` + manifest) |
| Color correction ("a little") | `ColorCorrectionEffect` child of `Lighting` | `Saturation = 0.15`, `Contrast = 0.05`, `Brightness = 0` |

Look for: saturated greens and blues, warm highlights, no washed-out grey haze (compare with the "before" look: flat, desaturated, foggy). Reject if highlights burn out or the HUD loses contrast on phone.

Fits: S9 primitive-first maps; station 2 (Polish) lighting pass; gate 5 visual bar (advisory).
