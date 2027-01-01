-- What the screens say is what the game does, for texts that once said something else. Justin, 2027-01-01: "Any
-- inconsistencies in the game needs to be corrected".
local fs = require("@lune/fs")
local Clans = require("../src/shared/Clans")
local Crates = require("../src/shared/Crates")
local Levels = require("../src/shared/Levels")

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

print("ok: names of clans, where a Doomsday Crate comes from")
