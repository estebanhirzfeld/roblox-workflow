--!strict
-- Slice 1 economy model for tycoon-trial. Run: lune run economy-sim
-- Numbers are the ones written in rebanada-1-contracts.md; change them here first, then the contracts.

local process = require("@lune/process")

type Generator = { name: string, baseCost: number, growth: number, income: number }

local CONFIG = {
	generators = {
		{ name = "Lágrimas de Noob", baseCost = 25, growth = 1.18, income = 1 },
		{ name = "Uranio Arcano", baseCost = 300, growth = 1.20, income = 12 },
		{ name = "Empanada Cósmica", baseCost = 3500, growth = 1.22, income = 140 },
	} :: { Generator },
	maxSeconds = 3600,
}
local BASE_INCOME = 1 -- the cauldron trickle every player has from the first second
local MAX_FIRST_BUY = 60
local MAX_LAST_BUY = 1200 -- 20 min for the last dropper's first purchase
local MIN_LAST_BUY = 120 -- owning the last dropper sooner than this means progression is trivial
local MIN_STAGE_GAP = 5

type Result = { firstBuy: { [string]: number }, owned: { [string]: number } }

local function simulate(multiplier: number): Result
	local owned: { [string]: number } = {}
	local firstBuy: { [string]: number } = {}
	for _, g in CONFIG.generators do
		owned[g.name] = 0
	end
	local cash = 0
	for second = 1, CONFIG.maxSeconds do
		local income = BASE_INCOME
		for _, g in CONFIG.generators do
			income += (owned[g.name] :: number) * g.income
		end
		cash += income * multiplier
		local bestName: string? = nil
		local bestPayback = math.huge
		local bestCost = 0
		for _, g in CONFIG.generators do
			local cost = g.baseCost * g.growth ^ (owned[g.name] :: number)
			if cost <= cash and cost / g.income < bestPayback then
				bestPayback, bestName, bestCost = cost / g.income, g.name, cost
			end
		end
		if bestName then
			cash -= bestCost
			owned[bestName] = (owned[bestName] :: number) + 1
			if firstBuy[bestName] == nil then
				firstBuy[bestName] = second
			end
		end
	end
	return { firstBuy = firstBuy, owned = owned }
end

local free = simulate(1)
local boosted = simulate(2)
local failures = 0
local function check(ok: boolean, message: string)
	if not ok then
		failures += 1
		print("FAIL: " .. message)
	end
end

for _, g in CONFIG.generators do
	local t = free.firstBuy[g.name]
	print(`{g.name}: first buy at {if t then tostring(t) .. " s" else "never"}`)
	check(t ~= nil, `{g.name} is never bought by a free player (dead end or wall)`)
end
local first, last = CONFIG.generators[1].name, CONFIG.generators[#CONFIG.generators].name
check((free.firstBuy[first] or math.huge) <= MAX_FIRST_BUY, `first upgrade later than MAX_FIRST_BUY ({MAX_FIRST_BUY} s)`)
local lastT = free.firstBuy[last]
check((lastT or math.huge) <= MAX_LAST_BUY, `last dropper later than MAX_LAST_BUY ({MAX_LAST_BUY} s)`)
if lastT then
	check(lastT >= MIN_LAST_BUY, `last dropper at {lastT} s, sooner than MIN_LAST_BUY ({MIN_LAST_BUY} s): trivial progression`)
end
for i = 2, #CONFIG.generators do
	local prev, cur = free.firstBuy[CONFIG.generators[i - 1].name], free.firstBuy[CONFIG.generators[i].name]
	if prev and cur then
		check(cur - prev >= MIN_STAGE_GAP, `{CONFIG.generators[i].name} only {cur - prev} s after the previous stage (MIN_STAGE_GAP {MIN_STAGE_GAP} s)`)
	end
end
local a, b = free.firstBuy[last], boosted.firstBuy[last]
if a and b then
	local speedup = a / b
	print(`x2 overcharge speeds the last dropper by {string.format("%.2f", speedup)}x`)
	check(speedup >= 1.3 and speedup <= 2.5, "x2 boost outside the 1.3x-2.5x band")
end
-- Owned counts show the curve does not run away within an hour.
for _, g in CONFIG.generators do
	print(`{g.name}: {free.owned[g.name]} owned after {CONFIG.maxSeconds / 60} min`)
end

if failures > 0 then
	print(`ECONOMY_FAIL ({failures})`)
	process.exit(1)
end
print("ECONOMY_OK")
