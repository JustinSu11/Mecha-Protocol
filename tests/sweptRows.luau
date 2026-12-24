--!strict
-- Sweeping a row of parts along a row of cubes. A track is 14 studs wide and cubes are 10 apart, so a sweep that put one
-- on every cube left them running into each other. A sweep leaves such a spot out, and a single click still takes it.
local BuildEdit = require("../src/shared/BuildEdit")
local BuildRules = require("../src/shared/BuildRules")
local MechLayout = require("../src/shared/MechLayout")
local Parts = require("../src/shared/Parts")

local plenty: { [string]: number } = {}
local ids: { string } = {}
for id in Parts.list do
	plenty[id] = 1000
	table.insert(ids, id)
end
table.sort(ids)

local TOP, RIGHT, FRONT = 1, 4, 5
local CUBES = 8

local function row(axis: string): BuildRules.Build
	local build: BuildRules.Build = {}
	for at = 0, CUBES - 1 do
		local cell = { x = if axis == "x" then at else 0, y = 0, z = if axis == "z" then at else 0 }
		table.insert(build, { id = "JunkCube", cell = cell, face = TOP })
	end
	return build
end

-- How far a part reaches along one axis of the mech, from its size in the part list and the way it is turned.
local function extent(id: string, spot: MechLayout.Spot, axis: string): number
	local size = Parts.list[id].size
	return math.abs(MechLayout.component(spot.right, axis)) * size[1]
		+ math.abs(MechLayout.component(spot.up, axis)) * size[2]
		+ math.abs(MechLayout.component(spot.back, axis)) * size[3]
end

-- Whether any two parts of this kind are more than 2.5 studs inside each other, which is the most DESIGN allows a sweep.
local function overlapping(build: BuildRules.Build, id: string): boolean
	local spots = MechLayout.place(build)
	for one, first in build do
		for other = one + 1, #build do
			if first.id ~= id or build[other].id ~= id then
				continue
			end
			local isInside = true
			for _, axis in { "x", "y", "z" } do
				local apart = math.abs(
					MechLayout.component(spots[one].position, axis) - MechLayout.component(spots[other].position, axis)
				)
				local reach = (extent(id, spots[one], axis) + extent(id, spots[other], axis)) / 2
				isInside = isInside and apart < reach - 2.5
			end
			if isInside then
				return true
			end
		end
	end
	return false
end

-- The cube number `at` of the row. Adding a part puts the build in a new order.
local function cubeAt(build: BuildRules.Build, axis: string, at: number): number
	for index, placed in build do
		local cell = assert(placed.cell)
		if placed.id == "JunkCube" and cell.y == 0 and MechLayout.component(cell, axis) == at then
			return index
		end
	end
	error(`Cube {at} is gone`)
end

-- The crosshair goes along side `face` of the row, a stud at a time, with the button held. Like the builder, each place
-- it passes adds what fits there, unless the sweep leaves it out.
local function sweep(
	build: BuildRules.Build,
	id: string,
	axis: string,
	face: number,
	mirror: boolean?
): BuildRules.Build
	local out = MechLayout.faceOut(face)
	local first = math.huge
	for _, placed in build do
		first = math.min(first, MechLayout.component(assert(placed.cell), axis))
	end
	for along = 0.5, CUBES * MechLayout.CELL - 0.5 do
		local index = cubeAt(build, axis, first + math.floor(along / MechLayout.CELL))
		local spots = MechLayout.place(build)
		local middle = spots[index].position
		local point = MechLayout.with(
			{ x = middle.x + out.x * 5, y = middle.y + out.y * 5, z = middle.z + out.z * 5 },
			axis,
			first * MechLayout.CELL + along
		)
		local aim = assert(BuildEdit.aimAt(build, id, index, point, out))
		local steps = BuildEdit.plan(build, spots, id, aim, 0, mirror == true, plenty)
		local isFree = true
		for _, planned in steps do
			isFree = isFree and planned.blocked == nil
		end
		if isFree and not BuildEdit.crowded(build, spots, id, steps) then
			build = BuildEdit.commit(build, id, steps)
		end
	end
	return build
