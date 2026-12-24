--!strict
-- Rotors and wings, which Justin decided on 2026-12-24 come into the game. The numbers are from the request, and the
-- weights of the other parts from the design doc: a frame 16, a heavy frame 112, a heavy cube 14, a cube 2, a cannon 25.
-- tests/mechDrive.luau flies them, and tests/movementSides.luau checks their sides.
local Archive = require("../src/shared/Archive")
local BuildRules = require("../src/shared/BuildRules")
local Crates = require("../src/shared/Crates")
local Grades = require("../src/shared/Grades")
local MechLayout = require("../src/shared/MechLayout")
local MechStats = require("../src/shared/MechStats")
local Parts = require("../src/shared/Parts")
local Sets = require("../src/shared/Sets")

local function near(a: number, b: number): boolean
	return math.abs(a - b) < 1e-6
end

local rotor, wing = Parts.list.JunkRotor, Parts.list.JunkWing
assert(rotor.kind == "Movement" and wing.kind == "Movement")
assert(rotor.power == 160 and rotor.health == 580 and rotor.weight == 20 and rotor.speed == 88 and rotor.carry == 150)
assert(wing.power == 100 and wing.health == 215 and wing.weight == 10 and wing.speed == 115 and wing.carry == 125)
assert(table.concat(rotor.size, " ") == "60 20 60" and table.concat(wing.size, " ") == "60 10 30")
assert(rotor.mount == "Bottom" and wing.mount == "Left", "A rotor joins with its bottom, a wing with its inner end")

-- All 12 grades, with a set from grade 7.
local SETS = {
	Rotor = { "Red Banner", "Titan", "Hurricane", "Fossil", "Sunrise", "Nightmare" },
	Wing = { "Night Raid", "Living Mountain", "Doomsday", "Ashfall", "Seraph", "Forbidden Knowledge" },
}
local names: { [string]: boolean } = {}
for _, part in Parts.list do
	local key = string.lower((string.gsub(part.name, "%s", "")))
	assert(not names[key], `Two parts are called {part.name}`)
	names[key] = true
end
for job, sets in SETS do
	for grade, gradeName in Grades.names do
		local id = gradeName .. job
		local part = assert(Parts.list[id], `There is no {id}`)
		assert(part.grade == grade and part.lifts and Parts.jobs[id] == job, id)
		if grade >= 7 then
			assert(Sets.of[id] and Sets.of[id].name == sets[grade - 6], `{id} is in the wrong set`)
		end
	end
end
-- They grow as other movement parts do: Battle Standard is the plain Warlord rotor, 30% over Junk in what it carries.
local warlord = Parts.list.WarlordRotor
assert(warlord.speed == 88 and warlord.carry and near(warlord.carry, 195) and warlord.power == 208)

-- Crates give them among the movement parts.
local main = Crates.chances(Crates.list.Rustbox, "Movement")
local found: { [string]: boolean } = {}
for _, chance in main do
	found[Parts.jobs[chance.id]] = true
end
assert(found.Rotor and found.Wing, "Crates give rotors and wings")

-- A frame, a cannon and these parts, wherever they sit. Only their stats count here.
local function mech(...: string): BuildRules.Build
	local build: BuildRules.Build = { { id = "JunkFrame" }, { id = "JunkCannon", parent = 1, snap = 4 } }
	for _, id in { ... } do
		table.insert(build, { id = id, parent = 1, snap = 1 })
	end
	return build
end

-- Lift is 20 for each unit they carry, divided by the weight: 16 + 25 + 20 + 10 + 112 = 183 under 275.
local both = MechStats.of(mech("JunkWing", "JunkRotor", "HeavyJunkFrame"))
assert(both.weight == 183 and near(both.fly, 20 * 275 / 183), `It weighs {both.weight} and lifts {both.fly}`)
-- 16 + 25 + 10 + 74 = 125, just what one wing carries.
local five = { "HeavyJunkCube", "HeavyJunkCube", "HeavyJunkCube", "HeavyJunkCube", "HeavyJunkCube" }
local cubes = { "JunkCube", "JunkCube" }
local just = MechStats.of(mech("JunkWing", five[1], five[2], five[3], five[4], five[5], cubes[1], cubes[2]))
assert(just.weight == 125 and near(just.fly, 20), `A mech as heavy as its wing carries lifts {just.fly}, not 20`)
assert(just.hoverGap == 8 and just.speed == 115 and just.airSpeed == 115)
-- Half as heavy rises at 40: 16 + 25 + 20 + 14 = 75.
local half = MechStats.of(mech("JunkRotor", "HeavyJunkCube"))
assert(half.weight == 75 and near(half.fly, 40) and half.hoverGap == 8 and half.jump == 0)
assert(half.speed == 88 and half.airSpeed == 88 and half.climb == 1)
-- Too heavy: it sits on the ground, and can't fly.
local over = MechStats.of(mech("JunkWing", "HeavyJunkFrame"))
assert(over.weight == 163 and over.fly < 20 and over.hoverGap == 0, "Too heavy a mech sits on the ground")
assert(near(over.airSpeed, 115 * (125 / 163) ^ 2), "It loses speed for too much weight")

-- The slowest of them counts in the air, also with hover pads, which carry it no higher than 8.
assert(MechStats.of(mech("JunkWing", "JunkRotor")).airSpeed == 88)
local padded = MechStats.of(mech("JunkHoverPad", "JunkRotor"))
assert(padded.hoverGap == 8 and padded.speed == 88 and padded.airSpeed == 88 and padded.jump == 0)

