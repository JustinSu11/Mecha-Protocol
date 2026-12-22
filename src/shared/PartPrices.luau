--!strict
-- What parts cost in Scrap, and what a spare one sells for. Scrap never buys grade 7 or higher.
local BuildRules = require("./BuildRules")
local Parts = require("./Parts")

local PartPrices = {}

-- By grade, from Junk to Siege.
local PRICES = { 320, 640, 1600, 4000, 9600, 24000 }
-- Every crate comes with three of these smaller parts, so they cost less.
local SMALL: { [Parts.Kind]: boolean } = { Structure = true, Joint = true, Arm = true }
local SMALL_SHARE = 0.5
local SELL_SHARE = 0.25

-- Returns nothing for a part that Scrap can't buy, and for one that is free.
function PartPrices.buy(id: string): number?
	local part = Parts.list[id]
	local price = part and PRICES[part.grade]
	if not price or BuildRules.FREE[id] then
		return nil
	end
	return if SMALL[part.kind] then price * SMALL_SHARE else price
end

function PartPrices.sell(id: string): number?
	local price = PartPrices.buy(id)
	return if price then math.floor(price * SELL_SHARE) else nil
end

return PartPrices
