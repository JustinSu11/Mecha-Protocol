--!strict
-- The named sets of docs/references/effects/sets.md: every part of grades 7 to 12 is in exactly one of 30 sets, five in each
-- grade and seven parts in each, less the parts that left the game, plus the cloaks and the rotor or wing that joined six
-- of them on 2026-12-24, and a set has a way to move and a weapon.
local fs = require("@lune/fs")

local Designs = require("../src/shared/Designs")
local Parts = require("../src/shared/Parts")
local Sets = require("../src/shared/Sets")

local MOVES = {
	"Leg",
	"ReverseLeg",
	"QuadLeg",
	"SpiderLeg",
	"ArchSpiderLeg",
	"SkateLeg",
	"Wheel",
	"Track",
	"Rotor",
	"Wing",
}
-- stylua: ignore
local WEAPONS = {
	"Cannon", "MachineGun", "Railgun", "Scattergun", "Launcher", "Mortar", "Flak", "Missile", "Seeker", "Drone", "RepairBeam",
	"Blade", "Fist", "Emp", "RamPlate",
}

-- The sets that gained a cloaking part, which came on 2026-12-24.
local CLOAKS: { [string]: number } = {
	["Night Raid"] = 1,
	Glacier = 1,
	Firestorm = 1,
	Reaper = 1,
	Sunrise = 1,
	["Forbidden Knowledge"] = 1,
}

-- How many parts a set lost on 2026-12-22, when body blocks became free and CPUs, beams, hinges, ball joints, arms and tails left the
-- game. Nothing takes their place.
-- Hover pads left the game on 2026-12-24, one from each of these sets.
local PADS = { "Red Banner", "Thunderhead", "Hurricane", "Ashfall", "Heaven's Gate", "Event Horizon" }
-- stylua: ignore
local LOST: { [string]: number } = {
	["Elephant Guard"] = 1, ["Red Banner"] = 1, ["Blood Throne"] = 3, Beastmaster = 2, Titan = 5, Glacier = 2, Faultline = 4, Earthquake = 1,
	Doomsday = 2, ["Ice Age"] = 1, Meteor = 2, Fossil = 2, Reaper = 2, ["Heaven's Gate"] = 2, Seraph = 2, Sunrise = 2,
	Pilgrim = 1, Nightmare = 1, ["World's End"] = 1, ["Zero Hour"] = 1, ["Forbidden Knowledge"] = 2, ["Event Horizon"] = 2,
}

-- The sets that rotors and wings joined, as Justin's request for them put it.
local ROTORS = { "Red Banner", "Titan", "Hurricane", "Fossil", "Sunrise", "Nightmare" }
local WINGS = { "Night Raid", "Living Mountain", "Doomsday", "Ashfall", "Seraph", "Forbidden Knowledge" }

local perGrade: { [number]: number } = {}
local names: { [string]: boolean } = {}
local rows: { [string]: string } = {}
for line in string.gmatch(fs.readFile("docs/references/effects/sets.md"), "[^\r\n]+") do
	local name, parts = string.match(line, "^| ([^|]+) | [^|]+ | ([^|]+) |$")
	if name and parts then
		rows[name] = `, {parts},`
	end
end
for _, set in Sets.list do
	assert(not names[set.name], `Two sets are called {set.name}`)
	names[set.name] = true
	perGrade[set.grade] = (perGrade[set.grade] or 0) + 1
	local rotor, wing = table.find(ROTORS, set.name) ~= nil, table.find(WINGS, set.name) ~= nil
	assert((table.find(set.kinds, "Rotor") ~= nil) == rotor, `{set.name} and rotors`)
	assert((table.find(set.kinds, "Wing") ~= nil) == wing, `{set.name} and wings`)
	local pad = table.find(PADS, set.name) ~= nil
	local parts = 7
		- (LOST[set.name] or 0)
		- (if pad then 1 else 0)
		+ (if rotor or wing then 1 else 0)
		+ (CLOAKS[set.name] or 0)
	assert(#set.kinds == parts, `{set.name} doesn't have {parts} parts`)
	local moves, weapons = 0, 0
	for _, kind in set.kinds do
		moves += if table.find(MOVES, kind) then 1 else 0
		weapons += if table.find(WEAPONS, kind) then 1 else 0
	end
	-- Thunderhead's only way to move was its pad. Its other one is the second design of a spider leg.
	if set.name == "Thunderhead" then
		assert(moves == 0 and Designs.list.ColossusSpiderLeg[1].set == set.name, "Thunderhead's spider leg")
		moves += 1
	end
	assert(moves > 0 and weapons > 0, `{set.name} needs a way to move and a weapon`)
	assert(rows[set.name], `{set.name} is missing in docs/references/effects/sets.md`)
end
for grade = 7, 12 do
	assert(perGrade[grade] == 5, `Grade {grade} needs five sets`)
end

local count = 0
for id, part in Parts.list do
	-- The other designs of a part are in tests/designs.luau.
	if Parts.first[id] ~= id then
		continue
	end
	local inSets = 0
	for _, set in Sets.list do
		inSets += if set.grade == part.grade and table.find(set.kinds, Parts.jobs[id]) then 1 else 0
	end
	assert(inSets == (if part.grade >= 7 then 1 else 0), `{id} is in {inSets} sets`)
	if part.grade >= 7 then
		count += 1
		local set = Sets.of[id]
		assert(
			string.find(rows[set.name], `, {part.name},`, 1, true),
			`{part.name} is missing in the row of {set.name}`
		)
	end
end
assert(count == 180)
print("ok: 180 parts in 30 named sets, each with a way to move and a weapon")
