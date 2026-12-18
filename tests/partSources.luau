--!strict
local PartSources = require("../src/shared/PartSources")
local Parts = require("../src/shared/Parts")
local StarterKit = require("../src/shared/StarterKit")

-- Level 2 gives Bald Tires. Once it is reached, the shop is what is left.
assert(PartSources.describe("JunkWheel", 1) == "level 2 or 320 Scrap in the shop")
assert(PartSources.describe("JunkWheel", 2) == "320 Scrap in the shop")
for id, part in Parts.list do
	local text = PartSources.describe(id, 1)
	local sold = string.find(text, "Scrap", 1, true) ~= nil
	assert(sold == (part.grade <= 6), `{id} says "{text}"`)
end

-- Only the copies past what the player owns are missing.
assert(#PartSources.missing(StarterKit.build, StarterKit.owned, 1) == 0)
local oneLeg = table.clone(StarterKit.owned)
oneLeg.JunkLeg = 1
local lines = PartSources.missing(StarterKit.build, oneLeg, 99)
assert(#lines == 1 and lines[1] == "1 x Crane Leg: 320 Scrap in the shop", lines[1])
print("ok: levels, shop, crates and missing copies")
