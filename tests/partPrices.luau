--!strict
local BuildRules = require("../src/shared/BuildRules")
local Crates = require("../src/shared/Crates")
local PartPrices = require("../src/shared/PartPrices")
local Parts = require("../src/shared/Parts")

assert(PartPrices.buy("JunkCannon") == 640 and PartPrices.buy("RiotCannon") == 8000)
-- The three types that every crate adds cost half.
for _, job in { "RamPlate", "Thruster", "HoverStabilizer" } do
	assert(PartPrices.buy(`Junk{job}`) == 320 and PartPrices.sell(`Junk{job}`) == 40, job)
end
assert(PartPrices.buy("JunkShield") == 640)
-- The prices doubled on 2027-01-02, and what a spare one pays stayed.
assert(PartPrices.sell("JunkCannon") == 80 and PartPrices.sell("RiotCannon") == 1000)
-- Military and Siege parts cost Robux since 2027-01-01, and a spare one still sells for Scrap.
assert(PartPrices.buy("MilitaryLeg") == nil and PartPrices.sell("MilitaryLeg") == 2400)
assert(PartPrices.buy("SiegeLeg") == nil and PartPrices.sell("SiegeLeg") == 6000)
assert(PartPrices.buy("NoSuchPart") == nil and PartPrices.sell("NoSuchPart") == nil)
for id, part in Parts.list do
	local price, back = PartPrices.buy(id), PartPrices.sell(id)
	assert((price ~= nil) == (part.grade <= 4 and not BuildRules.FREE[id]), `Scrap has the wrong say over {id}`)
	assert(
		(back ~= nil) == (part.grade <= 6 and not BuildRules.FREE[id]),
		`{id} sells when it should not, or the reverse`
	)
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
print("ok: prices by grade, selling and crates that can't be resold at a profit")
