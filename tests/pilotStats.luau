--!strict
-- The numbers come from the design of the Stats screen and from sums done by hand.
local Achievements = require("../src/shared/Achievements")
local PilotStats = require("../src/shared/PilotStats")
local SaveRecord = require("../src/shared/SaveRecord")
local serde = require("@lune/serde")

local _, record = SaveRecord.open(nil, "A", 1000)
local save = assert(record).save

-- A pilot who never fought: zeros everywhere, and no division by zero.
local new = PilotStats.of(save)
assert(new.level == 1 and new.fights == 0 and new.kills == 0 and new.deaths == 0 and new.damage == 0)
assert(PilotStats.winRate(new) == 0, "Someone without a fight has no win rate")
assert(PilotStats.ratio(new) == "0.0" and PilotStats.perFight(new, new.damage) == 0)

-- Two matches: a win with a gun kill on a giant and a ram, then a loss with one of each other kind.
Achievements.count(save.feats, {
	power = 1000,
	damage = 5000,
	won = true,
	kills = { { targetPower = 2000, means = "Shot" }, { targetPower = 900, means = "Ram" } },
})
Achievements.count(save.feats, {
	power = 1000,
	damage = 2000,
	won = false,
	kills = { { targetPower = 900, means = "Blade" }, { targetPower = 900, means = "Punch" } },
})
save.deaths = 1
save.level = 7
local sheet = PilotStats.of(save)
assert(sheet.level == 7 and sheet.fights == 2 and sheet.wins == 1 and sheet.kills == 4 and sheet.deaths == 1)
assert(sheet.guns == 1 and sheet.rams == 1 and sheet.blades == 1 and sheet.fists == 1 and sheet.giants == 1)
assert(sheet.guns + sheet.rams + sheet.blades + sheet.fists == sheet.kills, "The ways don't add up to the total")
assert(sheet.damage == 7000 and PilotStats.perFight(sheet, sheet.damage) == 3500)
assert(PilotStats.winRate(sheet) == 50 and PilotStats.ratio(sheet) == "4.0")

-- The design's sample pilot: 48 wins in 203 fights is 24%, and 612 destroyed over 155 deaths is 3.9.
local sample = table.clone(sheet)
sample.fights, sample.wins, sample.kills, sample.deaths = 203, 48, 612, 155
assert(PilotStats.winRate(sample) == 24 and PilotStats.ratio(sample) == "3.9")

assert(PilotStats.short(0) == "0" and PilotStats.short(950) == "950" and PilotStats.short(9075) == "9,075")
assert(PilotStats.short(18400) == "18.4K" and PilotStats.short(1842300) == "1.84M")
assert(PilotStats.short(999999) == "999.9K", "Not a million yet")

-- The list: level, then mechs destroyed, then name.
local function line(name: string, level: number, kills: number): PilotStats.Line
	local own = table.clone(sheet)
	own.level, own.kills = level, kills
	return { id = 1, name = name, sheet = own, power = 100 }
end
local lines = { line("d", 2, 9), line("c", 5, 1), line("b", 5, 3), line("a", 5, 1) }
PilotStats.sort(lines)
local order = ""
for _, item in lines do
	order ..= item.name
end
assert(order == "bacd", order)

-- Looking at the save of a pilot who plays elsewhere works while that server holds it, and changes nothing.
local stored = serde.decode("json", serde.encode("json", { save = save, lock = { server = "B", time = 1000 } }))
local seen = assert(SaveRecord.peek(stored), "A save another server holds can still be looked at")
assert(PilotStats.of(seen).kills == 4)
assert(SaveRecord.isMine(stored, "B"), "Looking took the save away from the server that holds it")
assert(SaveRecord.peek(nil) == nil and SaveRecord.peek({ save = "junk" }) == nil, "Someone who never played")

-- The part list: one line for each part with its count, the highest grade first, then by name.
local Parts = require("../src/shared/Parts")
local ids: { [number]: { string } } = {}
for id, part in Parts.list do
	ids[part.grade] = ids[part.grade] or {}
	table.insert(ids[part.grade], id)
end
local function placed(id: string)
	return { id = id, x = 0, y = 0, z = 0 } :: any
end
local low1, low2, high = ids[1][1], ids[1][2], ids[5][1]
local listed = PilotStats.parts({ placed(low1), placed(high), placed(low2), placed(low1) })
assert(#listed == 3, "One line for each part")
assert(listed[1].name == Parts.list[high].name and listed[1].grade == 5 and listed[1].count == 1)
assert(listed[2].name < listed[3].name and listed[2].grade == 1 and listed[3].grade == 1)
assert(listed[2].count + listed[3].count == 3)
assert(#PilotStats.parts({}) == 0)

print("Pilot stats are right")

-- One fight is "1 fight", not "1 fights".
do
	local one = {
		level = 1,
		fights = 1,
		wins = 1,
		kills = 0,
		guns = 0,
		rams = 0,
		blades = 0,
		fists = 0,
		giants = 0,
		deaths = 0,
		damage = 0,
	}
	assert(PilotStats.winText(one) == "100% of 1 fight")
	local many = table.clone(one)
	many.fights, many.wins = 2000, 1000
	assert(PilotStats.winText(many) == "50% of 2,000 fights")
end
