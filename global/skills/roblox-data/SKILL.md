---
name: roblox-data
description: "Trigger: Roblox player data and purchases: DataStoreService, UpdateAsync vs SetAsync, session locking, ProfileStore, schema versioning/migration, BindToClose, DataStore errors/throttling (301-306), MarketplaceService.ProcessReceipt and idempotent grants, game pass checks, rejoin/persistence verification, OrderedDataStore leaderboards, MemoryStore basics. Guardian-owned code. Not remote validation (roblox-networking) or policy (roblox-policy)."
---

# Roblox data and purchases

Guardian-owned. Per fastfood R3, data and purchase code needs guardian `sign` on the exact commit after a fresh green `lune run tests` + `bash tools/check.sh`. Serves station 1 (guardian `write`) and station 3 gate **R5 e** (persistence + rejoin Verified, else report "Assumed"). Offer prices/odds/stance: `roblox-economy`; paid random rules: `roblox-policy`; validation of the remotes that trigger saves/purchases: `roblox-networking`.

## Prerequisites (do first)
- DataStore calls fail in an unpublished place and in Studio without API access. Publish a PRIVATE test place, enable File > Experience Settings > Security > "Enable Studio Access to API Services", and create placeholder products at station 0/1.
- Studio with API access writes LIVE keys. Never enable it on a live game; use a separate test experience, or `store.Mock` (the mock variant of the store returned by `ProfileStore.New`, no DataStore writes) under `RunService:IsStudio()`.
- Data services are server-only.

## Rules
1. One data store (`PlayerData`), one key per player `User_<UserId>`, all state in one table (atomic, fewer requests, easy rollback). Never key by name. Value must stay under 4,194,304 characters (`HttpService:JSONEncode` size); names/keys/scopes under 50 characters.
2. Server memory is the working copy. Read on join, mutate memory, save periodically (shorter than any lock expiry), on leave, in `BindToClose`, and at purchases. Zero client writes.
3. One server owns a player's data at a time (session lock). Without it a slow save plus a fast rejoin duplicates or rolls back items.
4. Prefer `UpdateAsync` when a write depends on the old value or several servers can write; the callback must not yield and returning `nil` cancels the write. `SetAsync` only for new/independent values.
5. Wrap every call in `pcall`; retry transient errors with capped exponential backoff plus jitter; retry per key IN ORDER (a late retry of an old value overwrites newer data); do not retry invalid requests. A failed call may still have written: verify with `GetAsync` + `DataStoreGetOptions.UseCache = false` (default cache is 4 s per instance) before redoing it.
6. Failed load: never save defaults over real data. Kick or run in a no-save state and tell the player.
7. `BindToClose`: save all players in parallel; the server waits 30 s then shuts down. Guard Studio with `RunService:IsStudio()`.
8. Versioned schema: `SchemaVersion` in the template, migrate BEFORE `Reconcile` (Reconcile fills missing keys from the template, so a missing version field would be stamped as current and skip migration; derived from Reconcile semantics). Refuse to save data with a higher version than the server knows.
9. Two profiles are never saved atomically (trades): escrow first and let one record decide; keep trading behind `IsPaidItemTradingAllowed` for paid items (`roblox-policy`).

## ProfileStore (community module, not Roblox-official)
Use it unless the contract names another approach; DataStore2 is legacy. Docs: see Sources. Pin the version, own the copy in `ServerScriptService`.
```luau
--!strict
local Players = game:GetService("Players")
local ServerScriptService = game:GetService("ServerScriptService")
local ProfileStore = require(ServerScriptService.ProfileStore)

local TEMPLATE = { SchemaVersion = 1, Cash = 0, PurchaseIds = {} :: { string } }
local store = ProfileStore.New("PlayerData", TEMPLATE)
local profiles = {} -- [Player] = profile

local function onAdded(player: Player)
	local profile = store:StartSessionAsync(`User_{player.UserId}`, {
		Cancel = function() return player.Parent ~= Players end,
	})
	if profile == nil then
		player:Kick("Data load failed, please rejoin") -- rare: another server holds the session
		return
	end
	profile:AddUserId(player.UserId) -- GDPR / right-to-be-forgotten support
	-- migrate(profile.Data) here, THEN:
	profile:Reconcile()
	profile.OnSessionEnd:Connect(function()
		profiles[player] = nil
		player:Kick("Session ended, please rejoin")
	end)
	if player.Parent == Players then
		profiles[player] = profile
	else
		profile:EndSession()
	end
end

for _, p in Players:GetPlayers() do task.spawn(onAdded, p) end
Players.PlayerAdded:Connect(onAdded)
Players.PlayerRemoving:Connect(function(p)
	local profile = profiles[p]
	if profile then profile:EndSession() end -- always end the session
end)
```
`Steal = true` bypasses session locks: debugging only, never for normal loads. Studio with API access saves to live keys: use `store.Mock`.

