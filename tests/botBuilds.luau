--!strict
local BotBuilds = require("../src/server/BotBuilds")
local ReadyBuilds = require("../src/shared/ReadyBuilds")
local Brackets = require("../src/shared/Brackets")
local BuildRules = require("../src/shared/BuildRules")
local MechLayout = require("../src/shared/MechLayout")
local MechStats = require("../src/shared/MechStats")
local Paint = require("../src/shared/Paint")
local Parts = require("../src/shared/Parts")

local plenty: { [string]: number } = {}
for id, part in Parts.list do
	-- Only what a new player can own.
	plenty[id] = if part.grade == 1 then 100 else 0
end

local wrong: { string } = {}
local builds = table.clone(BotBuilds.list)
for _, build in BotBuilds.strong do
	table.insert(builds, build)
end
for _, ready in ReadyBuilds.list do
	table.insert(builds, ready.build)
end
for number, build in builds do
	local function report(text: string)
		table.insert(wrong, `Build {number}: {text}`)
	end
	local problems = BuildRules.problems(build, plenty)
	for _, problem in problems do
		report(problem)
	end
	if #problems > 0 then
		continue
	end
	for _, problem in MechLayout.problems(build) do
		report(problem)
	end
	-- Bots are built on the grid, like players' mechs, and every part has cells of its own.
	if not BuildRules.onGrid(build) then
		report("it isn't on the grid")
	end
	local _, dropped = MechLayout.tidy(build)
	if dropped > 0 then
		report(`{dropped} parts share a cell or hang from nothing`)
	end
	local spots = MechLayout.place(build)
	for index, placed in build do
		local part = Parts.list[placed.id]
		-- The front of a mech is at minus z.
		if part.kind == "Weapon" and spots[index].back.z < 0.99 then
			report(`part {index}, {placed.id}, doesn't face forward`)
		end
	end
	if MechLayout.hanging(build, spots) then
		report("some of its legs or wheels hang in the air")
	end
	if Brackets.of(BuildRules.power(build)) ~= "Rookie" then
		report("it is too strong for Rookie")
	end
	local stats = MechStats.of(build)
	if stats.weight > stats.carry then
		report(`it weighs {stats.weight}, but only carries {stats.carry}`)
	end
	if math.abs(stats.spin) > 0 then
		report("it spins")
	end
end
assert(#wrong == 0, table.concat(wrong, "\n"))
assert(#BotBuilds.list >= 10)

-- Some bots fly, so flak has something to shoot at. A flyer is a build a new player could own, with something to move on
-- and guns that fire from the air. Its thrusters push up with nothing under them, it flies at 30 studs a second or more, and it still
-- flies, at 20 or more, after it loses any one of them.
local flyers = 0
for number, build in BotBuilds.list do
	local stats = MechStats.of(build)
	if stats.fly <= 0 then
		continue
	end
	flyers += 1
	local name = `Flying build {number}`
	assert(stats.fly >= 30, `{name} only flies at {stats.fly}`)
	local spots = MechLayout.place(build)
	local low = MechLayout.bounds(build, spots)
	local legs, guns = 0, 0
	for index, placed in build do
		local part = Parts.list[placed.id]
		assert(
			placed.id ~= "JunkFlak" and placed.id ~= "JunkMortar",
			`{name} has a gun that only fires from the ground`
		)
		legs += if part.kind == "Movement" then 1 else 0
		guns += if part.kind == "Weapon" then 1 else 0
		local at = spots[index].position
		-- A part off the middle has its mirror image on the other side.
		local mirrored = false
		for other, twin in build do
			local there = spots[other].position
			mirrored = mirrored
				or twin.id == placed.id
					and math.abs(there.x + at.x) < 0.01
					and math.abs(there.y - at.y) < 0.01
					and math.abs(there.z - at.z) < 0.01
		end
		assert(mirrored or math.abs(at.x) < 0.01, `{name}: part {index} has no mirror image`)
		if part.thrust or part.lifts then
			local attached = table.create(#build, true)
			attached[index] = false
			local left = MechStats.of(build, attached).fly
			assert(left >= 20, `{name} flies at {left} without part {index}, a {placed.id}`)
		end
		if part.thrust then
			assert(spots[index].back.y < -0.99, `{name}: thruster {index} doesn't push up`)
			-- The flame comes out of the back, here straight down.
			for other in build do
				if other ~= index then
					local from, to = MechLayout.bounds({ build[other] }, { spots[other] })
					local under = from.x < at.x and to.x > at.x and from.z < at.z and to.z > at.z
					assert(not (under and to.y <= at.y), `{name}: part {other} is in the flame of thruster {index}`)
				end
			end
		end
	end
	assert(legs > 0 and guns > 0 and low.y < 0, `{name} needs legs and guns`)
end
-- One on thrusters and one under rotors.
assert(flyers == 2, `{flyers} builds fly`)

for _, coat in BotBuilds.COATS do
	assert(Paint.read(coat), "A coat isn't valid paint")
	for _, color in coat do
		local from = Paint.palette[color]
		assert(not from.level and not from.achievement, `A new player doesn't have {from.name}`)
	end
end
local painted = BotBuilds.painted(BotBuilds.list[1], BotBuilds.COATS[2])
assert(#painted == #BotBuilds.list[1] and painted[3].paint == BotBuilds.COATS[2])
assert(BotBuilds.list[1][3].paint == nil, "Painting a bot changed the saved build")
print("ok: bot mechs that are valid, solid, face forward and fit the Rookie bracket, and some that fly")
