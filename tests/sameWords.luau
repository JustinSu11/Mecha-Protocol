-- What the screens say is what the game does, for texts that once said something else. Justin, 2027-01-01: "Any
-- inconsistencies in the game needs to be corrected".
local fs = require("@lune/fs")
local Achievements = require("../src/shared/Achievements")
local Clans = require("../src/shared/Clans")
local Crates = require("../src/shared/Crates")
local Levels = require("../src/shared/Levels")
local PartInfo = require("../src/shared/PartInfo")
local Parts = require("../src/shared/Parts")
local Titles = require("../src/shared/Titles")

-- The rule for a clan's name lists every sign that a name can have.
for sign, word in { ["-"] = "-", ["."] = ".", ["'"] = "'", ["7"] = "digits", ["x"] = "letters", [" "] = "spaces" } do
	assert(Clans.cleanName(`Iron{sign}Dogs`), `A clan's name can't have "{sign}"`)
	assert(string.find(Clans.NAME_RULE, word, 1, true), `The rule for names doesn't say "{word}"`)
end
assert(not Clans.cleanName("Iron_Dogs") and not Clans.cleanName("Iron!Dogs"), "A name has a sign the rule doesn't list")

-- Every 50th level gives a Doomsday Crate (docs/DESIGN.md, "Levels"), so the page that says where it comes from names it.
assert(Levels.crate(50) == "Doomsday" and Levels.crate(100) == "Doomsday" and Crates.list.Doomsday.price == nil)
local page, told = fs.readFile("src/client/CrateScreen.luau"), 0
for text in string.gmatch(page, 'This crate comes from [^"]+') do
	told += 1
	assert(string.find(text, "every 50th level", 1, true), `The crate page leaves out the levels: {text}`)
end
assert(told == 2, "The crate page doesn't say where a Doomsday Crate comes from")

-- An award and a season title never share a name, or a player can't tell which one a pilot has.
local awards: { [string]: boolean } = {}
for _, award in Achievements.list do
	awards[award.name] = true
end
for _, title in Titles.list do
	assert(not awards[title.name], `"{title.name}" is both an award and a title`)
end

-- A punching arm is a "Fist" on its card, as it is in a fight and on the stats page.
assert(PartInfo.short("JunkFist") == "Fist", `The card says {PartInfo.short("JunkFist")}`)

-- Ram plates are utility everywhere, as in crates, and the docs give a rod 29 health for each cell of 10 studs.
for id, job in Parts.jobs do
	assert(job ~= "RamPlate" or Parts.list[id].kind == "Utility", `{id} isn't utility`)
end
for id, cells in { JunkShortRod = 2, JunkRod = 3, JunkLongRod = 5, JunkRodElbow = 1, JunkRodHub = 1 } do
	assert(Parts.list[id].health == 29 * cells, `{id} has {Parts.list[id].health} health, not {29 * cells}`)
end

print("ok: names of clans, awards, titles and fists, where a Doomsday Crate comes from, ram plates and rods")
