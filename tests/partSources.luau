--!strict
local BuildRules = require("../src/shared/BuildRules")
local PartSources = require("../src/shared/PartSources")
local Parts = require("../src/shared/Parts")
local Products = require("../src/shared/Products")
local StarterKit = require("../src/shared/StarterKit")

-- Levels give crates, not parts (Justin, 2026-12-24), so no part names a level.
assert(PartSources.describe("JunkWheel") == "640 Scrap in the shop")
for id, part in Parts.list do
	if BuildRules.FREE[id] then
		continue
	end
	local text = PartSources.describe(id)
	local sold = string.find(text, "Scrap", 1, true) ~= nil
	assert(sold == (part.grade <= 4), `{id} says "{text}"`)
end

-- Every part that costs Robux can be bought: one product each, and none for a part that Scrap buys or only crates give.
for id, part in Parts.list do
	if not BuildRules.FREE[id] then
		local offers = #Products.offers("Part", id)
		assert(offers == (if part.grade >= 5 and part.grade <= 10 then 1 else 0), `{id} has {offers} Robux products`)
	end
end

-- A part with a Robux product says so, and one without doesn't.
assert(not string.find(PartSources.describe("ForbiddenCannon"), "Robux", 1, true))
assert(PartSources.describe("ExtinctionCannon") == "crates or fusing or Robux in the shop")

-- Only the copies past what the player owns are missing.
assert(#PartSources.missing(StarterKit.build, StarterKit.owned) == 0)
local oneLeg = table.clone(StarterKit.owned)
oneLeg.JunkLeg = 1
local lines = PartSources.missing(StarterKit.build, oneLeg)
assert(#lines == 1 and lines[1] == "1 x Patchwork Leg: 640 Scrap in the shop", lines[1])
-- Justin asked for a button that gets each missing part: Scrap where it is sold, else Robux, else its best crate.
local function never(_: number): boolean
	return false
end
local cheap = PartSources.way("JunkWheel", never)
assert(cheap.kind == "Scrap" and cheap.price == 640)
-- Kingpin has 0.25% for a Forbidden part, and Contraband 0.1%.
local rare = PartSources.way("ForbiddenCannon", never)
assert(rare.kind == "Crate" and rare.crate == "Kingpin")
local extinction = Products.offers("Part", "ExtinctionCannon")[1].product
assert(PartSources.way("ExtinctionCannon", never).kind == "Crate", "a product without a price can't be bought")
local sold = PartSources.way("ExtinctionCannon", function(product)
	return product == extinction
end)
assert(sold.kind == "Robux" and sold.product == extinction)
local shorts = PartSources.short(StarterKit.build, oneLeg)
assert(#shorts == 1 and shorts[1].id == "JunkLeg" and shorts[1].count == 1)
-- A copied build only speaks of gray parts when some are missing.
assert(not string.find(PartSources.copied(StarterKit.build, StarterKit.owned), "gray"), "No part of it is missing")
assert(string.find(PartSources.copied(StarterKit.build, oneLeg), "gray parts"), "A missing leg shows gray")
print("ok: buttons, shop, crates and missing copies")
