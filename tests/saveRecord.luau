--!strict
local BuildRules = require("../src/shared/BuildRules")
local MechLayout = require("../src/shared/MechLayout")
local SaveRecord = require("../src/shared/SaveRecord")
local StarterKit = require("../src/shared/StarterKit")
local serde = require("@lune/serde")

-- What a DataStore would hand back later.
local function stored(value: unknown): unknown
	return serde.decode("json", serde.encode("json", value))
end

local status, record = SaveRecord.open(nil, "A", 1000)
assert(status == "ok" and record, "A new player gets a save")
assert(#BuildRules.problems(record.save.builds[record.save.selected], record.save.owned) == 0)
-- Two mechs are free.
assert(#record.save.builds == 2 and record.save.selected == 1, "A new player doesn't start with two mechs")
for _, build in record.save.builds do
	assert(#BuildRules.problems(build, record.save.owned) == 0 and #MechLayout.problems(build) == 0)
end
record.save.owned.JunkLeg = 50
assert(StarterKit.owned.JunkLeg == 2, "One player's parts changed the starter kit")

-- A save from before the grid with the old starter mech: it opens as today's starter mech, with both legs, its paint
-- and its parts.
local oldStarter: BuildRules.Build = {
	{ id = "JunkCpu", paint = { 2, 0, 0 } },
	{ id = "JunkBeam", parent = 1, snap = 2, paint = { 3, 0, 0 } },
	{ id = "JunkLeg", parent = 2, snap = 1, paint = { 4, 0, 0 } },
	{ id = "JunkLeg", parent = 2, snap = 2, paint = { 5, 0, 0 } },
	{ id = "JunkFrame", parent = 1, snap = 1 },
	{ id = "JunkPlate", parent = 1, snap = 5 },
	{ id = "JunkPlate", parent = 1, snap = 6, finish = 2 },
	{ id = "JunkCannon", parent = 1, snap = 4, paint = { 6, 0, 0 } },
}
local oldOwned = { JunkCpu = 1, JunkBeam = 1, JunkLeg = 2, JunkFrame = 1, JunkPlate = 2, JunkCannon = 1 }
local _, before = SaveRecord.open(nil, "A", 1000)
local oldRecord = assert(before)
oldRecord.save.builds[1] = oldStarter
oldRecord.save.owned = oldOwned
oldRecord.lock = nil
local _, reopened = SaveRecord.open(stored(oldRecord), "A", 1000)
local oldMech = assert(reopened).save.builds[1]
local legs = 0
for _, placed in oldMech do
	legs += if placed.id == "JunkLeg" then 1 else 0
end
assert(legs == 2 and #oldMech == #StarterKit.build, `The old starter came back with {legs} legs and {#oldMech} parts`)
assert(#BuildRules.problems(oldMech, assert(reopened).save.owned) == 0, "The old starter breaks the build rules")
assert(#MechLayout.problems(oldMech) == 0, "The old starter can't stand")
for index, placed in oldMech do
	assert(placed.id == StarterKit.build[index].id, "The old starter isn't today's starter mech")
end
assert(oldMech[1].paint and oldMech[1].paint[1] == 2, "The frame in the CPU's place lost its paint")
assert(oldMech[2].paint and oldMech[2].paint[1] == 3, "The frames don't take the beam's paint")
assert(oldMech[9].paint and oldMech[9].paint[1] == 6, "The cannon lost its paint")
assert(oldMech[6].finish == 2, "The back plate lost its finish")
-- What left the game leaves the save, and the rest stays.
local kept = assert(reopened).save.owned
assert(not kept.JunkCpu and not kept.JunkBeam and kept.JunkLeg == 2 and kept.JunkCannon == 1)

-- It survives being stored, and only its own server may open or write it while the lock is fresh.
local raw = stored(record)
local again, copy = SaveRecord.open(raw, "A", 1100)
assert(again == "ok" and copy and copy.save.owned.JunkLeg == 50 and #copy.save.builds[1] == #StarterKit.build)
assert(copy.lock and copy.lock.time == 1100, "Opening refreshes the lock")
assert(SaveRecord.open(raw, "B", 1100) == "busy", "Two servers opened the same save")
assert(SaveRecord.open(raw, "B", 1301) == "ok", "A crashed server locked a player out for good")
assert(SaveRecord.isMine(raw, "A") and not SaveRecord.isMine(raw, "B") and not SaveRecord.isMine(nil, "A"))
assert(SaveRecord.open(stored({ save = record.save }), "B", 1100) == "ok", "A released save opens anywhere")

-- Scrap and XP are kept, and a save from before they existed still opens with everything else in it.
record.save.scrap, record.save.xp, record.save.level = 120, 240, 2
local _, rich = SaveRecord.open(stored(record), "A", 1000)
assert(rich and rich.save.scrap == 120 and rich.save.xp == 240 and rich.save.level == 2)
record.save.crates.Lockbox, record.save.drops.dry = 3, 12
local _, boxed = SaveRecord.open(stored(record), "A", 1000)
assert(boxed and boxed.save.crates.Lockbox == 3 and boxed.save.drops.dry == 12 and boxed.save.drops.fights == 0)
record.save.feats.RamKills, record.save.achieved.RamKills10 = 12, 1
local _, proud = SaveRecord.open(stored(record), "A", 1000)
assert(proud and proud.save.feats.RamKills == 12 and proud.save.achieved.RamKills10 == 1)
record.save.market = { day = 20000, bought = { RiotCannon = 1 } }
local _, shopper = SaveRecord.open(stored(record), "A", 1000)
assert(shopper and shopper.save.market.day == 20000 and shopper.save.market.bought.RiotCannon == 1)
record.save.paidWeek = 2970
local _, champion = SaveRecord.open(stored(record), "A", 1000)
assert(champion and champion.save.paidWeek == 2970, "A weekly reward could be paid twice")
record.save.deaths = 6
record.save.schemes = { { 4, 3, 7 }, { 0, 0, 1, 9 } }
local _, painter = SaveRecord.open(stored(record), "A", 1000)
assert(painter and #painter.save.schemes == 2 and table.concat(painter.save.schemes[1], " ") == "4 3 7 0")
assert(table.concat(painter.save.schemes[2], " ") == "0 0 1 9", "A scheme lost the color of its effects")
assert(painter.save.deaths == 6)
record.save.receipts, record.save.kingpinDry = { "first", "second" }, 17
local _, buyer = SaveRecord.open(stored(record), "A", 1000)
assert(buyer and table.concat(buyer.save.receipts, " ") == "first second", "A Robux purchase could be given twice")
assert(buyer.save.kingpinDry == 17)
-- The marked part is saved. Saves from before it have none, and anything that can't be marked is dropped, without
-- losing the rest of the save.
assert(buyer.save.kingpinMark == nil, "A save without a mark got one")
record.save.kingpinMark = "ForbiddenRailgun"
local _, hunter = SaveRecord.open(stored(record), "A", 1000)
assert(hunter and hunter.save.kingpinMark == "ForbiddenRailgun", "The marked part got lost")
for name, bad in { number = 7, ["a God part"] = "GodRailgun", ["no part"] = "Banana" } do
	local data = stored(record.save) :: { [string]: unknown }
	data.kingpinMark = bad
	local result, opened = SaveRecord.open({ save = data }, "A", 1000)
	assert(result == "ok" and opened and opened.save.kingpinMark == nil, `A mark that is {name} did harm`)
	assert(opened.save.kingpinDry == 17)
end
-- The part a player works toward is saved too, and is only a wish like the mark: a bad one is dropped.
assert(hunter.save.goal == nil and hunter.save.goalHad == nil, "A save without a goal got one")
record.save.goal, record.save.goalHad = "JunkCannon", 1
local _, saver = SaveRecord.open(stored(record), "A", 1000)
assert(saver and saver.save.goal == "JunkCannon" and saver.save.goalHad == 1, "The goal got lost")
for name, bad in { number = 7, ["a God part"] = "GodRailgun", ["no part"] = "Banana" } do
	local data = stored(record.save) :: { [string]: unknown }
	data.goal = bad
	local result, opened = SaveRecord.open({ save = data }, "A", 1000)
	assert(result == "ok" and opened and opened.save.goal == nil, `A goal that is {name} did harm`)
end
for name, bad in { text = "one", negative = -1 } do
	local data = stored(record.save) :: { [string]: unknown }
	data.goalHad = bad
	local result, opened = SaveRecord.open({ save = data }, "A", 1000)
	assert(result == "ok" and opened and opened.save.goal == "JunkCannon", `A count that is {name} did harm`)
	assert(opened.save.goalHad == opened.save.owned.JunkCannon)
end
record.save.goal, record.save.goalHad = nil, nil
local nineteen = stored(record.save) :: { [string]: unknown }
nineteen.version, nineteen.kingpinMark = 19, nil
local nineteenStatus, grown = SaveRecord.open({ save = nineteen }, "A", 1000)
assert(nineteenStatus == "ok" and grown and grown.save.version == 19 and grown.save.kingpinMark == nil)
record.save.daily = { day = 20441, progress = { Kills3 = 2 } }
local _, hired = SaveRecord.open(stored(record), "A", 1000)
assert(
	hired and hired.save.daily.day == 20441 and hired.save.daily.progress.Kills3 == 2,
	"A contract lost its progress"
)
assert(not hired.save.firstFightDone, "A new player has no first fight")
record.save.firstFightDone = true
local _, veteran = SaveRecord.open(stored(record), "A", 1000)
assert(veteran and veteran.save.firstFightDone, "The free Rustbox could be given twice")
-- User IDs are larger than any count in a save.
record.save.extras, record.save.gifting = { PaletteNeon = 1 }, { ["77"] = 10123456789 }
record.save.season = { number = 2, xp = 1300, skips = 3, passes = 1, free = 5, premium = 5 }
local _, seasoned = SaveRecord.open(stored(record), "A", 1000)
assert(seasoned and seasoned.save.extras.PaletteNeon == 1 and seasoned.save.gifting["77"] == 10123456789)
assert(seasoned.save.season.xp == 1300 and seasoned.save.season.passes == 1 and seasoned.save.season.premium == 5)
assert(#seasoned.save.emotes == 0, "Nobody has changed their wheel yet")
record.save.emotes = { "Wave", "SquadUp" }
local _, waver = SaveRecord.open(stored(record), "A", 1000)
assert(waver and table.concat(waver.save.emotes, " ") == "Wave SquadUp", "The order of the emote wheel got lost")
-- Settings came after version 19 too. A bad one is dropped, and the save still opens.
assert(next(waver.save.settings) == nil, "Nobody has changed a setting yet")
record.save.settings = { LookSpeed = 150, FewerFlashes = 1 }
local _, tuned = SaveRecord.open(stored(record), "A", 1000)
assert(tuned and tuned.save.settings.LookSpeed == 150 and tuned.save.settings.FewerFlashes == 1, "Settings got lost")
for name, bad in { text = "loud", number = 7, list = { LookSpeed = 1000 } } :: { [string]: unknown } do
	local data = stored(record.save) :: { [string]: unknown }
	data.settings = bad
	local result, opened = SaveRecord.open({ save = data }, "A", 1000)
	assert(result == "ok" and opened and next(opened.save.settings) == nil, `Settings that are a {name} did harm`)
end
-- So did the outfits. What is bad is dropped, and the save still opens.
assert(tuned.save.outfit == nil and #tuned.save.outfits == 0, "Nobody has put on an outfit yet")
record.save.outfit = "Hat:607702162;Skin:a3a2a5"
record.save.outfits = { "Shirt:123456789012345", "Torso:37754607:279" }
local _, dressed = SaveRecord.open(stored(record), "A", 1000)
assert(dressed and dressed.save.outfit == "Hat:607702162;Skin:a3a2a5", "What the pilot wears got lost")
assert(table.concat(dressed.save.outfits, " ") == "Shirt:123456789012345 Torso:37754607:279", "Saved outfits got lost")
for name, bad in { number = 7, text = "a hat", list = { "Hat:1" } } :: { [string]: unknown } do
	local data = stored(record.save) :: { [string]: unknown }
	data.outfit = bad
	local result, opened = SaveRecord.open({ save = data }, "A", 1000)
	assert(result == "ok" and opened and opened.save.outfit == nil, `An outfit that is a {name} did harm`)
	assert(#opened.save.outfits == 2 and opened.save.version == 19, `An outfit that is a {name} lost the saved ones`)
end
for name, bad in { number = 7, text = "Hat:1" } :: { [string]: unknown } do
	local data = stored(record.save) :: { [string]: unknown }
	data.outfits = bad
	local result, opened = SaveRecord.open({ save = data }, "A", 1000)
	assert(result == "ok" and opened and #opened.save.outfits == 0, `Saved outfits that are a {name} did harm`)
end
local junk = stored(record.save) :: { [string]: unknown }
junk.outfits = { "Hat:1", 7, "Banana:1", false, "Hat:2" } :: { unknown }
local junkStatus, cleaned = SaveRecord.open({ save = junk }, "A", 1000)
assert(junkStatus == "ok" and cleaned, "Junk among the saved outfits locked the save")
assert(table.concat(cleaned.save.outfits, " ") == "Hat:1 Hat:2", "The good outfits next to junk got lost")
assert(cleaned.save.version == 19, "Outfits are optional, so older servers must still open the save")
local old = stored(record.save) :: { [string]: unknown }
old.version, old.scrap, old.xp, old.level = 1, nil, nil, nil
old.crates, old.drops = nil, nil
old.feats, old.achieved, old.market, old.paidWeek = nil, nil, nil, nil
old.schemes, old.deaths, old.receipts, old.kingpinDry, old.daily = nil, nil, nil, nil, nil
old.firstFightDone, old.extras, old.season, old.gifting, old.emotes = nil, nil, nil, nil, nil
old.outfit, old.outfits = nil, nil
local oldStatus, upgraded = SaveRecord.open({ save = old }, "A", 1000)
assert(oldStatus == "ok" and upgraded and upgraded.save.version == 19 and upgraded.save.owned.JunkLeg == 50)
assert(upgraded.save.scrap == 0 and upgraded.save.xp == 0 and upgraded.save.level == 1)
assert(next(upgraded.save.crates) == nil and upgraded.save.drops.fights == 0)
assert(next(upgraded.save.feats) == nil and next(upgraded.save.achieved) == nil)
assert(upgraded.save.market.day == 0 and next(upgraded.save.market.bought) == nil)
assert(upgraded.save.paidWeek == 0 and #upgraded.save.schemes == 0 and upgraded.save.deaths == 0)
assert(#upgraded.save.receipts == 0 and upgraded.save.kingpinDry == 0)
assert(upgraded.save.daily.day == 0 and next(upgraded.save.daily.progress) == nil)
assert(upgraded.save.season.number == 0 and next(upgraded.save.gifting) == nil)
assert(#upgraded.save.emotes == 0, "An old save starts with the standard wheel")
assert(upgraded.save.outfit == nil and #upgraded.save.outfits == 0, "An old save starts without outfits")
assert(not upgraded.save.firstFightDone, "Someone who never fought still gets a first fight")

old.version, old.scrap, old.xp = 2, 120, 240
oldStatus, upgraded = SaveRecord.open({ save = old }, "A", 1000)
assert(oldStatus == "ok" and upgraded and upgraded.save.version == 19 and upgraded.save.scrap == 120)
assert(upgraded.save.xp == 240 and upgraded.save.level == 1, "XP from before levels still counts toward them")
assert(upgraded.save.firstFightDone, "Someone who fought before got a first fight")

-- Damaged saves are refused, never replaced with a new one.
local function broken(name: string, change: ({ [string]: unknown }) -> ())
	local data = stored(record.save) :: { [string]: unknown }
	change(data)
	local result, opened = SaveRecord.open({ save = data }, "A", 1000)
	assert(result == "broken" and opened == nil, `Opened a save with {name}`)
end
for name, value in { text = "hello", number = 5, empty = {} } do
	assert(SaveRecord.open(value, "A", 1000) == "broken", `Opened {name} as a save`)
end
broken("a newer version", function(data)
	data.version = 20
end)
broken("no emote order", function(data)
	data.emotes = nil
end)
broken("an emote that isn't a text", function(data)
	data.emotes = { 4 }
end)
broken("no extras", function(data)
	data.extras = nil
end)
broken("half of a season", function(data)
	data.season = { number = 1 }
end)
broken("a gift for nobody", function(data)
	data.gifting = { ["77"] = 0 }
end)
broken("no word on the first fight", function(data)
	data.firstFightDone = nil
end)
broken("no contracts", function(data)
	data.daily = nil
end)
broken("a contract day that isn't a number", function(data)
	data.daily = { day = "today", progress = {} }
end)
broken("no Kingpin counter", function(data)
	data.kingpinDry = nil
end)
broken("no receipts", function(data)
	data.receipts = nil
end)
broken("a receipt that isn't a text", function(data)
	data.receipts = { 12 }
end)
broken("no deaths", function(data)
	data.deaths = nil
end)
broken("no schemes", function(data)
	data.schemes = nil
end)
broken("a color that doesn't exist", function(data)
	data.schemes = { { 1, 2, 999 } }
end)
broken("no paid week", function(data)
	data.paidWeek = nil
end)
broken("negative Scrap", function(data)
	data.scrap = -1
end)
broken("no crates", function(data)
	data.crates = nil
end)
broken("half of the drops", function(data)
	data.drops = { fights = 1 }
end)
broken("no feats", function(data)
	data.feats = nil
end)
broken("a feat that isn't a number", function(data)
	data.feats = { Kills = "many" }
end)
broken("no market", function(data)
	data.market = nil
end)
broken("half of the market", function(data)
	data.market = { day = 5 }
end)
broken("no level", function(data)
	data.level = nil
end)
broken("level 0", function(data)
	data.level = 0
end)
broken("no XP", function(data)
	data.xp = nil
end)
broken("a negative count", function(data)
	data.owned = { JunkLeg = -1 }
end)
broken("a count that isn't a number", function(data)
	data.owned = { JunkLeg = "many" }
end)
broken("no builds", function(data)
	data.builds = {}
end)
broken("a missing selected build", function(data)
	data.selected = 7
end)
broken("a build that isn't one", function(data)
	data.builds = { { { id = 5 } } }
end)

-- Justin chose mechs of up to 33 cubes on 2026-12-24, and the game allows 12 until the map fits them. A version with the smaller
-- limit still opens a save with such a mech and keeps every part, or going back to it would lock its player out.
local huge: BuildRules.Build = { { id = "JunkCube", cell = { x = 0, y = 0, z = 0 }, face = 1, grid = BuildRules.GRID } }
for step = 1, 32 do
	for face, way in { [1] = { 0, 1, 0 }, [3] = { -1, 0, 0 }, [6] = { 0, 0, 1 } } do
		local cell = { x = way[1] * step, y = way[2] * step, z = way[3] * step }
		table.insert(huge, { id = "JunkCube", cell = cell, face = face })
	end
end
local _, large = SaveRecord.open(nil, "A", 1000)
assert(large).save.builds[1] = huge
local canOpen, opened = SaveRecord.open(stored(large), "A", 1000)
assert(canOpen == "ok", "A mech of 33 cubes makes the whole save unreadable")
assert(opened and #opened.save.builds[1] == #huge, "A mech of 33 cubes loses parts")

-- A save from before the second free mech: it gets a starter mech at the end, once, and the picked mech stays. Who
-- bought a slot then has three.
local function before(mechs: number, selected: number): { [string]: unknown }
	local _, made = SaveRecord.open(nil, "A", 1000)
	local save = assert(made).save
	local builds = {}
	for _ = 1, mechs do
		-- One part fewer, to tell it from the starter mech.
		local build = table.clone(StarterKit.build)
		table.remove(build)
		table.insert(builds, build)
	end
	save.builds, save.selected, save.extras = builds, selected, {}
	return stored(save) :: { [string]: unknown }
end
for had = 1, 3 do
	local _, first = SaveRecord.open({ save = before(had, had) }, "A", 1000)
	local save = assert(first).save
	assert(#save.builds == had + 1, `A player with {had} mechs has {#save.builds}`)
	assert(save.selected == had, "Another mech got picked")
	assert(#save.builds[had] == #StarterKit.build - 1, "Their own mech changed")
	assert(#save.builds[had + 1] == #StarterKit.build, "The new mech isn't the starter mech")
	-- Opening it again, after switching or deleting one, adds nothing.
	save.selected = 1
	local _, again = SaveRecord.open(stored(first), "A", 1000)
	assert(#assert(again).save.builds == had + 1, "The second mech was given twice")
	table.remove(save.builds)
	local _, fewer = SaveRecord.open(stored(first), "A", 1000)
	assert(#assert(fewer).save.builds == had, "A mech they no longer have came back")
end
-- Someone who sold their starter parts can still use the free mech.
local sold = before(1, 1)
sold.owned = {}
local _, poor = SaveRecord.open({ save = sold }, "A", 1000)
local given = assert(poor).save
assert(#BuildRules.problems(given.builds[2], given.owned) == 0, "The free mech misses parts")

-- BuildRules.read keeps only the known fields and refuses everything else.
local read = BuildRules.read({ { id = "JunkCpu", extra = true }, { id = "JunkLeg", parent = 1, snap = 2 } })
assert(read and #read == 2 and read[2].parent == 1 and (read[1] :: { [string]: unknown }).extra == nil)
local long = table.create(BuildRules.MAX_PARTS + 1, { id = "JunkCpu" })
local wrong: { unknown } =
	{ "text", { "text" }, { { id = "JunkCpu", parent = "1" } }, { [2] = { id = "JunkCpu" } }, long }
for _, bad in wrong do
	assert(BuildRules.read(bad) == nil, "Read a bad build")
end
print("ok: new saves, storing, locks between servers, damaged saves and reading builds")
