--!strict
-- What parts cost in Scrap, and what a spare one sells for. Scrap never buys grade 5 or higher: Justin chose on
-- 2027-01-01 that those cost Robux.
local BuildRules = require("./BuildRules")
local Crates = require("./Crates")
local Parts = require("./Parts")

local PartPrices = {}

-- By grade, from Junk. Twice what they were until 2027-01-02, because players earn far more Scrap than when those were
-- set. See "How fast Scrap is spent" in the design doc.
local PRICES = { 640, 1280, 3200, 8000 }
-- What a spare one sells for, up to Siege. Selling is income too, so this didn't go up with the prices.
local SALES = { 80, 160, 400, 1000, 2400, 6000 }
PartPrices.HIGHEST_GRADE = #PRICES
-- Every crate comes with three of these smaller parts, so they cost less.
local SMALL_SHARE = 0.5

local function lookUp(byGrade: { number }, id: string): number?
	local part = Parts.list[id]
	local scrap = part and byGrade[part.grade]
	if not scrap or BuildRules.FREE[id] then
		return nil
	end
	return if table.find(Crates.EXTRA_JOBS, Parts.jobs[id]) then scrap * SMALL_SHARE else scrap
end

-- Returns nothing for a part that Scrap can't buy, and for one that is free.
function PartPrices.buy(id: string): number?
	return lookUp(PRICES, id)
end

function PartPrices.sell(id: string): number?
	return lookUp(SALES, id)
end

return PartPrices
