--!strict
-- Tracks, wheels and two-legged legs only go under a block (Justin, 2026-12-24). In the builder, a mech without any lies
-- on the floor, so nobody can point at its underside. Clicking the block that should carry the part has to do it, as in
-- Justin's example, where "clicking the middle block at the bottom" centers a track under an upside down T.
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

local TOP, UNDER, FRONT = 1, 2, 5
local CUBE = Parts.list.JunkCube.size[1]

local function cube(x: number, y: number, face: number): BuildRules.Placed
	return { id = "JunkCube", cell = { x = x, y = y, z = 0 }, face = face }
end

-- What the builder does when a player with `id` in hand points at the middle of this side of block `index`, or `off`
-- studs beside it.
local function pointAt(build: BuildRules.Build, id: string, index: number, face: number, off: number?): BuildEdit.Step
	local out, middle = MechLayout.faceOut(face), MechLayout.place(build)[index].position
	local size = Parts.list[build[index].id].size
	local point = {
		x = middle.x + out.x * size[1] / 2 + (if out.x == 0 then off or 0 else 0),
		y = middle.y + out.y * size[2] / 2,
		z = middle.z + out.z * size[3] / 2,
	}
	local aim = assert(BuildEdit.aimAt(build, id, index, point, out), "Nothing was aimed at")
	return BuildEdit.plan(build, MechLayout.place(build), id, aim, 0, false, plenty)[1]
end

local function goesOnlyUnder(id: string): boolean
	local part = Parts.list[id]
	return part.kind == "Movement" and part.mount == "Top" and not part.hover
end

-- The T: three blocks in a row and two on top of the middle one.
local t = { cube(0, 0, TOP), cube(-1, 0, 3), cube(1, 0, 4), cube(0, 1, TOP), cube(0, 2, TOP) }
local tried = 0
for _, id in ids do
	if not goesOnlyUnder(id) then
		continue
	end
	-- The front of the middle block at the bottom, and the two above it, from the front and from the top.
	for _, at in { { 1, FRONT }, { 4, FRONT }, { 5, FRONT }, { 5, TOP } } do
		local step = pointAt(t, id, at[1], at[2])
		assert(not step.blocked, `{id} can't go under the T: {step.blocked}`)
		assert(step.at.face == UNDER, `{id} doesn't hang under the T`)
		local spot, below = step.spot.position, MechLayout.place(t)[1].position
		assert(math.abs(spot.x - below.x) < 1e-6, `{id} is off the middle of the T`)
		local top = spot.y + Parts.list[id].size[2] / 2
		assert(top <= below.y - CUBE / 2 + 1e-6, `{id} reaches into the T`)
	end
	-- On one block alone, from every side.
	local alone = { cube(0, 0, TOP) }
	for face = 1, 6 do
		local step = pointAt(alone, id, 1, face)
		assert(not step.blocked and step.at.face == UNDER, `{id} can't go under a lone cube from side {face}`)
		local built = BuildEdit.commit(alone, id, { step })
		assert(#built == 2 and MechLayout.grounded(built, MechLayout.place(built)), `{id} doesn't stand on the ground`)
	end
	tried += 1
end
assert(tried > 50, `Only {tried} parts go under a block`)

-- Pointing at the block on the right puts it under that one.
local right = pointAt(t, "JunkTrack", 3, FRONT)
assert(right.spot.position.x > 0, "The track isn't under the block that was pointed at")

-- Everything else goes where it is pointed at, and says so when it can't go there.
for _, id in ids do
	if goesOnlyUnder(id) then
		continue
	end
	for face = 1, 6 do
		assert(pointAt(t, id, 5, face).at.face == face, `{id} went on another side than {face}`)
	end
end

-- A part that holds nothing isn't a way under the mech either.
local gun = BuildEdit.commit(t, "JunkCannon", { pointAt(t, "JunkCannon", 5, TOP) })
assert(#gun == 6, "The cannon didn't go on")
for index, placed in gun do
	if placed.id == "JunkCannon" then
		assert(pointAt(gun, "JunkTrack", index, TOP).blocked, "A track went on by pointing at a cannon")
	end
end

print("ok: parts that go under a block, from every side, on a mech that lies on the floor")
