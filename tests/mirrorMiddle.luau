-- The mirror goes on in the middle of the mech, also when that isn't the middle of the grid. Tried on a phone in Studio on
-- 2026-12-24: around a single cube, which is as wide as one cell, no part on one side had room on the other, and a phone
-- can't move the mirror. The mech is the one that Justin's playtest is about: an upside down T of five cubes with a track
-- under its middle.
local BuildEdit = require("../src/shared/BuildEdit")
local MechLayout = require("../src/shared/MechLayout")
local Parts = require("../src/shared/Parts")
local StarterKit = require("../src/shared/StarterKit")

local owned = {}
for id in Parts.list do
	owned[id] = 9
end
local build: any = { { id = "JunkCube", cell = { x = 0, y = 0, z = 0 }, face = 1, turn = 0 } }

-- Puts a part on a side of part `index`, as a click in the middle of that side does. Every part of it has to go on.
local function add(id: string, index: number, side: MechLayout.Vec, isMirrored: boolean, count: number)
	local spots = MechLayout.place(build)
	local at = spots[index].position
	local half = MechLayout.CELL / 2
	local point = { x = at.x + half * side.x, y = at.y + half * side.y, z = at.z + half * side.z }
	local aim = assert(BuildEdit.aimAt(build, id, index, point, side), `{id} has no room`)
	local steps = BuildEdit.plan(build, spots, id, aim, 0, isMirrored, owned, BuildEdit.middle(build, spots))
	for _, step in steps do
		assert(not step.blocked, `{id}: {step.blocked}`)
	end
	local more = BuildEdit.commit(build, id, steps)
	assert(#more == #build + count, `{id}: {#more - #build} went on instead of {count}`)
	build = more
end
local RIGHT, UP, DOWN = { x = 1, y = 0, z = 0 }, { x = 0, y = 1, z = 0 }, { x = 0, y = -1, z = 0 }
add("JunkCube", 1, RIGHT, true, 2)
add("JunkCube", 1, UP, true, 1)
add("JunkCube", 4, UP, true, 1)
add("JunkTrack", 1, DOWN, true, 1)
add("JunkLeg", 2, DOWN, true, 2)
assert(#MechLayout.problems(build) == 0, "the mech with two mirrored legs isn't fine")

-- One more block on a side doesn't move it, and a mech built around the middle of the grid has it there.
local line = BuildEdit.middle(build, MechLayout.place(build))
add("JunkCube", 4, RIGHT, false, 1)
assert(BuildEdit.middle(build, MechLayout.place(build)) == line, "one lopsided block moves the mirror")
local starter = StarterKit.build
assert(BuildEdit.middle(starter, MechLayout.place(starter)) == 0, "the first mech isn't mirrored through its middle")
print("ok: the mirror goes on in the middle of the mech")
