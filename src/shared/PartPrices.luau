--!strict
-- What parts cost in Scrap, and what a spare one sells for. Scrap never buys grade 5 or higher: Justin chose on
-- 2027-01-01 that those cost Robux.
local BuildRules = require("./BuildRules")
local Crates = require("./Crates")
local Parts = require("./Parts")

local PartPrices = {}

PartPrices.HIGHEST_GRADE = 4
-- What a part is worth by grade, from Junk to Siege. Military and Siege parts can only be sold for a share of it.
local WORTH = { 320, 640, 1600, 4000, 9600, 24000 }
-- Every crate comes with three of these smaller parts, so they cost less.
local SMALL_SHARE = 0.5
local SELL_SHARE = 0.25

local function worth(id: string): number?
	local part = Parts.list[id]
	local price = part and WORTH[part.grade]
	if not price or BuildRules.FREE[id] then
		return nil
	end
	return if table.find(Crates.EXTRA_JOBS, Parts.jobs[id]) then price * SMALL_SHARE else price
end

-- Returns nothing for a part that Scrap can't buy, and for one that is free.
function PartPrices.buy(id: string): number?
	local part = Parts.list[id]
	return if part and part.grade <= PartPrices.HIGHEST_GRADE then worth(id) else nil
end

function PartPrices.sell(id: string): number?
	local price = worth(id)
	return if price then math.floor(price * SELL_SHARE) else nil
end

return PartPrices