end

local function count(build: BuildRules.Build, id: string): number
	local total = 0
	for _, placed in build do
		total += if placed.id == id then 1 else 0
	end
	return total
end

local tried = 0
for _, id in ids do
	if MechLayout.holds(id) then
		continue
	end
	for _, way in { { "x", FRONT }, { "z", RIGHT } } do
		local axis, face = way[1] :: string, way[2] :: number
		-- Guns and the rest of what fits on any side go on top of the row, legs and wheels where they can.
		local on = if MechLayout.goesOn(id, TOP) then TOP else face
		if not MechLayout.goesOn(id, on) and not MechLayout.goesOn(id, 2) then
			continue
		end
		local built = sweep(row(axis), id, axis, on)
		assert(count(built, id) > 0, `A sweep of {id} along {axis} adds nothing`)
		assert(not overlapping(built, id), `A sweep of {id} along {axis} runs them into each other`)
	end
	tried += 1
end
assert(tried > 200, `Only {tried} parts were swept`)

-- A row of tracks under 80 studs of cubes: there is room for four side by side at the very least.
local tracks = sweep(row("x"), "JunkTrack", "x", FRONT)
assert(count(tracks, "JunkTrack") >= 4, `Only {count(tracks, "JunkTrack")} tracks under eight cubes`)

-- Guns and legs 12 studs wide go on every cube, so a swept row of them has no gaps.
for id, face in { JunkCannon = TOP, JunkLeg = FRONT } do
	local swept = count(sweep(row("x"), id, "x", face), id)
	assert(swept == CUBES, `Only {swept} of {id} on eight cubes`)
end

-- With the mirror on, the two sides don't run into each other either. The row lies across the middle.
local across: BuildRules.Build = {}
for _, placed in row("x") do
	local cell = assert(placed.cell)
	table.insert(across, { id = placed.id, cell = { x = cell.x - CUBES / 2, y = 0, z = 0 }, face = TOP })
end
local mirrored = sweep(across, "JunkTrack", "x", FRONT, true)
assert(count(mirrored, "JunkTrack") >= 2, "A mirrored sweep adds no tracks")
assert(not overlapping(mirrored, "JunkTrack"), "A mirrored sweep runs tracks into each other")

-- A single click still puts tracks side by side under neighbouring cubes, as players do today.
local clicked = row("x")
for index = 1, 2 do
	local spots = MechLayout.place(clicked)
	local cube = cubeAt(clicked, "x", index - 1)
	local middle = spots[cube].position
	local out = MechLayout.faceOut(FRONT)
	local point = { x = middle.x, y = middle.y, z = middle.z - 5 }
	local aim = assert(BuildEdit.aimAt(clicked, "JunkTrack", cube, point, out))
	local steps = BuildEdit.plan(clicked, spots, "JunkTrack", aim, 0, false, plenty)
	assert(not steps[1].blocked, "A click can't put two tracks side by side")
	clicked = BuildEdit.commit(clicked, "JunkTrack", steps)
end
assert(count(clicked, "JunkTrack") == 2, "A click can't put two tracks side by side")

-- Cubes are as wide as their cells, so a sweep still fills every one, also beside a gun that reaches over them.
local armed = sweep(row("x"), "JunkCannon", "x", TOP)
local walled = sweep(armed, "JunkCube", "x", FRONT)
assert(count(walled, "JunkCube") == 2 * CUBES, `A sweep of cubes left gaps, {count(walled, "JunkCube")} cubes`)

-- The builder's sweep asks before it adds.
local builder = require("@lune/fs").readFile("src/client/Builder.luau")
local held = assert(string.match(builder, "local function sweep%(%)(.-)\n\tend"), "The builder has no sweep")
assert(string.find(held, "BuildEdit.crowded(build, spots, id, steps)", 1, true), "The builder's sweep doesn't ask")

print("ok: a sweep leaves out spots where parts would run into each other")
