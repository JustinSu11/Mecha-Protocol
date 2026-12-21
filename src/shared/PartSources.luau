--!strict
-- Where a player can get the parts a copied build needs. The builder lists them.
local BuildRules = require("./BuildRules")
local Levels = require("./Levels")
local PartPrices = require("./PartPrices")
local Parts = require("./Parts")
local Products = require("./Products")

local PartSources = {}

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
	local used: { [string]: number } = {}
	for _, placed in build do
		used[placed.id] = (used[placed.id] or 0) + 1
	end
	local lines: { string } = {}
	for id, count in used do
		local short = count - BuildRules.have(owned, id)
		if short > 0 then
			table.insert(lines, `{short} x {Parts.list[id].name}: {PartSources.describe(id, level)}`)
		end
	end
	table.sort(lines)
	return lines
end

return PartSources
