--!strict
-- The packs Justin picked on 2026-12-22, with what the design doc says is in them and the savings it promises.
local Overtime = require("../src/shared/Overtime")
local Packs = require("../src/shared/Packs")
local Products = require("../src/shared/Products")
local Purchases = require("../src/shared/Purchases")
local SaveRecord = require("../src/shared/SaveRecord")
local Season = require("../src/shared/Season")

local DAY = 20000
local NOW = DAY * 86400
local function fresh(): SaveRecord.Save
	local _, record = SaveRecord.open(nil, "A", 1000)
	assert(record)
	return record.save
end
local function pack(id: string, isGift: boolean?): Products.Product
	return { kind = "Pack", id = id, count = 1, gift = isGift }
end

-- Welder's pack: 2 palettes, 1 finish, 1 mech slot and 2 Overtimes, once for each pilot.
local save = fresh()
local slots = #save.builds
assert(Purchases.isAllowed(save, pack("Welder"), NOW) and Purchases.add(save, "w", pack("Welder"), DAY))
local palettes, finishes = 0, 0
for key in save.extras do
	palettes += if string.sub(key, 1, 7) == "Palette" then 1 else 0
	finishes += if string.sub(key, 1, 6) == "Finish" then 1 else 0
end
assert(palettes == 2 and finishes == 1 and #save.builds == slots + 1 and Overtime.left(save.extras) == 10)
assert(not Purchases.isAllowed(save, pack("Welder"), NOW), "The welder's pack can be bought twice")
assert(Purchases.isAllowed(save, pack("Welder", true), NOW), "It can't be given to a friend")

-- Both looks, but not for someone who would pay for one of them twice.
save = fresh()
assert(Purchases.isAllowed(save, pack("Looks"), NOW) and Purchases.add(save, "l", pack("Looks"), DAY))
assert(save.extras.LookOvergrown and save.extras.LookBlueprint)
save = fresh()
Purchases.add(save, "one", { kind = "Look", id = "Overgrown", count = 1 }, DAY)
assert(not Purchases.isAllowed(save, pack("Looks"), NOW), "A player pays twice for a look")

-- The season packs only sell while a season runs and its premium track is ready.
local theme = Season.themes[1]
local start, ready = Season.START, theme.isReady
assert(not Purchases.isAllowed(fresh(), pack("WholeSeason"), NOW), "A season pack sells without a season")
Season.START, theme.isReady = DAY, true
save = fresh()
assert(Purchases.isAllowed(save, pack("SeasonStart"), NOW) and Purchases.add(save, "s", pack("SeasonStart"), DAY))
-- Everyone starts on level 2, so 10 more is 12, and the pass opens the premium row up to there.
assert(Season.level(save.season) == 12 and save.season.passes == 1 and save.season.premium == 12)
assert(not Purchases.isAllowed(save, pack("WholeSeason"), NOW), "Someone with the pass pays for it again")
save = fresh()
assert(Purchases.isAllowed(save, pack("WholeSeason"), NOW) and Purchases.add(save, "a", pack("WholeSeason"), DAY))
assert(Season.level(save.season) == 50 and save.season.premium == 50 and save.season.skips == 48)
assert(not Purchases.isAllowed(save, pack("SeasonStart"), NOW))
assert(not Purchases.isAllowed(fresh(), pack("WholeSeason", true), NOW), "Levels can be wasted on a friend")
-- Late in the season the rest is no bargain any more, so nobody can buy the whole season then.
save = fresh()
Purchases.add(save, "late", { kind = "SeasonSkip", id = "", count = 10 }, DAY)
assert(not Purchases.isAllowed(save, pack("WholeSeason"), NOW) and Purchases.isAllowed(save, pack("SeasonStart"), NOW))
Season.START, theme.isReady = start, ready

-- The savings on the cards, from the prices in the design doc.
local PRICES: { [string]: number } = {
	Palette1 = 25,
	Finish1 = 29,
	MechSlot1 = 79,
	Overtime1 = 49,
	Look1 = 799,
	SeasonPass1 = 480,
	SeasonSkip1 = 99,
	SeasonSkip10 = 799,
}
local function priceOf(kind: Products.Kind, _: string, count: number): number?
	return PRICES[`{kind}{count}`]
end
local function none(): boolean
	return false
end
local function saves(id: string, price: number, level: number): number?
	return Packs.saving(price, Packs.contents(id, level), none, priceOf)
end
assert(saves("Welder", 149, 2) == 42 and saves("SeasonStart", 1099, 2) == 14)
assert(saves("Looks", 1299, 2) == 19 and saves("WholeSeason", 3499, 2) == 22)
-- Every level it is still sold at really saves something.
for level = 0, 10 do
	assert(saves("WholeSeason", 3499, level), `The whole season saves nothing on level {level}`)
end
-- What a player already has doesn't count, and an unknown price shows no saving.
local contents = Packs.contents("Welder", 2)
assert(Packs.saving(149, contents, function(content)
	return content.kind == "Palette"
end, priceOf) == 28)
assert(Packs.saving(149, contents, none, function()
	return nil
end) == nil)
assert(Packs.saving(255, contents, none, priceOf) == nil, "A saving of nothing gets a sticker")

print("packs: ok")