-- Wings glide if they lift at least half: 125 of 275 is less, 250 of 400 is more.
assert(MechStats.of(mech("JunkWing")).glides and not MechStats.of(mech("JunkRotor")).glides)
assert(not MechStats.of(mech("JunkRotor", "JunkWing")).glides)
assert(MechStats.of(mech("JunkRotor", "JunkWing", "JunkWing")).glides)

-- With legs, the legs do the ground: their speed, their carrying, their jump and their crouch.
local legs = MechStats.of(mech("JunkLeg", "JunkLeg"))
local winged = MechStats.of(mech("JunkLeg", "JunkLeg", "JunkWing", "JunkWing"))
assert(legs.airSpeed == 0 and winged.airSpeed == 115 and winged.speed == 60 and winged.carry == legs.carry)
assert(winged.hoverGap == 0 and winged.jump > 0 and winged.crouch and winged.glides)
assert(winged.weight == 111 and near(winged.fly, 20 * 250 / 111))
local burdened = MechStats.of(mech("JunkLeg", "JunkLeg", "JunkRotor", "HeavyJunkFrame", "HeavyJunkFrame"))
assert(burdened.weight == 335 and near(burdened.speed, 60 * (240 / 335) ^ 2), "A rotor doesn't help the legs walk")
local wheeled = MechStats.of(mech("JunkWheel", "JunkWheel", "JunkRotor"))
assert(wheeled.speed == 110 and wheeled.airSpeed == 88 and wheeled.steer == "car")
assert(MechStats.of(mech("JunkTrack", "JunkWing")).airSpeed == 115)
-- A thruster doesn't change the ground speed rule.
assert(MechStats.of(mech("JunkLeg", "JunkThruster")).airSpeed == 0)

-- Losing a wing in a fight: the other one carries 125 of 163, so it sinks.
local two = mech("JunkWing", "JunkWing", "HeavyJunkFrame")
assert(MechStats.of(two).fly >= 20 and MechStats.of(two, { true, true, true, false, true }).fly < 20)

-- A rotor on top and a wing on the side are each a way to move, wherever they sit.
local function built(id: string, x: number, y: number, face: number): BuildRules.Build
	return {
		{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 },
		{ id = "JunkCannon", parent = 1, cell = { x = -2, y = -1, z = 0 }, face = 3 },
		{ id = id, parent = 1, cell = { x = x, y = y, z = 0 }, face = face },
	}
end
for id, build in { JunkRotor = built("JunkRotor", 0, 1, 1), JunkWing = built("JunkWing", 1, 0, 4) } do
	build[1].grid = BuildRules.GRID
	assert(#MechLayout.tidy(build) == 3, `{id} doesn't fit`)
	assert(#MechLayout.problems(build) == 0, `{id}: {table.concat(MechLayout.problems(build), ", ")}`)
	assert(Archive.movesBy(build, id == "JunkRotor" and "Rotor" or "Wing"))
end
-- The server refuses them on a side where they don't go.
for id, build in { JunkRotor = built("JunkRotor", 1, 0, 4), JunkWing = built("JunkWing", 0, 1, 1) } do
	build[1].grid = BuildRules.GRID
	assert(#MechLayout.tidy(build) == 2, `{id} stayed where it can't go`)
	assert(#MechLayout.problems(build) > 0, `{id} passed where it can't go`)
end

-- Planes can be built: a body one cube wide and nine long, with a gun on top and wings on its sides.
local function plane(pairsAt: { number }, rotorsAt: { number }, long: number?): BuildRules.Build
	local build: BuildRules.Build = { { id = "JunkCube", cell = { x = 0, y = 0, z = 0 }, face = 1 } }
	for z = 1, (long or 9) - 1 do
		table.insert(build, { id = "JunkCube", parent = z, cell = { x = 0, y = 0, z = z }, face = 6 })
	end
	table.insert(build, { id = "JunkCannon", parent = 1, cell = { x = 0, y = 1, z = 0 }, face = 1 })
	for _, z in pairsAt do
		table.insert(build, { id = "JunkWing", parent = z + 1, cell = { x = 1, y = 0, z = z }, face = 4 })
		table.insert(build, { id = "JunkWing", parent = z + 1, cell = { x = -1, y = 0, z = z }, face = 3 })
	end
	for _, z in rotorsAt do
		table.insert(build, { id = "JunkRotor", parent = z + 1, cell = { x = 0, y = 1, z = z }, face = 1 })
	end
	build[1].grid = BuildRules.GRID
	return build
end
for name, build in { plane = plane({ 4 }, {}), triplane = plane({ 2, 5, 8 }, {}), rotors = plane({}, { 6, 12 }, 14) } do
	local wanted = #build
	assert(#MechLayout.tidy(build) == wanted, `The {name} lost parts`)
	assert(#MechLayout.problems(build) == 0, `The {name}: {table.concat(MechLayout.problems(build), ", ")}`)
	local stats = MechStats.of(build)
	assert(stats.fly >= 20 and stats.airSpeed > 0, `The {name} lifts {stats.fly}`)
	-- A wing on the left is in the same place as its twin, mirrored. Its block is upside down with its front ahead, which
	-- its model turns upright, see tests/partBlock.luau.
	local layout = MechLayout.place(build)
	for i, placed in build do
		if placed.id == "JunkWing" and assert(placed.cell).x > 0 then
			local right, left = layout[i], layout[i + 1]
			assert(math.abs(right.position.x + left.position.x - 10) < 1e-6, `The {name}'s wings aren't mirrored`)
			assert(right.position.y == left.position.y and right.position.z == left.position.z, `The {name}: askew`)
			assert(right.up.y == 1 and right.back.z == 1 and left.up.y == -1 and left.back.z == 1, `The {name}: turned`)
		end
	end
end

print("ok: rotors and wings in 12 grades, their lift, speeds, sides and sets")
