--!strict
local process = require("@lune/process")
-- economy-sim.luau: deterministic idle/tycoon economy model. Run: lune run economy-sim
-- Copy next to the game (tests/EconomySim.luau), replace CONFIG with the contracts' numbers.

type Generator = { name: string, baseCost: number, growth: number, income: number }
type Config = {
	generators: { Generator },
	startCash: number,
	incomeMultiplier: number, -- 1 for a free player; 2 for an x2 pass, etc.
	maxSeconds: number,
}

local CONFIG: Config = {
	generators = {
		{ name = "Generator 1", baseCost = 10, growth = 1.15, income = 1 },
		{ name = "Generator 2", baseCost = 120, growth = 1.15, income = 9 },
		{ name = "Generator 3", baseCost = 1400, growth = 1.15, income = 80 },
	},
	startCash = 0,
	incomeMultiplier = 1,
	maxSeconds = 3600,
}

export type Result = { firstBuy: { [string]: number }, owned: { [string]: number }, cash: number, seconds: number }

-- Buyer policy: always buy the affordable generator with the best payback (cost / income).
local function simulate(config: Config, baseIncome: number): Result
	local owned: { [string]: number } = {}
	local firstBuy: { [string]: number } = {}
	for _, g in config.generators do
		owned[g.name] = 0
	end
	local cash = config.startCash
	for second = 1, config.maxSeconds do
		local income = baseIncome
		for _, g in config.generators do
			income += (owned[g.name] :: number) * g.income
		end
		cash += income * config.incomeMultiplier
		local bestName: string? = nil
		local bestPayback = math.huge
		local bestCost = 0
		for _, g in config.generators do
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
	return { firstBuy = firstBuy, owned = owned, cash = cash, seconds = config.maxSeconds }
end

local BASE_INCOME = 1 -- the free passive trickle the player always has (cash per second)

local function withMultiplier(multiplier: number): Result
	local copy = table.clone(CONFIG)
	copy.incomeMultiplier = multiplier
	return simulate(copy, BASE_INCOME)
end

local free = withMultiplier(1)
local boosted = withMultiplier(2)

local failures = 0
local function check(ok: boolean, message: string)
	if not ok then
		failures += 1
		print("FAIL: " .. message)
	end
end

for _, g in CONFIG.generators do
	local t = free.firstBuy[g.name]
	print(`{g.name}: free player first buy at {if t then tostring(t) .. " s" else "never"}`)
	check(t ~= nil, `{g.name} is never bought by a free player within {CONFIG.maxSeconds} s (dead end or wall)`)
end
-- Pacing targets (edit with the contracts).
local MAX_FIRST_BUY = 60 -- first upgrade within 60 s
local MAX_LAST_BUY = 1200 -- last generator within 20 min
local MIN_LAST_BUY = 120 -- lower bound: owning everything sooner means progression is trivial
local MIN_STAGE_GAP = 5 -- lower bound: each generator's first buy comes at least this many s after the previous one
check((free.firstBuy[CONFIG.generators[1].name] or math.huge) <= MAX_FIRST_BUY, `first upgrade takes longer than MAX_FIRST_BUY ({MAX_FIRST_BUY} s)`)
local last = CONFIG.generators[#CONFIG.generators].name
check((free.firstBuy[last] or math.huge) <= MAX_LAST_BUY, `last generator takes longer than MAX_LAST_BUY ({MAX_LAST_BUY} s)`)
local lastT = free.firstBuy[last]
if lastT then
	check(lastT >= MIN_LAST_BUY, `last generator bought at {lastT} s, sooner than MIN_LAST_BUY ({MIN_LAST_BUY} s): progression is trivial`)
end
for i = 2, #CONFIG.generators do
	local prev, cur = free.firstBuy[CONFIG.generators[i - 1].name], free.firstBuy[CONFIG.generators[i].name]
	if prev and cur then
		check(cur - prev >= MIN_STAGE_GAP, `{CONFIG.generators[i].name} first buy only {cur - prev} s after the previous stage, under MIN_STAGE_GAP ({MIN_STAGE_GAP} s): stage skipped`)
	end
end
-- A x2 boost must help but must not skip the curve: between 1.3x and 2.5x faster.
local a, b = free.firstBuy[last], boosted.firstBuy[last]
if a and b then
	local speedup = a / b
	print(`x2 boost speeds the last generator by {string.format("%.2f", speedup)}x`)
	check(speedup >= 1.3 and speedup <= 2.5, "x2 boost speed-up outside 1.3x-2.5x")
end

if failures > 0 then
	print(`ECONOMY_FAIL ({failures})`)
	process.exit(1)
end
print("ECONOMY_OK")
