-- The words on the loading screens (docs/DESIGN.md, "Loading screens"). Two old tips stayed up after the rules had
-- changed, so every number in a tip stands here with the rule it comes from: whoever changes the rule changes the tip.
local BuildRules = require("../src/shared/BuildRules")
local ArenaClose = require("../src/shared/ArenaClose")
local Contracts = require("../src/shared/Contracts")
local Damage = require("../src/shared/Damage")
local Energy = require("../src/shared/Energy")
local FriendBonus = require("../src/shared/FriendBonus")
local Fusing = require("../src/shared/Fusing")
local LoadingWords = require("../src/shared/LoadingWords")
local Maps = require("../src/shared/Maps")
local MechLayout = require("../src/shared/MechLayout")
local Rewards = require("../src/shared/Rewards")
local Spotting = require("../src/shared/Spotting")
local TryPart = require("../src/shared/TryPart")

local TIPS = { LoadingWords.BASICS, LoadingWords.FIGHT, LoadingWords.HANGAR }
local all: { string } = {}
for _, group in TIPS do
	table.move(group, 1, #group, #all + 1, all)
end

-- Numbers in tips, as the design doc has them. `now` is what the game uses, where it stands in one place.
local NUMBERS: { { words: string, design: number, now: number? } } = {
	{ words = "explodes when 25%", design = 25, now = Damage.EXPLODES_AT * 100 },
	{ words = "after 10 seconds without a hit", design = 10, now = Damage.SHIELD_WAIT },
	{ words = "tag for 15 seconds", design = 15, now = Spotting.LASTS },
	{ words = "last two minutes", design = 2, now = ArenaClose.BEGINS_AT / 60 },
	{ words = "after 30 seconds without a fight", design = 30, now = Rewards.lived(1000) },
	{ words = "take 2.5 seconds to lock", design = 2.5 },
	{ words = "nearby for 3 seconds", design = 3 },
	{ words = "within 200 studs", design = 200 },
	{ words = "fills up in 10 seconds", design = 10, now = Energy.REFILL },
	{ words = "400 parts", design = 400, now = BuildRules.MAX_PARTS },
	{ words = "330 studs", design = 330, now = MechLayout.MAX_SIZE },
	{ words = "Ten parts of one grade", design = 10, now = Fusing.COUNT },
	{ words = "Three contracts a day", design = 3, now = #Contracts.on(0) },
	{ words = "adds 10%", design = 10, now = FriendBonus.PER_FRIEND },
	{ words = "up to 30%", design = 30, now = FriendBonus.MOST },
	{ words = "for 60 seconds", design = 60, now = TryPart.SECONDS },
}
local text = table.concat(all, "\n")
local left = text
for _, each in NUMBERS do
	assert(string.find(text, each.words, 1, true), `No tip says "{each.words}" any more: take it out here too`)
	assert(each.now == nil or each.now == each.design, `The rule behind "{each.words}" changed: {each.now}`)
	local at, to = string.find(left, each.words, 1, true)
	if at and to then
		left = string.sub(left, 1, at - 1) .. string.sub(left, to + 1)
	end
end
assert(not string.find(left, "%d"), `A tip has a number that nothing checks: {string.match(left, "[^\n]*%d[^\n]*")}`)

-- Each is short enough to read and to fit on a phone, and stands there once.
local once: { [string]: boolean } = {}
local function check(lines: { string }, longest: number)
	for _, line in lines do
		assert(#line > 0 and #line <= longest, `Too long: {line}`)
		assert(not once[line], `Twice: {line}`)
		-- Rich text would read these as tags.
		assert(not string.find(line, "[<>&]"), line)
		once[line] = true
	end
end
for _, group in TIPS do
	check(group, 90)
end
assert(LoadingWords.LONGEST == 90)
for _, group in { LoadingWords.JOIN, LoadingWords.HOME, LoadingWords.ARENA } do
	check(group, LoadingWords.LONGEST_LINE)
end
-- Every arena has lines of its own, and nothing else has.
local count = 0
for _, map in Maps.list do
	local lines = LoadingWords.arena(map.id)
	assert(#lines >= 3 and lines ~= LoadingWords.ARENA, `{map.name} has no lines of its own`)
	check(lines, LoadingWords.LONGEST_LINE)
	count += 1
end
for _ in LoadingWords.MAPS do
	count -= 1
end
assert(count == 0, "Lines for an arena that doesn't exist")
assert(LoadingWords.arena(nil) == LoadingWords.ARENA and LoadingWords.arena("Nowhere") == LoadingWords.ARENA)

-- New players read the basics before a fight. Later the rest comes too, and no fight tips on the way to the hangar.
local function has(tips: { string }, line: string): boolean
	return table.find(tips, line) ~= nil
end
local basic, fight, hangar = LoadingWords.BASICS[1], LoadingWords.FIGHT[1], LoadingWords.HANGAR[1]
for _, level in { 1, 5 } do
	local tips = LoadingWords.tips("Match", level)
	assert(has(tips, basic) and not has(tips, fight) and not has(tips, hangar))
end
local later = LoadingWords.tips("Match", 6)
assert(has(later, basic) and has(later, fight) and not has(later, hangar))
assert(has(LoadingWords.tips("Hangar", 40), hangar) and not has(LoadingWords.tips("Hangar", 40), basic))
assert(not has(LoadingWords.tips("Hangar", 40), fight))
-- Right after joining nobody knows the level yet.
assert(has(LoadingWords.tips("Hangar"), hangar) and has(LoadingWords.tips("Hangar"), basic))
assert(#LoadingWords.HANGAR == 14, "tips() changed the list it was made from")

-- Nobody reads a line twice before they saw them all, and never the same one twice in a row.
local seed = 7
local function roll(): number
	seed = (seed * 16807) % 2147483647
	return seed / 2147483647
end
local seen: { [string]: boolean } = {}
local last = ""
for _ = 1, 20 do
	local round: { [string]: boolean } = {}
	for _ = 1, #later do
		local line = LoadingWords.pick(later, seen, roll(), last)
		assert(not round[line], `Twice in one round: {line}`)
		assert(line ~= last, `Twice in a row: {line}`)
		round[line], last = true, line
	end
end
-- Whatever was read elsewhere doesn't count against another list, and the ends of the roll work.
assert(LoadingWords.pick({ "a", "b" }, {}, 0) == "a" and LoadingWords.pick({ "a", "b" }, {}, 0.999999) == "b")
assert(LoadingWords.pick({ "a" }, { a = true }, 0.5, "a") == "a")

-- Long enough to read the longest tip: about 15 letters a second.
assert(LoadingWords.EVERY >= LoadingWords.LONGEST / 15)

print(`{#all} tips are true and fit, and all 8 arenas have their lines`)