## ProcessReceipt (developer products)
Official guarantees: set the callback ONCE in one server Script and handle every product; it runs again for unresolved receipts when the player joins or buys again (no timer retry); it may run on two servers at once; order is not deterministic; the player must be on the server; yielding is allowed. Without a callback receipts are auto-acknowledged and lost. Never grant from `PromptProductPurchaseFinished`. `MarketplaceService:BindReceiptHandler` is a newer alternative (returns `Enum.ReceiptDecision`); keep one mechanism per game.
Return `PurchaseGranted` only when the grant AND its `PurchaseId` are saved; every other path returns `NotProcessedYet`.
```luau
--!strict
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")

local grants: { [number]: (profile: any) -> () } = {} -- [productId] = function(profile) mutate profile.Data end
local profiles: { [Player]: any } = {} -- filled by the join code above

MarketplaceService.ProcessReceipt = function(receipt)
	local player = Players:GetPlayerByUserId(receipt.PlayerId)
	if not player then return Enum.ProductPurchaseDecision.NotProcessedYet end
	local profile = profiles[player]
	while profile == nil and player.Parent == Players do -- wait for the load
		task.wait()
		profile = profiles[player]
	end
	local grant = grants[receipt.ProductId]
	if profile == nil or not profile:IsActive() or grant == nil then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	local function ledgerHas(data: any): boolean
		return table.find(data.PurchaseIds, receipt.PurchaseId) ~= nil
	end
	if not ledgerHas(profile.Data) then
		grant(profile)                                      -- 1. award in memory
		table.insert(profile.Data.PurchaseIds, receipt.PurchaseId) -- 2. record (trim old ids only after they are saved)
		profile:Save()                                      -- 3. force a save
	end
	while profile:IsActive() and not ledgerHas(profile.LastSavedData) do
		task.wait(1) -- yield until saved (cap with a timeout in real code)
	end
	return if ledgerHas(profile.LastSavedData)
		then Enum.ProductPurchaseDecision.PurchaseGranted
		else Enum.ProductPurchaseDecision.NotProcessedYet
end
```
Passes: check ownership on join and on purchase completion (`MarketplaceService:UserOwnsGamePassAsync`), cache the result, never trust the client. Prices and what a product grants come from server config, never from the client.

## Rejoin verification (gate R5 e)
Run in the published test place with API access, not mock, not unpublished:
1. Join, change every saved field (currency, an item, streak/daily timestamp), read the values on the server.
2. Leave (Stop), wait for the save, rejoin the same place, read the values again.
3. Write `artifacts/<slice>/persistence.txt` with before/after values, `DataStoreState == "Access"` (ProfileStore) and console free of save errors.
Result `Verified` only with this evidence; otherwise report `Assumed`. Repeat with a purchase when products exist: buy a placeholder product, rejoin, confirm one grant. Daily rewards and streaks count as saved data.

## OrderedDataStore and MemoryStore basics
- `GetOrderedDataStore`: numbers only, for persistent leaderboards (`GetSortedAsync`, pages); no versioning, `DataStoreKeyInfo` is nil. Write rarely (per run end, not per tick).
- `MemoryStoreService`: fast, shared across servers, NOT durable. Items expire (max/default TTL 45 days): set the shortest expiry that works; never the only copy of valuable data. Studio and live memory stores are isolated. Hash map, sorted map, queue; quota 64 KB + 1.2 KB x users.
- Numbers and limits: `references/limits.md`.

## Unverified (from third-party pack)
Dropped unless re-checked: `MessagingService` 1 kB message limit and best-effort delivery, ordered-store per-server budget `30 + 5 x players`, ProfileStore internal timings (autosave 300 s, steal 40 s, assume-dead 630 s), "profile load over 5 s is a bug", Roblox-native leaderboard registration in Creator Hub, DataStore limits "experience-wide since 2026-07-29" and storage enforcement date, JSONEncode NaN behavior change, mock-based multi-server simulation numbers.

## Sources
- Data stores: https://create.roblox.com/docs/cloud-services/data-stores
- Best practices (one key per player, buffer in memory, retries, UpdateAsync, unknown write outcome): https://create.roblox.com/docs/cloud-services/data-stores/best-practices
- Player data and purchasing sample (session locking, ordered retries, receipt flow): https://create.roblox.com/docs/cloud-services/data-stores/player-data-purchasing
- Versioning, listing, caching (4 s cache, UseCache=false): https://create.roblox.com/docs/cloud-services/data-stores/versioning-listing-and-caching
- Error codes and limits: https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits
- Choose between cloud services (ordered = numbers only, memory stores 45 days): https://create.roblox.com/docs/cloud-services/data-stores-vs-memory-stores
- Memory stores: https://create.roblox.com/docs/cloud-services/memory-stores
- MarketplaceService (ProcessReceipt, BindReceiptHandler, PromptProductPurchaseFinished): https://create.roblox.com/docs/reference/engine/classes/MarketplaceService
- DataModel:BindToClose (30 s): https://create.roblox.com/docs/reference/engine/classes/DataModel#BindToClose
- ProfileStore (community, not official) API, tutorial, developer products: https://madstudioroblox.github.io/ProfileStore/api/ , https://madstudioroblox.github.io/ProfileStore/ , https://madstudioroblox.github.io/ProfileStore/devproducts/
