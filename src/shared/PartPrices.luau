--!strict
-- What parts cost in Scrap, and what a spare one sells for. Scrap never buys grade 7 or higher.
local BuildRules = require("./BuildRules")
local Parts = require("./Parts")

local PartPrices = {}

-- By grade, from Junk to Siege.
local PRICES = { 40, 80, 200, 500, 1200, 3000 }
-- Big builds need many structure parts, so they cost less.
local STRUCTURE_SHARE = 0.5
local SELL_SHARE = 0.25

-- Returns nothing for a part that Scrap can't buy.
function PartPrices.buy(id: string): number?
	local part = Parts.list[id]
	local price = part and PRICES[part.grade]
	if not price then
		return nil
	end
	return if part.kind == "Structure" then price * STRUCTURE_SHARE else price
end

function PartPrices.sell(id: string): number?
	local price = PartPrices.buy(id)
	return if price then math.floor(price * SELL_SHARE) else nil
end

-- How many copies no saved build needs. Only these can be sold.
function PartPrices.spare(id: string, owned: { [string]: number }, builds: { BuildRules.Build }): number
	local needed = 0
	for _, build in builds do
		local used = 0
		for _, placed in build do
			used += if placed.id == id then 1 else 0
		end
		needed = math.max(needed, used)
	end
	return math.max((owned[id] or 0) - needed, 0)
end

return PartPrices
