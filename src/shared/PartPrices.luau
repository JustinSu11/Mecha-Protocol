--!strict
-- What parts cost in Scrap, and what a spare one sells for. Scrap never buys grade 7 or higher.
local Parts = require("./Parts")

local PartPrices = {}

-- By grade, from Junk to Siege.
local PRICES = { 320, 640, 1600, 4000, 9600, 24000 }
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

return PartPrices
