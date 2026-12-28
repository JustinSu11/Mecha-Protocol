--!strict
-- A part ends up centered on the block a player points at (Justin, 2026-12-24): "If I have 5 blocks in an upside down T and
-- I want the track in centered under that T", clicking the middle block at the bottom has to do it. He chose the exact
-- center, with half steps, over whole blocks. No saved mech moves.
local Archive = require("../src/shared/Archive")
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

local function cell(x: number, y: number, z: number): MechLayout.Cell
	return { x = x, y = y, z = z }
end

local function near(a: number, b: number): boolean
	return math.abs(a - b) < 1e-6
end

local TOP, UNDER, RIGHT, FRONT = 1, 2, 4, 5
local AXES = { "x", "y", "z" }

local function isArm(id: string): boolean
	local gun = Parts.list[id].gun
	return gun ~= nil and gun.punch == true
end

-- What the builder does when a player points at `point` on block `index`.
local function pointAt(
	build: BuildRules.Build,
	id: string,
	index: number,
	face: number,
	point: MechLayout.Vec,
	turns: number?,
	mirror: boolean?,
	line: number?
): { BuildEdit.Step }
	local aim = assert(BuildEdit.targetAt(build, index, point, MechLayout.faceOut(face)))
	return BuildEdit.plan(build, MechLayout.place(build), id, aim, turns or 0, mirror == true, plenty, line)
end

-- The middle of a side of block `index`, moved over it by up to `off` studs each way.
local function onSide(build: BuildRules.Build, index: number, face: number, off: number?): MechLayout.Vec
	local size = Parts.list[build[index].id].size[1] / 2
	local out, middle = MechLayout.faceOut(face), MechLayout.place(build)[index].position
	local point = { x = middle.x + out.x * size, y = middle.y + out.y * size, z = middle.z + out.z * size }
	for _, axis in AXES do
		if off and MechLayout.component(out, axis) == 0 then
			point = MechLayout.with(point, axis, MechLayout.component(point, axis) + off)
		end
	end
	return point
end

-- How far the middle of a part is from the middle of the block, across the side it is on.
local function offCenter(spot: MechLayout.Spot, middle: MechLayout.Vec, face: number): number
	local away = 0
	for _, axis in AXES do
		if MechLayout.component(MechLayout.faceOut(face), axis) == 0 then
			local off = MechLayout.component(spot.position, axis) - MechLayout.component(middle, axis)
			away = math.max(away, math.abs(off))
		end
	end
	return away
end

-- Justin's upside down T: three blocks in a row and two on top of the middle one. Once seen from the side, once from the
-- front, and out of small and big cubes. `wide` is how many cells a block is.
local function upsideDownT(id: string, wide: number, isAcross: boolean): BuildRules.Build
	local function block(along: number, up: number, face: number): BuildRules.Placed
		return {
			id = id,
			cell = if isAcross then cell(along * wide, up * wide, 0) else cell(0, up * wide, along * wide),
			face = face,
		}
	end
	local ends = if isAcross then { 3, 4 } else { 5, 6 }
	return {
		block(0, 0, TOP),
		block(-1, 0, ends[1]),
		block(1, 0, ends[2]),
		block(0, 1, TOP),
		block(0, 2, TOP),
	}
end

