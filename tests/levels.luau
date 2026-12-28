--!strict
-- Endless levels (Justin, 2026-12-24): a crate at every level, rarer every 10 levels, and a border and a title every
-- 10th level. The curve and the crates are in docs/DESIGN.md under "Levels".
local Borders = require("../src/shared/Borders")
local Grades = require("../src/shared/Grades")
local Levels = require("../src/shared/Levels")
local Titles = require("../src/shared/Titles")

-- Level 2 takes 200 XP and each level after it 50 more, until one takes 2,150 at level 41. All later ones take 2,150.
assert(Levels.xpFor(1) == 0 and Levels.xpFor(2) == 200 and Levels.xpFor(3) == 450 and Levels.xpFor(4) == 750)
for level = 2, 1000 do
	local cost = if level <= 41 then 200 + 50 * (level - 2) else 2150
	local reached = Levels.xpFor(level)
	assert(reached - Levels.xpFor(level - 1) == cost, `Level {level} takes the wrong XP`)
	assert(Levels.at(reached) == level and Levels.at(reached - 1) == level - 1, `Level {level} starts at the wrong XP`)
end
assert(Levels.xpFor(41) == 47000 and Levels.xpFor(1000) == 47000 + 959 * 2150)
assert(Levels.at(0) == 1 and Levels.at(199) == 1 and Levels.at(200) == 2 and Levels.at(449) == 2)
-- Levels never end, and even the most XP a save holds is answered at once.
assert(Levels.at(999999999) == 41 + (999999999 - 47000) // 2150)

-- Levels 2 to 10 give a Rustbox, 11 to 20 a Lockbox and from 21 a Warden Crate. Every 50th gives a Doomsday Crate.
for level, crate in
	{
		[2] = "Rustbox",
		[10] = "Rustbox",
		[11] = "Lockbox",
		[20] = "Lockbox",
		[21] = "Warden",
		[29] = "Warden",
		[30] = "Warden",
		[49] = "Warden",
		[50] = "Doomsday",
		[51] = "Warden",
		[60] = "Warden",
		[100] = "Doomsday",
		[1000] = "Doomsday",
		[1001] = "Warden",
	}
do
	assert(Levels.crate(level) == crate, `Level {level} gives a {Levels.crate(level)}`)
end

local function fresh(xp: number, level: number): Levels.Progress
	return { xp = xp, level = level, owned = {}, crates = {}, extras = {} }
end
local function count(crates: { [string]: number }): number
	local total = 0
	for _, have in crates do
		total += have
	end
	return total
end

local slow = fresh(0, 1)
Levels.claim(slow)
assert(slow.level == 1 and next(slow.crates) == nil and next(slow.extras) == nil, "Nothing to claim yet")
slow.xp = 200
Levels.claim(slow)
Levels.claim(slow)
assert(slow.level == 2 and slow.crates.Rustbox == 1 and count(slow.crates) == 1, "Claiming twice paid twice")
-- A new player's first match also gives them a gun, and no later level does.
assert(slow.owned.JunkMachineGun == 1 and count(slow.owned) == 1)
slow.xp = 47000
Levels.claim(slow)
assert(slow.level == 41 and count(slow.owned) == 1)

-- A save from before at level 41, the last one then, with far more XP: levels 42 to 60 are each paid once.
local old = fresh(47000 + 19 * 2150 + 100, 41)
Levels.claim(old)
assert(old.level == 60, `Level {old.level}`)
-- 50 is Doomsday, the other 18 Warden. What it had paid before is not paid again.
assert(old.crates.Doomsday == 1 and old.crates.Warden == 18 and count(old.crates) == 19)
Levels.claim(old)
assert(count(old.crates) == 19, "Claiming again paid again")
-- Titles of levels passed before there were titles arrive too.
for _, name in { "JunkyardDog", "Salvager", "StreetBrawler", "RiotStarter", "DrillSergeant", "SiegeBreaker" } do
	assert(old.extras[Titles.key(name)] == 1, `No title {name}`)
end
assert(old.extras[Titles.key("Warlord")] == nil, "Level 70's title before level 70")
-- Also without a single new level.
local done = fresh(47000, 41)
Levels.claim(done)
assert(next(done.crates) == nil and done.extras[Titles.key("RiotStarter")] == 1)
assert(done.extras[Titles.key("DrillSergeant")] == nil)

-- The twelve titles, and the level and the number each is stored as.
local names = {
	"Junkyard Dog",
	"Salvager",
	"Street Brawler",
	"Riot Starter",
	"Drill Sergeant",
	"Siege Breaker",
	"Warlord",
	"Colossus Rider",
	"Meltdown Survivor",
	"Extinction Proof",
	"Scrap God",
	"Walking Calamity",
}
for at, name in names do
	local title = assert(Titles.forLevel(at * 10), `Level {at * 10} gives no title`)
	assert(title.name == name and title.number == 15 + at, `{title.name} {title.number}`)
	assert(Titles.source(title.id) == `Reach level {at * 10}`)
end
assert(not Titles.forLevel(9) and not Titles.forLevel(15) and not Titles.forLevel(130))

-- The border: none below 10, a grade for every 10 levels up to 12 at 120, then a star for every 10 more.
assert(Borders.at(1) == nil and Borders.at(9) == nil)
for level, expected in
	{
		[10] = { 1, 0 },
		[19] = { 1, 0 },
		[20] = { 2, 0 },
		[119] = { 11, 0 },
		[120] = { 12, 0 },
		[129] = { 12, 0 },
		[130] = { 12, 1 },
		[500] = { 12, 38 },
	}
do
	local border = assert(Borders.at(level), `No border at level {level}`)
	assert(border.grade == expected[1] and border.stars == expected[2], `Level {level}: {border.grade}, {border.stars}`)
end
assert(#Grades.names == 12 and #Grades.colors == 12)

-- What a level gives, in words.
assert(Levels.describe(1) == "")
assert(Levels.describe(2) == "Rustbox, a Rivet Gun", Levels.describe(2))
assert(Levels.describe(14) == "Lockbox")
assert(Levels.describe(20) == "Lockbox, title Salvager and a new border")
assert(Levels.describe(30) == "Warden Crate, title Street Brawler and a new border")
assert(Levels.describe(150) == "Doomsday Crate, a new border star")

-- The first match always reaches level 2, also one that pays 50 XP or nothing. A good one keeps all it earned, and later
-- matches pay what they pay.
for _, earned in { 0, 50, 200, 300 } do
	local xp = Levels.matchXp(0, earned)
	assert(Levels.at(xp) == 2 and xp == math.max(earned, 200), `A first match of {earned} XP gave {xp}`)
end
assert(Levels.matchXp(200, 50) == 50 and Levels.matchXp(200, 0) == 0 and Levels.matchXp(5000, 120) == 120)
print("ok: XP for each level, a crate at each, titles, borders and their words")
