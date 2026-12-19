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
-- Robux deals: five different ones, the same on every server, and all there are when there are fewer.
local all = {}
for number = 1, 12 do
	table.insert(all, { id = `Part{number}`, product = number, normal = 100 + number })
end
local picks: { [string]: boolean } = {}
for seed = 1, 200 do
	local deals = BlackMarket.pickDeals(all, rolls(seed))
	local again = BlackMarket.pickDeals(all, rolls(seed))
	local seen: { [string]: boolean } = {}
	assert(#deals == BlackMarket.ROBUX_DEALS and #all == 12)
	for index, deal in deals do
		assert(not seen[deal.id] and again[index].id == deal.id, "A deal is there twice, or differs between servers")
		seen[deal.id], picks[deal.id] = true, true
	end
end
for _, deal in all do
	assert(picks[deal.id], `{deal.id} never comes up`)
end
assert(#BlackMarket.pickDeals({ all[1], all[2] }, rolls(1)) == 2 and #BlackMarket.pickDeals({}, rolls(1)) == 0)
print("ok: five different real discounts, the same on every server")
