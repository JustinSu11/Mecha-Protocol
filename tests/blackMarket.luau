--!strict
local BlackMarket = require("../src/shared/BlackMarket")
local PartPrices = require("../src/shared/PartPrices")
local Parts = require("../src/shared/Parts")

local function rolls(seed: number): () -> number
	local state = seed
	return function(): number
		state = (state * 16807) % 2147483647
		return state / 2147483647
	end
end

local last = ""
local changes = 0
for seed = 1, 500 do
	local offers = BlackMarket.stock(rolls(seed))
	assert(#offers == BlackMarket.SCRAP_OFFERS, "The market has empty slots")
	local seen: { [string]: boolean } = {}
	local ids = ""
	for index, offer in offers do
		assert(not seen[offer.id], "The same part is offered twice")
		seen[offer.id] = true
		ids ..= offer.id .. " "
		assert(Parts.list[offer.id].grade <= 6 and offer.normal == PartPrices.buy(offer.id))
		local share = offer.price / offer.normal
		assert(share >= 0.59 and share <= 0.8, `{offer.id} has a discount outside 20% to 40%`)
		assert(offer.price > (PartPrices.sell(offer.id) or 0), "Reselling an offer makes Scrap")
		assert(BlackMarket.stock(rolls(seed))[index].id == offer.id, "Two servers would show different offers")
	end
	if ids ~= last then
		changes += 1
	end
	last = ids
end
assert(changes > 490, "The stock barely changes")
print("ok: five different real discounts, the same on every server")
