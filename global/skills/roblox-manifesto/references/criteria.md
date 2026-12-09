# Manifesto detail

## Juicy button script (Luau, from the guide)
```lua
local button = script.Parent
local uiScale = button:WaitForChild("UIScale")
local soundHover = button:WaitForChild("hover")
local soundClick = button:WaitForChild("click")
local TweenService = game:GetService("TweenService")
local tweenInfo = TweenInfo.new(0.15, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local function animateScale(target)
	TweenService:Create(uiScale, tweenInfo, {Scale = target}):Play()
end
local hovering = false
button.MouseEnter:Connect(function() hovering = true soundHover:Play() animateScale(1.1) end)
button.MouseLeave:Connect(function() hovering = false animateScale(1.0) end)
button.MouseButton1Down:Connect(function() soundClick:Play() animateScale(0.95) end)
button.MouseButton1Up:Connect(function() animateScale(hovering and 1.1 or 1.0) end) -- click sound plays once, on Down
```
Correction to the source script (it replayed the click on release and left tapped buttons at 1.1 on phones): `hovering` releases to 1.0 when the pointer is not over the button. `MouseEnter`/`MouseLeave` do not fire on touch; on phone rely on press/release (the 2-aspect-ratio phone gate covers it). The click handler must only request an action; the server validates it.

## Source heuristics (unsourced; never gates)
- ~99% of single-player experiences fail.
- CTR 2% -> 4.7% after 200,000 impressions on one game; early spike ~11% was noise.
- 36 thumbnail variants in 3 promises of 12; 700+ word brief; ~$12/day per campaign.
- Reviewed 500 thumbnails to derive the checklist.
- Fewer than 1 effective player per 100 ads in both thumbnail versions: CTR is not retention.

## Reward-message pair
| Passive | FOMO (as written) |
|---|---|
| "Here is a reward for playing today." | "You will lose this exclusive reward if you don't come back tomorrow." |

## Sources
manifiesto-final-juego-viral-roblox.md, manifiesto-desarrollador-roblox.md, guia-pulido-juegos-roblox.md, optimizacion-ctr-miniaturas-roblox.md (human's desktop; Spanish).