local tracks = 0
for _, kind in { { id = "JunkCube", wide = 1 }, { id = "JunkFrame", wide = 2 } } do
	for _, isAcross in { false, true } do
		local t = upsideDownT(kind.id, kind.wide, isAcross)
		if kind.wide == 2 then
			-- Where each big cube lands from its cell depends on its side, so they go on as a player puts them there.
			t = { t[1] }
			for _, face in if isAcross then { 3, 4, TOP } else { 5, 6, TOP } do
				t = BuildEdit.commit(t, kind.id, pointAt(t, kind.id, 1, face, onSide(t, 1, face)))
			end
			t = BuildEdit.commit(t, kind.id, pointAt(t, kind.id, 4, TOP, onSide(t, 4, TOP)))
		end
		assert(#t == 5 and #BuildEdit.joined(t) == 5, "The T fell apart")
		local middle = MechLayout.place(t)[1].position
		for _, id in ids do
			if Parts.jobs[id] ~= "Track" then
				continue
			end
			-- Anywhere near the middle of the block, not only on one point.
			for _, off in { -3, 0, 3 } do
				local step = pointAt(t, id, 1, UNDER, onSide(t, 1, UNDER, off))[1]
				assert(not step.blocked, step.blocked)
				local away = offCenter(step.spot, middle, UNDER)
				assert(near(away, 0), `{id} is {away} studs off the middle of a T of {kind.id}`)
				tracks += 1
			end
		end
	end
end
assert(tracks >= 12, "No track was tried")

-- Every part on every side it goes on, however it is turned, on a small and on a big cube.
local tried = 0
for _, kind in { "JunkCube", "JunkFrame" } do
	local block: BuildRules.Build = { { id = kind, cell = cell(0, 0, 0), face = TOP } }
	local middle = MechLayout.place(block)[1].position
	for _, id in ids do
		-- A big cube on a small one can't be in the middle, because blocks stay on whole cells, so that they line up.
		-- An arm hangs from its shoulder, see tests/punch.luau.
		if isArm(id) or (MechLayout.holds(id) and Parts.list[id].size[1] ~= Parts.list[kind].size[1]) then
			continue
		end
		for face = 1, 6 do
			for turns = 0, if MechLayout.goesOn(id, face) then 3 else -1 do
				if MechLayout.holds(id) and Parts.list[id].size[2] ~= Parts.list[id].size[1] then
					continue
				end
				local step = pointAt(block, id, 1, face, onSide(block, 1, face), turns)[1]
				local where = `{id} on side {face} of {kind}, turned {turns} times`
				assert(not step.blocked, `{where}: {step.blocked}`)
				local away = offCenter(step.spot, middle, face)
				assert(near(away, 0), `{where} is {away} studs off the middle`)
				tried += 1
			end
		end
	end
end
assert(tried > 5000, `Only {tried} parts and sides were tried`)

-- An arm hangs from its shoulder, 28 studs above its middle, so that is what goes to the middle of the block.
for _, kind in { "JunkCube", "JunkFrame" } do
	local block: BuildRules.Build = { { id = kind, cell = cell(0, 0, 0), face = TOP } }
	local middle = MechLayout.place(block)[1].position
	local spot = pointAt(block, "JunkFist", 1, RIGHT, onSide(block, 1, RIGHT))[1].spot
	assert(math.abs(spot.position.y + 28 - middle.y) <= 3 and near(spot.position.z, middle.z), `The shoulder on {kind}`)
end

-- A spider leg is 40 studs tall and hangs from its hip, halfway up. On the lowest cube of a mech it reaches 15 studs under
-- that cube, however it is turned, so the mech stands on it.
for turns = 0, 3 do
	local block: BuildRules.Build = { { id = "JunkCube", cell = cell(0, 0, 0), face = TOP } }
	local spot = pointAt(block, "JunkSpiderLeg", 1, RIGHT, onSide(block, 1, RIGHT), turns)[1].spot
	assert(near(MechLayout.bounds({ { id = "JunkSpiderLeg" } }, { spot }).y, -15), "The leg doesn't reach the ground")
end

-- A row of three cubes from front to back. Pointing right at the edge between two of them puts a part on the line between
-- them, and pointing at an edge with nothing past it doesn't.
local row: BuildRules.Build = {
	{ id = "JunkCube", cell = cell(0, 0, 0), face = TOP },
	{ id = "JunkCube", cell = cell(0, 0, -1), face = FRONT },
	{ id = "JunkCube", cell = cell(0, 0, 1), face = 6 },
}
local function rowPoint(z: number): MechLayout.Vec
	return { x = 5, y = 10, z = z }
end
for _, id in { "JunkCannon", "JunkMachineGun", "JunkShield" } do
	assert(near(pointAt(row, id, 1, TOP, rowPoint(0.5))[1].spot.position.z, 0), `{id} isn't on the line`)
	assert(near(pointAt(row, id, 1, TOP, rowPoint(9.5))[1].spot.position.z, 10), `{id} isn't on the line`)
	assert(near(pointAt(row, id, 3, TOP, rowPoint(19.5))[1].spot.position.z, 15), `{id} is past the last cube`)
end
-- A body block stays on whole cells wherever the pointer is, and never gets a half.
for _, id in { "JunkCube", "JunkFrame", "JunkSlope" } do
	for z = 0.5, 9.5, 0.5 do
		local step = pointAt(row, id, 1, TOP, rowPoint(z))[1]
		assert(step.at.half == nil and not step.blocked, `{id} is off the cells`)
		assert(near(step.spot.position.z, if id == "JunkFrame" then (if z <= 5 then 0 else 10) else 5), id)
	end
end

-- A longer row with a machine gun, 30 studs long, on the line between two cubes. Pointing at the middle of a cube where the
-- next one would touch the first by 5 studs puts it on the nearest line that has room, right behind the first.
local long: BuildRules.Build = table.clone(row)
for z = 2, 5 do
	table.insert(long, { id = "JunkCube", cell = cell(0, 0, z), face = 6 })
end
long = BuildEdit.commit(long, "JunkMachineGun", pointAt(long, "JunkMachineGun", 1, TOP, rowPoint(0.5)))
-- Adding a part puts the list in a new order.
local function cubeAt(z: number): number
	for index, placed in long do
		if placed.id == "JunkCube" and (placed.cell :: MechLayout.Cell).z == z then
			return index
		end
	end
	error(`No cube at {z}`)
end
local behind = pointAt(long, "JunkMachineGun", cubeAt(2), TOP, rowPoint(25))[1]
assert(not behind.blocked, `There is room behind the first gun: {behind.blocked}`)
assert(near(behind.spot.position.z, 30), `The second gun is at {behind.spot.position.z}`)
-- With no room anywhere on that cube, it says so.
assert(pointAt(long, "JunkMachineGun", cubeAt(1), TOP, rowPoint(15))[1].blocked == "Another part is in the way")

-- With the mirror on, a part in the middle of the mech goes on once, and one beside it gets an exact twin.
local wide: BuildRules.Build = { { id = "JunkFrame", cell = cell(-1, 0, 0), face = TOP } }
local frameMiddle = MechLayout.place(wide)[1].position
assert(near(frameMiddle.x, 0))
for _, id in ids do
	if MechLayout.goesOn(id, UNDER) and not (MechLayout.holds(id) and Parts.list[id].size[1] ~= 20) then
		local steps = pointAt(wide, id, 1, UNDER, onSide(wide, 1, UNDER), 0, true)
		assert(#steps == 1 and near(steps[1].spot.position.x, 0), `{id} in the middle gets a twin`)
	end
end
for _, line in { 0, 1 } do
	local base = if line == 0 then wide else row
	for _, id in { "JunkCannon", "JunkRailgun", "JunkSpiderLeg", "JunkFlak", "JunkMissile" } do
		for turns = 0, 3 do
			local steps = pointAt(base, id, 1, RIGHT, onSide(base, 1, RIGHT), turns, true, line)
			assert(#steps == 2 and not steps[1].blocked and not steps[2].blocked, `{id} got no twin`)
			local one, two = steps[1].spot.position, steps[2].spot.position
			assert(near(one.x + two.x, 10 * line) and near(one.y, two.y) and near(one.z, two.z), `{id}: a crooked twin`)
		end
	end
end

-- A mortar fills 20 studs across. Pointing under the right half of a lone big cube, with the mirror on, puts two of them side
-- by side: in the middle of that half they would reach into each other, so they move apart.
for _, x in { 5, 7, 9.5 } do
	local steps = pointAt(wide, "JunkMortar", 1, UNDER, { x = x, y = frameMiddle.y - 10, z = 0 }, 0, true)
	assert(#steps == 2 and not steps[1].blocked and not steps[2].blocked, `{x}: only one mortar goes on`)
	assert(
		near(steps[1].spot.position.x, 10) and near(steps[2].spot.position.x, -10),
		`{x}: the mortars aren't side by side`
	)
	assert(#BuildEdit.commit(wide, "JunkMortar", steps) == 3)
end
-- With room for only one between two cubes, it goes right in the middle.
local narrow =
	BuildEdit.commit(wide, "JunkCube", pointAt(wide, "JunkCube", 1, RIGHT, onSide(wide, 1, RIGHT, -5), 0, true))
narrow = BuildEdit.commit(narrow, "JunkCube", {
	pointAt(narrow, "JunkCube", 2, UNDER, onSide(narrow, 2, UNDER))[1],
	pointAt(narrow, "JunkCube", 3, UNDER, onSide(narrow, 3, UNDER))[1],
})
assert(#narrow == 5, "This test needs a cube on both sides under the frame")
local between = pointAt(narrow, "JunkMortar", 1, UNDER, { x = 5, y = frameMiddle.y - 10, z = 0 }, 0, true)
assert(
	#between == 1 and not between[1].blocked and near(between[1].spot.position.x, 0),
	"One mortar fits in the middle"
)
-- However near the mirror, no part is ever in the way of its own twin on a big cube.
for _, id in ids do
	for _, face in { TOP, UNDER, FRONT, 6 } do
		if MechLayout.holds(id) or not MechLayout.goesOn(id, face) then
			continue
		end
		for x = -9.5, 9.5, 2 do
			local steps = pointAt(wide, id, 1, face, MechLayout.with(onSide(wide, 1, face), "x", x), 0, true)
			for _, step in steps do
				assert(not step.blocked, `{id} on side {face} at {x}: {step.blocked}`)
			end
		end
	end
end

-- Right beside a wall, a part wider than the cube below moves over just far enough to fit.
local wall: BuildRules.Build = {
	{ id = "JunkCube", cell = cell(0, 0, 0), face = TOP },
	{ id = "JunkCube", cell = cell(1, 0, 0), face = RIGHT },
	{ id = "JunkCube", cell = cell(0, 1, 0), face = TOP },
}
local hugging = pointAt(wall, "JunkMortar", 2, TOP, { x = 15, y = 10, z = 5 })[1]
assert(not hugging.blocked, `The mortar fits beside the wall: {hugging.blocked}`)
assert(
	near(hugging.spot.position.x, 20) and near(hugging.spot.position.z, 5),
	"The mortar is further off than it has to be"
)

-- What half a cell means has to survive saving, and nobody can send one that makes no sense.
local track = BuildEdit.commit(wide, "JunkCube", pointAt(wide, "JunkCube", 1, TOP, onSide(wide, 1, TOP)))
track = BuildEdit.commit(track, "JunkTrack", pointAt(track, "JunkTrack", 1, UNDER, onSide(track, 1, UNDER)))
local onTrack = track[#track]
assert(onTrack.id == "JunkTrack" and onTrack.half ~= nil, "This test needs a part that sits half a cell over")
local readBack = assert(MechLayout.read(track), "A centered track can't be read")
assert(Archive.same(track, readBack))
for index, spot in MechLayout.place(readBack) do
	assert(near(offCenter(spot, MechLayout.place(track)[index].position, UNDER), 0), "Reading moved a part")
end
-- Arms are put on last when a mech is read, so they have to keep their half, too.
local punching =
	BuildEdit.commit(wide, "JunkFist", pointAt(wide, "JunkFist", 1, RIGHT, onSide(wide, 1, RIGHT), 0, true))
assert(#punching == 3 and punching[2].half ~= nil and punching[3].half ~= nil, "Both arms sit half a cell over")
assert(Archive.same(punching, assert(MechLayout.read(punching))), "Reading moved an arm")
-- When one arm has no room and has to move to another side, those that fit stay. These two end 53 studs under the middle of
-- the mech, and its wheel 54.
local walker: BuildRules.Build = { { id = "JunkFrame", cell = cell(-1, 0, 0), face = TOP, grid = BuildRules.GRID } }
for z = -2, -8, -2 do
	table.insert(walker, { id = "JunkFrame", cell = cell(-1, 1, z), face = FRONT })
end
for y = -1, -3, -1 do
	table.insert(walker, { id = "JunkCube", cell = cell(0, y, 0), face = UNDER })
end
table.insert(walker, { id = "JunkWheel", cell = cell(0, -4, 0), face = UNDER })
walker = assert(MechLayout.read(walker))
walker = BuildEdit.commit(walker, "JunkFist", pointAt(walker, "JunkFist", 1, RIGHT, onSide(walker, 1, RIGHT), 0, true))
local crowded = table.clone(walker)
local arms = 0
for _, placed in walker do
	if placed.id == "JunkFist" then
		arms += 1
		if arms == 1 then
			table.insert(crowded, { id = placed.id, parent = 1, cell = placed.cell, face = placed.face })
		end
	end
end
assert(arms == 2 and #MechLayout.problems(walker) <= 1, "The walker needs two arms")
local rearmed = assert(MechLayout.read(crowded))
assert(#rearmed == #crowded, "The third arm found no side")
for index, spot in MechLayout.place(walker) do
	local kept = false
	for other, now in MechLayout.place(rearmed) do
		local off = math.abs(now.position.x - spot.position.x)
			+ math.abs(now.position.y - spot.position.y)
			+ math.abs(now.position.z - spot.position.z)
		kept = kept or (rearmed[other].id == walker[index].id and near(off, 0))
	end
	assert(kept, `{walker[index].id} had room and moved`)
end
local whole = table.clone(track)
whole[#whole] = table.clone(onTrack)
whole[#whole].half = nil
assert(not Archive.same(track, whole), "A part that moved half a cell counts as no change")
-- What is left of `half` after reading a build where one part has it.
local function readHalf(index: number, half: any): number?
	local changed = table.clone(track)
	local part: any = table.clone(changed[index])
	part.half = half
	changed[index] = part
	return assert(BuildRules.read(changed), `{half} costs the player the mech`)[index].half
end
assert(readHalf(#track, 1) == 1 and readHalf(#track, 4) == 4 and readHalf(#track, 5) == 5)
for _, wrong in { 0, -1, 8, 1.5, "4", true, 2, 3, 6, 7, 0 / 0, math.huge } :: { any } do
	assert(readHalf(#track, wrong) == nil, `A track under a block can't have {wrong}`)
end
assert(readHalf(2, 1) == nil, "A body block can't sit half a cell over")
-- Blocks go in the place of a beam and a gold frame, which left the game.
for _, id in { "JunkBeam", "GodFrame" } do
	local blocks = assert(MechLayout.read({
		{ id = "JunkFrame", cell = cell(-1, 0, 0), face = TOP, grid = BuildRules.GRID },
		{ id = id, cell = cell(0, 2, 0), face = TOP, half = 1 },
	}))
	assert(#blocks > 1, `The {id} is gone`)
	for _, placed in blocks do
		assert(placed.half == nil, "A block sits half a cell over")
	end
end

-- Mechs from before have parts that start in a cell and grow from there, and stay like that: these tracks have their middle
-- 15 studs in front of the block they hang under.
local saved: BuildRules.Build = {
	{ id = "JunkFrame", cell = cell(-1, 0, 0), face = TOP, grid = BuildRules.GRID },
	{ id = "JunkTrack", parent = 1, cell = cell(0, -1, 0), face = UNDER },
	{ id = "JunkTrack", parent = 1, cell = cell(-1, -1, 0), face = UNDER },
	{ id = "JunkCannon", parent = 1, cell = cell(0, 2, 0), face = TOP },
}
local kept = assert(MechLayout.read(saved))
assert(#kept == #saved and Archive.same(kept, saved), "A saved mech changed")
for index, placed in kept do
	assert(
		placed.half == nil
			and MechLayout.cellKey(placed.cell :: MechLayout.Cell)
				== MechLayout.cellKey(saved[index].cell :: MechLayout.Cell)
	)
end

assert(near(MechLayout.place(kept)[2].position.z, -15) and near(MechLayout.place(kept)[3].position.z, -15))

print(`ok: {tried} parts, sides and turns are centered, on the T, on edges, beside others, mirrored and after saving`)
