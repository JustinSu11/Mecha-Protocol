--!strict
-- Where a player can get the parts a copied build needs. The builder lists them.
local BuildRules = require("./BuildRules")
local Crates = require("./Crates")
local Levels = require("./Levels")
local PartPrices = require("./PartPrices")
local Parts = require("./Parts")
local Products = require("./Products")

local PartSources = {}

-- A kind of part a build has more of than the player owns, and how many are missing.
export type Short = { id: string, count: number }
-- The quickest way to get a part: Scrap, the Robux product of one, or the crate with the best chance of its grade.
export type Way =
	{ kind: "Scrap", price: number }
	| { kind: "Robux", product: number }
	| { kind: "Crate", crate: string }

-- `Robux` only counts when `isSold` says that its product has a price right now.
function PartSources.way(id: string, isSold: (product: number) -> boolean): Way
	local price = PartPrices.buy(id)
	if price then
		return { kind = "Scrap", price = price }
	end
	local offer = Products.offers("Part", id)[1]
	if offer and isSold(offer.product) then
		return { kind = "Robux", product = offer.product }
	end
	local grade = Parts.list[id].grade
	local best, chance = "", 0
	for crate, about in Crates.list do
		local odds = about.odds[grade] or 0
		if odds > chance then
			best, chance = crate, odds
		end
	end
	return { kind = "Crate", crate = best }
end

-- Every kind of part the player has too few of for a build, the best grade first.
function PartSources.short(build: BuildRules.Build, owned: { [string]: number }): { Short }
	local used: { [string]: number } = {}
	for _, placed in build do
		used[placed.id] = (used[placed.id] or 0) + 1
	end
	local shorts: { Short } = {}
	for id, count in used do
		local missing = count - BuildRules.have(owned, id)
		if missing > 0 then
			table.insert(shorts, { id = id, count = missing })
		end
	end
	table.sort(shorts, function(a: Short, b: Short)
		local first, second = Parts.list[a.id].grade, Parts.list[b.id].grade
		return if first == second then a.id < b.id else first > second
	end)
	return shorts
end

-- The ways to get a part, such as "level 4 or 320 Scrap in the shop". `level` is the player's level.
function PartSources.describe(id: string, level: number): string
	local ways: { string } = {}
	for later = level + 1, Levels.HIGHEST do
		local reward = Levels.reward(later)
		if reward and reward.id == id then
			table.insert(ways, `level {later}`)
			break
		end
	end
	local price = PartPrices.buy(id)
	table.insert(ways, if price then `{price} Scrap in the shop` else "crates or fusing")
	if #Products.offers("Part", id) > 0 then
		table.insert(ways, "Robux in the shop")
	end
	return table.concat(ways, " or ")
end

-- One line for each kind of part the player has too few of, such as "2 x Bald Tire: 320 Scrap in the shop".
function PartSources.missing(build: BuildRules.Build, owned: { [string]: number }, level: number): { string }
	local lines: { string } = {}
	for _, short in PartSources.short(build, owned) do
		table.insert(lines, `{short.count} x {Parts.list[short.id].name}: {PartSources.describe(short.id, level)}`)
	end
	table.sort(lines)
	return lines
end

-- What the builder says about a build that was just copied. Only parts the player is missing are gray.
function PartSources.copied(build: BuildRules.Build, owned: { [string]: number }): string
	local first = if #PartSources.short(build, owned) > 0
		then "Get the gray parts from the list or remove them, then save."
		else "Copied. Save it to keep it."
	return `{first} Colors you don't have are left off. Exit to keep your old build.`
end

return PartSources
