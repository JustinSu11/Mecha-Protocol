--!strict
local Crates = require("../src/shared/Crates")
local PartPrices = require("../src/shared/PartPrices")
local Parts = require("../src/shared/Parts")
local StarterKit = require("../src/shared/StarterKit")

assert(PartPrices.buy("JunkCannon") == 40 and PartPrices.buy("SiegeCannon") == 3000)
assert(PartPrices.buy("JunkFrame") == 20 and PartPrices.sell("JunkFrame") == 5 and PartPrices.sell("SiegeLeg") == 750)
assert(PartPrices.buy("NoSuchPart") == nil and PartPrices.sell("NoSuchPart") == nil)
for id, part in Parts.list do
	local price, back = PartPrices.buy(id), PartPrices.sell(id)
	assert((price ~= nil) == (part.grade <= 6), `Scrap has the wrong say over {id}`)
	if price and back then
		assert(price % 1 == 0 and back % 1 == 0 and back > 0 and back < price, `{id} has a bad price`)
	end
end

-- Selling everything from a crate gives back much less than the crate cost, on average.
for id, crate in Crates.list do
	local cost = crate.price
	if not cost then
		continue
	end
	for _, choice in Crates.CHOICES do
		local main, extra = Crates.chances(crate, choice)
		local back = 0
		for _, chance in main do
			back += (PartPrices.sell(chance.id) or 0) * chance.percent / 100
		end
		for _, chance in extra do
			back += 3 * (PartPrices.sell(chance.id) or 0) * chance.percent / 100
		end
		assert(back < cost / 2, `Selling what comes out of a {id} gives back {back} of {cost}`)
	end
end

-- Parts in any saved build stay. Two builds can share the same copies.
local owned = { JunkCpu = 1, JunkLeg = 5, JunkCannon = 1 }
assert(PartPrices.spare("JunkLeg", owned, { StarterKit.build }) == 3)
assert(PartPrices.spare("JunkLeg", owned, { StarterKit.build, StarterKit.build }) == 3)
assert(PartPrices.spare("JunkCpu", owned, { StarterKit.build }) == 0, "The last CPU can't be sold")
assert(
	PartPrices.spare("JunkFrame", owned, { StarterKit.build }) == 0 and PartPrices.spare("JunkWheel", owned, {}) == 0
)
print("ok: prices by grade, selling, crates that can't be resold at a profit and spare parts")
