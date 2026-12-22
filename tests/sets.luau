--!strict
-- The named sets of docs/references/effects/sets.md: every part of grades 7 to 12 is in exactly one of 30 sets, five in each
-- grade and seven parts in each, less the armor plates and body blocks that left the sets, and a set has a way to move and a weapon.
local fs = require("@lune/fs")

local Parts = require("../src/shared/Parts")
local Sets = require("../src/shared/Sets")

local MOVES = { "Leg", "ReverseLeg", "QuadLeg", "SpiderLeg", "SkateLeg", "Wheel", "Track", "HoverPad" }
-- stylua: ignore
local WEAPONS = {
	"Cannon", "MachineGun", "Railgun", "Scattergun", "Launcher", "Mortar", "Flak", "Missile", "Seeker", "Drone", "RepairBeam",
	"Blade", "Fist", "Emp", "RamPlate",
}

-- One set of each grade lost its plate. A second spider leg takes the place in each.
-- stylua: ignore
local LOST_PLATE: { [string]: boolean } = {
	["Red Banner"] = true, ["Living Mountain"] = true, Earthquake = true, Reaper = true, Sunrise = true, ["Event Horizon"] = true,
}

-- One set of each grade lost its frame too, when body blocks became free. Nothing takes its place.
-- stylua: ignore
local LOST_BLOCK: { [string]: boolean } = {
	["Blood Throne"] = true, Titan = true, Faultline = true, Fossil = true, Seraph = true, ["Event Horizon"] = true,
}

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
	local parts = 7 - (if LOST_PLATE[set.name] then 1 else 0) - (if LOST_BLOCK[set.name] then 1 else 0)
	assert(#set.kinds == parts, `{set.name} doesn't have {parts} parts`)
	local moves, weapons = 0, 0
	for _, kind in set.kinds do
		moves += if table.find(MOVES, kind) then 1 else 0
		weapons += if table.find(WEAPONS, kind) then 1 else 0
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
assert(count == 198)
print("ok: 198 parts in 30 named sets, each with a way to move and a weapon")
