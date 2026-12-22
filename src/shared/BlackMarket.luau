--!strict
-- Picks the discounted parts of the day.
local Grades = require("./Grades")
local PartPrices = require("./PartPrices")
local Parts = require("./Parts")
local Products = require("./Products")

local BlackMarket = {}

-- `normal` is what the part costs in the store, so the discount is always real.
export type Offer = { id: string, price: number, normal: number }

BlackMarket.DAY = 86400
BlackMarket.SCRAP_OFFERS = 5
BlackMarket.ROBUX_DEALS = 5
local HIGHEST_SCRAP_GRADE = 6
-- Percent off.
local DISCOUNTS = { 20, 25, 30, 35, 40 }

local jobs: { string } = {}
for job in Grades.parts do
	table.insert(jobs, job)
end
-- Every server has to count through them in the same order.
table.sort(jobs)

-- `roll` gives random numbers from 0 up to but not including 1. The same numbers always give the same offers.
function BlackMarket.stock(roll: () -> number): { Offer }
	local offers: { Offer } = {}
	local taken: { [string]: boolean } = {}
	while #offers < BlackMarket.SCRAP_OFFERS do
		local grade = 1 + math.floor(roll() * HIGHEST_SCRAP_GRADE)
		local first = Grades.names[grade] .. jobs[1 + math.floor(roll() * #jobs)]
		local designs = Parts.designs[first]
		local id = designs[1 + math.floor(roll() * #designs)]
		local discount = DISCOUNTS[1 + math.floor(roll() * #DISCOUNTS)]
		local normal = PartPrices.buy(id)
		if normal and not taken[first] then
			taken[first] = true
			table.insert(offers, { id = id, price = math.floor(normal * (100 - discount) / 100), normal = normal })
		end
	end
	return offers
end

-- Picks the Robux deals from all that exist, each part at most once. There are fewer if too few exist.
function BlackMarket.pickDeals(all: { Products.Deal }, roll: () -> number): { Products.Deal }
	local left = table.clone(all)
	local deals: { Products.Deal } = {}
	while #left > 0 and #deals < BlackMarket.ROBUX_DEALS do
		local deal = table.remove(left, 1 + math.floor(roll() * #left))
		if deal then
			table.insert(deals, deal)
		end
	end
	return deals
end

return BlackMarket
