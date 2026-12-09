---
name: roblox-policy
description: "Trigger: Roblox platform policy and compliance check: paid random items (eggs, crates, spin wheels, luck boosts) and odds disclosure, PolicyService restrictions, TextService filtering of player-written text (signs, pet names, notes), chat vs editable text, FOMO / limited-time / timer claims, content maturity questionnaire, Creator Store and audio licensing, off-platform links, ads, guardian `policy` mode. Not for data saving or remote validation."
---

# Roblox policy

Platform rules only: what Roblox requires or enforces. Game taste (monetization stance, pacing) lives in `roblox-economy-monetization`; do not restate it here.

Serves fastfood: station 0 (declare monetization/chat/audio surfaces in the contract), station 1 (build the filter and PolicyService gates), station 3 gate **R5 g** (guardian `policy` = `clear`), station 4 (maturity questionnaire before publish). Companions: `roblox-data` (purchase grants), `roblox-networking` (rate limits on text remotes).

Policies change. Every rule below carries a source in `## Sources`; if a task touches a rule not listed here, read the official page first and report it as unverified until you do.

## Guardian `policy` procedure
1. List the surfaces the change touches: paid random items, trading, player-written text, chat, timers/limited offers, uploads (images, meshes, audio), external links, ads.
2. Check each against the table. Return `clear`, or itemized blockers (`path:line - rule - fix`).
3. Blockers = rows marked **B**. Rows marked **N** are notes. A missing `monetization stance` in `docs/contracts.md` is a blocker (ask the human).

| Surface | Rule | Level |
|---|---|---|
| Paid random item (any outcome bought with Robux, directly or via Robux-bought currency, incl. luck boosts, pity, enhancement and combination items; bundles containing one) | Exact numeric odds per outcome, shown before purchase, percentages sum to 100%; a lone (i) icon is not enough; boosts explained numerically and odds updated while active; one-time outcomes update remaining odds per user. Details: `roblox-economy-monetization` Platform rules | B |
| Paid random item | Every possible outcome must give some benefit (no outcome where the player just loses the payment) | B |
| Paid random item | `PolicyService:GetPolicyInfoForPlayerAsync`: when `ArePaidRandomItemsRestricted` is true apply one treatment (unpaid earnable path, disclosed fixed order, direct priced purchase, hide, block with message, move player away) | B |
| Trading of paid items | Gate with `IsPaidItemTradingAllowed` | B |
| Player-written text others see | Server-side `TextService:FilterStringAsync` before display; re-filter at display time if stored | B |
| Player-editable text others see (signs, notes, pet names) | At least 60 s between submissions per player; no reply feature; this is not a chat substitute | B |
| Player-to-player conversation (<60 s back-and-forth) | Must go through `TextChatService`; never a custom channel | B |
| Content ratings | Questionnaire completed and accurate before release | B |
| Uploaded/used assets | Only content you own or have permission to use; no third-party IP; moderation applies regardless of rating | B |
| External links | URLs only through the Social Links feature, never in game text | B |
| Ads | Third-party ad integrations need Roblox registration; no programmatic calls to third-party ad services; check `AreAdsAllowed` | B |
| Real-money prizes / contests, donation prompts | Not allowed without Roblox | B |
| Limited-time offers and timers | See FOMO below | B if untrue, else N |

## PolicyService gate (server)
```luau
--!strict
local PolicyService = game:GetService("PolicyService")

export type Policy = { paidRandomRestricted: boolean, tradingAllowed: boolean }

-- Fail closed: when the lookup errors, treat the player as restricted (design choice, not a doc rule).
local function getPolicy(player: Player): Policy
	local ok, info = pcall(PolicyService.GetPolicyInfoForPlayerAsync, PolicyService, player)
	if not ok then
		return { paidRandomRestricted = true, tradingAllowed = false }
	end
	return {
		paidRandomRestricted = info.ArePaidRandomItemsRestricted,
		tradingAllowed = info.IsPaidItemTradingAllowed,
	}
end

return { getPolicy = getPolicy }
```
Call it on the server when the player joins (cache per player) and again before every paid-random purchase prompt; never trust a client value.

