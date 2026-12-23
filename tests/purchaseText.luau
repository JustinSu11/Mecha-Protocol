--!strict
-- Every Robux purchase is thanked for with its name. A purchase without a rarity gets the smallest show, which Justin
-- approved on 2026-12-21.
local Celebration = require("../src/shared/Celebration")
local Paint = require("../src/shared/Paint")
local Parts = require("../src/shared/Parts")
local Products = require("../src/shared/Products")
local PurchaseText = require("../src/shared/PurchaseText")

local function name(kind: Products.Kind, id: string, count: number?): string
	return PurchaseText.name({ kind = kind, id = id, count = count or 1 })
end
assert(name("Crate", "Kingpin") == "Kingpin Crate" and name("Crate", "Kingpin", 10) == "10 Kingpin Crates")
assert(name("Crate", "Rustbox", 3) == "3 Rustboxes", "a box needs its own plural")
assert(name("Part", "ExtinctionCannon") == Parts.list.ExtinctionCannon.name)
assert(name("Palette", Paint.packs[1].id) == `{Paint.packs[1].name} palette`)
assert(name("Banner", "Wreck") == "Wreck banner")
assert(name("Pack", "Welder") == "Welder's pack")
assert(name("Look", "Overgrown") == "Overgrown mech look")
assert(name("ServerBoost", "Scrap") == "2x Scrap for everyone here")
assert(name("Overtime", "") == "Overtime for 5 fights")
assert(name("Train", "Dance") == "The Getaway" and name("TrainRide", "") == "One ride with The Getaway")
assert(name("SeasonSkip", "", 10) == "10 season levels" and name("SeasonSkip", "") == "1 season level")
for _, product in Products.list do
	assert(PurchaseText.name(product) ~= "", "a product has no name")
end

-- The show gives away nothing about a crate that is still shut.
assert(PurchaseText.grade({ kind = "Part", id = "ExtinctionCannon", count = 1 }) == 10)
assert(PurchaseText.grade({ kind = "Crate", id = "Kingpin", count = 1 }) == nil)
assert(PurchaseText.grade({ kind = "ServerBoost", id = "XP", count = 1 }) == nil)
-- It starts after the landing, still builds up before the burst, and is shorter than a crate.
assert(Celebration.THANKS_FROM > Celebration.LAND and Celebration.THANKS_FROM < Celebration.BURST)
assert(Celebration.THANKS_END > Celebration.BURST and Celebration.THANKS_END < Celebration.ENDS)
print("purchaseText: ok")
