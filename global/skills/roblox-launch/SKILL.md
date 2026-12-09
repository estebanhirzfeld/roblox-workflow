---
name: roblox-launch
description: "Trigger: AnalyticsService instrumentation plan (fastfood station 1), storefront (station 4: icon, thumbnails, title/description, publish, .rbxl backup, Ads Manager) or register (station 5: Creator Hub numbers, kill/iterate/scale report). Metrics, thumbnails, publish only. Process lives in roblox-fastfood; criteria in roblox-manifesto."
---

# Roblox launch (stations 1, 4, 5)

Station 1 instruments, station 4 packages and publishes, station 5 reads real numbers. Never invent numbers: the human reads Creator Hub values into the report. Manifesto figures are heuristics, never thresholds (`roblox-manifesto`). Policy items (timers, paid random, uploads) go to guardian `policy` first.

## Station 1: AnalyticsService plan (builder, server only)
Rules (official): events fire from the **server**, in a **published** game only (not client, not Studio); data appears in dashboards after up to ~24 h. A client request (RemoteEvent) must be validated server-side before logging (funnel step in range). Limits: 120 + 20 x CCU requests/min; 3 custom fields; 10 currencies; 100 SKUs and 100 custom event names; 10 funnels, 100 steps each. Put variants in custom fields, not event names (e.g. one `PlantSeed` event, field = plant). Batch with an event value instead of firing in a tight loop.

| Need | Instrument |
|---|---|
| D1 / D7 / D30, session time, playtime | Nothing to code: Creator Hub Retention/Engagement compute them. Declare them in the contract as the station-5 metrics |
| Bounce (first-minute drop) | `LogOnboardingFunnelStepEvent(player, step, name)` after each first-minute step (joined, first action, first reward, loop 1 done); read with the "New User First Session Retention" chart |
| Core loop use | `LogCustomEvent(player, "LoopCompleted", 1, {CustomField01 = variant})` + duration events with a value |
| Funnels (shop/offers) | `LogFunnelStepEvent(player, "Shop", HttpService:GenerateGUID(), step, name)`; one GUID per shop opening |
| Economy | `LogEconomyEvent(player, Enum.AnalyticsEconomyFlowType.Source/Sink, currency, amount, endingBalance, Enum.AnalyticsEconomyTransactionType.X.Name, itemSku)`: log every source AND sink with the true ending balance, or the dashboard misleads |
| Segments | `AnalyticsService:GetPlayerSegmentsAsync(player)` (pcall) only when an offer/onboarding must adapt |

Write one `Analytics` module (single place that logs); other modules call it, never `AnalyticsService` directly. The event list goes in the contract. Evidence: after the first published test, the operator confirms the server console lines and the human confirms the data in Creator Hub the next day (until then "Assumed", never "Verified").

## Station 4: storefront (art director `assets`, human approves)
Box: half day. Real game assets only; never misleading.
- **Icon**: square, >= 512x512, still readable at 150x150 (preview it small); expresses theme/tone/genre; must pass moderation.
- **Thumbnails**: 16:9, ideally 1920x1080, < 3 MB, up to 10 images/videos; no essential text/subject at the bottom (player count covers it); relevant imagery of what the player gets. Videos: authentic gameplay, no voice-over, no ads/claims text.
- **CTR checklist** (manifesto, heuristics): readable in 0.5 s at feed size, one giant central object, clear face/emotion, <= 3 giant words, thick outline, 3 promises (e.g. heist, surprise, noob-to-pro) as separate thumbnails. Image contact sheet: operator renders each at feed size and 150x150.
- **Home-page personalization**: activate 2-5 thumbnails, keep several active, change them with the next major update. Compare "Qualified Play Through Rate" per thumbnail; wait for data (manifesto: ignore early spikes, 2-3 days).
- **Title/description/devices**: written from the contract's loop + twist; no claims the game cannot keep. Devices: the phone gate (R5 c) must be Verified before enabling phone.
- **Ads Manager** (optional, human funds): goal Plays for a new game; up to 10 thumbnails per campaign served evenly; daily or lifetime budget; campaigns are reviewed (up to 24 h); expect several days before judging. Agents draft the campaign; the human submits and pays. A campaign brings players to the door, retention keeps them.
- **Publish**: only after an explicit human OK, in this order: gates passed (R5), rejoin check Verified/Assumed stated, final commit, `.rbxl` backup saved locally (our practice; publishing itself stores the place in the cloud), upload each asset with the human approving it, then publish, then release public as a separate human decision.

## Station 5: register (orchestrator + human)
Data: Creator Hub Analytics (Retention, Engagement, Acquisition, Funnel/Explore/Economy for the station-1 events). Window and thresholds were written in the contract BEFORE publish. Note: D7 for a cohort exists only 7 days after that cohort's first play: a 3-day window cannot judge D7; declare which metrics each window can answer. Similar-game benchmark scorecards need 100+ DAU and are a comparison, not a threshold.

Report template (human fills values, agent writes the rest):
```
Game / version / publish date:   Window (from-to):   Thresholds source: contract
| Metric | Threshold | Value (human-read) | Source page |
| D1 | | | Retention |   | D7 | | | Retention |
| Avg session time | | | Engagement |   | First-minute funnel drop | | | Funnel |
| Qualified play-through rate (per thumbnail) | | | Acquisition/Thumbnails |
Observations (facts only):   Decision: kill | iterate (name the change) | scale (name the spend)
```
Decide by comparing values with the declared thresholds; ambiguity -> ask the human.

## Sources
- Event types, limits, server-only: https://create.roblox.com/docs/production/analytics/event-types ; custom: .../analytics/custom-events ; funnel: .../analytics/funnel-events ; economy: .../analytics/economy-events
- Retention/engagement/acquisition, benchmarks, segments: .../analytics/retention , .../analytics/engagement , https://create.roblox.com/docs/production/analytics
- Thumbnails/icons/personalization: https://create.roblox.com/docs/production/publishing/thumbnails , .../publishing/experience-icons
- Ads Manager: https://create.roblox.com/docs/production/promotion/ads-manager
- Publishing: https://create.roblox.com/docs/production/publishing/publish-games-and-places
- CTR checklist/heuristics: `roblox-manifesto`.

## Unverified (from third-party pack)
Dropped: ConfigService/A-B experiments, badges, experience notifications, timed-event patterns, pricing/regional pricing, starter-bundle price points (25-99 Robux), Creator Rewards, Player Support, Kids/Select 100-player threshold, Oct 2026 pipeline change note, QPTR/bounce renamings, Scenario/image-tool steps (outside this skill or not verified here). Pricing belongs to `roblox-economy`; live ops to a later skill if a game needs it.