## Filtering player text (server)
```luau
--!strict
local TextService = game:GetService("TextService")

-- Text every player will see (sign, board). nil = filtering failed: show nothing, never the raw text.
local function filterForAll(text: string, fromUserId: number): string?
	local ok, result = pcall(function()
		local r = TextService:FilterStringAsync(text, fromUserId)
		return r:GetNonChatStringForBroadcastAsync()
	end)
	return if ok then result else nil
end
return { filterForAll = filterForAll }
```
- Filter after submit (never per keystroke). Cap length and apply the 60 s per-player limit BEFORE filtering. Per-viewer text: `GetNonChatStringForUserAsync(toUserId)`.
- Required for any displayed text you do not control: typed input, random-letter word generators, external web content, text loaded from a DataStore. Static text you wrote does not need it.
- From May 2027 platform-integrated chat is required: do not build on reading chat message text; use `TextChatCommand`s and `DisplaySystemMessage`.
- Remote for the text input: validate type/length per `roblox-networking`.

## FOMO, timers, limited offers
- Official docs describe limited-time events and visible event timers as normal live-ops. The manifesto's FOMO/streak mechanics are allowed when TRUE.
- Platform rule that applies: deceptive content used to drive monetization is prohibited. So: a countdown must reflect a real end, an item labelled limited must really be removed, a discount must be real. Back the end time with server time or data, not a client clock.
- Daily/streak rewards: policy-neutral; treat as a design decision, not a blocker.

## Maturity questionnaire (station 4)
Release requires content ratings: answer the questionnaire in Creator Hub for each game, accurately; no ratings = playability restricted; inaccurate answers = moderation of game and account. Ratings cover your content, not player-brought avatar items. Realistic or excessive violence, blood, crude humor or romantic themes in uploaded assets may be moderated whatever the rating.

## Store and audio assets
- Prefer Creator Store audio/models by Roblox or licensed partners, or audio you made. Import only what you are sure you may use.
- Uploaded audio goes through moderation; allow the wait before station 2 checks. Record creator + asset id in `assets/manifest.json`.
- Run guardian `policy` before using any store asset or upload.

## Output (guardian return)
`verdict: clear | blocked` + `defects_or_blockers: <path:line - rule - fix, or none>` + sources used. Do not invent a rule; unknown = ask the human or mark unverified.

## Unverified (from third-party pack)
Kept because the guardian and economy skill already treat them as house rules; NOT found in Roblox's published docs. Report as notes, not blockers, unless the human confirms:
- Copy toward minors should avoid pushy wording ("LAST CHANCE, ACT NOW"; prefer "View Item", "See Price").
- A restarting countdown is forbidden (only the general deceptive-content rule is verified).
- Discounts must not be permanent or last only seconds.
- A numeric cap on timers or FOMO frequency (no official number exists; manifesto numbers are heuristics).

## Sources
- Community Standards (Roblox Economy, Paid Random Items, Integrity, Directing Users Off-Platform, Advertising, Contests): https://about.roblox.com/community-standards
- Paid random items: https://create.roblox.com/docs/production/monetization/paid-random-items
- PolicyService: https://create.roblox.com/docs/reference/engine/classes/PolicyService
- Text filtering: https://create.roblox.com/docs/ui/text-filtering
- Temporary text limits: https://create.roblox.com/docs/ui/temporary-limits
- Chat system guidelines (chat vs editable text, 1-minute limit, no replies): https://create.roblox.com/docs/chat/guidelines
- Rate-limited text input example: https://create.roblox.com/docs/chat/examples/rate-limit-public-text-inputs
- Platform-integrated chat (required May 2027): https://create.roblox.com/docs/chat/platform-integrated-chat
- Content ratings: https://create.roblox.com/docs/production/promotion/content-ratings
- Audio assets (Creator Store, import, moderation): https://create.roblox.com/docs/audio/assets
- Asset privacy: https://create.roblox.com/docs/projects/assets/privacy
- Live-ops limited-time events: https://create.roblox.com/docs/production/game-design/liveops-essentials
- Restricted content policy: https://en.help.roblox.com/hc/en-us/articles/15869919570708-Restricted-Content-Policy
