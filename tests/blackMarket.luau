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
	assert(#offers == 5, "The market has empty slots")
	local seen: { [string]: boolean } = {}
	local ids = ""
	for index, offer in offers do
		assert(not seen[offer.id], "The same part is offered twice")
		seen[offer.id] = true
		ids ..= offer.id .. " "
		assert(Parts.list[offer.id].grade <= 6 and offer.normal == PartPrices.buy(offer.id))
		local least, most = math.floor(offer.normal * 0.6), offer.normal * 0.8
		assert(offer.price >= least and offer.price <= most, `{offer.id} has a discount outside 20% to 40%`)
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
	assert(#deals == 5 and #all == 12)
	for index, deal in deals do
		assert(not seen[deal.id] and again[index].id == deal.id, "A deal is there twice, or differs between servers")
		seen[deal.id], picks[deal.id] = true, true
	end
end
for _, deal in all do
	assert(picks[deal.id], `{deal.id} never comes up`)
end
assert(#BlackMarket.pickDeals({ all[1], all[2] }, rolls(1)) == 2 and #BlackMarket.pickDeals({}, rolls(1)) == 0)

-- Held parts, which have no model yet, aren't offered. The stock is still full, even if every part is held.
local held: { [string]: boolean } = {}
for id in Parts.list do
	held[id] = Parts.jobs[id] == "Missile" or Parts.jobs[id] == "Drone"
end
for seed = 1, 500 do
	local offers = BlackMarket.stock(rolls(seed), held)
	assert(#offers == 5, "Holding parts left empty slots")
	for _, offer in offers do
		assert(not held[offer.id], `{offer.id} is held but offered`)
	end
end
for id in held do
	held[id] = true
end
assert(#BlackMarket.stock(rolls(1), held) == 5, "With every part held the market is empty")
for _, deal in BlackMarket.pickDeals(all, rolls(1), { Part1 = true, Part2 = true }) do
	assert(deal.id ~= "Part1" and deal.id ~= "Part2", "A held part is a Robux deal")
end
print("ok: five different real discounts, the same on every server")
