--!strict
-- A leg, a wheel, a track or a pad in hand, pointed at a part that holds nothing, such as a leg that is already on.
-- A red copy sticking out of the side of it helps nobody, because nothing hangs there. Pointing at it counts as
-- pointing at the block it hangs from.
local BuildEdit = require("../src/shared/BuildEdit")
local BuildRules = require("../src/shared/BuildRules")
local MechLayout = require("../src/shared/MechLayout")
local Parts = require("../src/shared/Parts")

local plenty: { [string]: number } = {}
for id in Parts.list do
	plenty[id] = 1000
end

local TOP, UNDER, LEFT, RIGHT, FRONT, BACK = 1, 2, 3, 4, 5, 6

-- A column of two cubes with a cube on each side of the lower one.
local body: BuildRules.Build = {
	{ id = "JunkCube", cell = { x = 0, y = 0, z = 0 }, face = TOP },
	{ id = "JunkCube", cell = { x = 0, y = 1, z = 0 }, face = TOP },
}

local function plan(build: BuildRules.Build, id: string, aim: BuildEdit.Aim, mirror: boolean?): { BuildEdit.Step }
	return BuildEdit.plan(build, MechLayout.place(build), id, aim, 0, mirror == true, plenty)
end

-- Points at the middle of side `face` of part `index`.
local function aimOn(build: BuildRules.Build, id: string, index: number, face: number): BuildEdit.Aim
	local spot = MechLayout.place(build)[index]
	local out, size = MechLayout.faceOut(face), Parts.list[build[index].id].size
	local reach = { x = 0, y = 0, z = 0 }
	for _, axis in { "x", "y", "z" } do
		local extent = math.abs(MechLayout.component(spot.right, axis)) * size[1]
			+ math.abs(MechLayout.component(spot.up, axis)) * size[2]
			+ math.abs(MechLayout.component(spot.back, axis)) * size[3]
		reach = MechLayout.with(reach, axis, extent / 2 * MechLayout.component(out, axis))
	end
	local point = {
		x = spot.position.x + reach.x,
		y = spot.position.y + reach.y,
		z = spot.position.z + reach.z,
	}
	return assert(BuildEdit.aimAt(build, id, index, point, out), "Nothing was aimed at")
end

local function indexOf(build: BuildRules.Build, id: string): number
	for index, placed in build do
		if placed.id == id then
			return index
		end
	end
	error(`No {id}`)
end

-- Puts `id` on the lower cube by pointing at side `face`.
local function with(build: BuildRules.Build, id: string, face: number): BuildRules.Build
	local steps = plan(build, id, aimOn(build, id, 1, face))
	assert(not steps[1].blocked, `{id} can't go on: {steps[1].blocked}`)
	return BuildEdit.commit(build, id, steps)
end

local function same(a: MechLayout.Vec, b: MechLayout.Vec): boolean
	return math.abs(a.x - b.x) + math.abs(a.y - b.y) + math.abs(a.z - b.z) < 0.01
end

-- With the same kind of part in hand, pointing at one that is on shows the red copy right where it is, from every side.
for _, case in
	{
		{ "JunkTrack", FRONT },
		{ "JunkWheel", FRONT },
		{ "JunkLeg", FRONT },
		{ "JunkSpiderLeg", LEFT },
		{ "JunkQuadLeg", RIGHT },
		{ "JunkHoverPad", LEFT },
	}
do
	local id, face = case[1] :: string, case[2] :: number
	local built = with(body, id, face)
	local part = indexOf(built, id)
	local there = MechLayout.place(built)[part].position
	for side = 1, 6 do
		local steps = plan(built, id, aimOn(built, id, part, side))
		assert(steps[1].blocked == "Another part is in the way", `{id} on {id}, side {side}: {steps[1].blocked}`)
		assert(same(steps[1].spot.position, there), `The red {id} isn't where the {id} is, from side {side}`)
	end
end

-- A spider leg in hand, pointed at the front of a track, goes on the front of the cube that carries the track.
local tracked = with(body, "JunkTrack", FRONT)
local track = indexOf(tracked, "JunkTrack")
local leg = plan(tracked, "JunkSpiderLeg", aimOn(tracked, "JunkSpiderLeg", track, FRONT))[1]
assert(not leg.blocked and leg.at.face == FRONT, `The spider leg isn't on the cube's front: {leg.blocked}`)

-- A track in hand, pointed at any side of a spider leg, goes under the cube that carries the leg.
local spidered = with(body, "JunkSpiderLeg", LEFT)
local spider = indexOf(spidered, "JunkSpiderLeg")
for _, side in { LEFT, FRONT, BACK, TOP } do
	local step = plan(spidered, "JunkTrack", aimOn(spidered, "JunkTrack", spider, side))[1]
	assert(not step.blocked and step.at.face == UNDER, `No track under the cube from side {side}: {step.blocked}`)
	assert(math.abs(step.spot.position.x - 5) < 5.01, "The track isn't under that cube")
end

-- With the mirror on, both red copies are right on the two legs.
local wide: BuildRules.Build = {
	{ id = "JunkCube", cell = { x = 0, y = 0, z = 0 }, face = TOP },
	{ id = "JunkCube", cell = { x = -1, y = 0, z = 0 }, face = LEFT },
}
local legs = BuildEdit.commit(wide, "JunkLeg", plan(wide, "JunkLeg", aimOn(wide, "JunkLeg", 1, FRONT), true))
assert(#legs == 4, "The two legs didn't go on")
for index, placed in legs do
	if placed.id == "JunkLeg" then
		local steps = plan(legs, "JunkLeg", aimOn(legs, "JunkLeg", index, LEFT), true)
		assert(#steps == 2, "The mirror is left out")
		for _, step in steps do
			assert(step.blocked == "Another part is in the way", `A mirrored red leg: {step.blocked}`)
		end
		assert(same(steps[1].spot.position, MechLayout.place(legs)[index].position), "The red leg isn't on the leg")
	end
end

-- Everything else in hand goes where it did: on the side of the part that is pointed at.
for _, id in { "JunkCube", "JunkCannon", "JunkThruster" } do
	for side = 1, 6 do
		local aim = aimOn(tracked, id, track, side)
		local spot = MechLayout.place(tracked)[track]
		local out = MechLayout.faceOut(side)
		local point = {
			x = spot.position.x + out.x * 7,
			y = spot.position.y + out.y * 10,
			z = spot.position.z + out.z * 24,
		}
		local plain = assert(BuildEdit.targetAt(tracked, track, point, out))
		assert(aim.face == plain.face and MechLayout.cellKey(aim.cell) == MechLayout.cellKey(plain.cell), `{id} moved`)
	end
end

print("ok: pointing at a leg, a wheel, a track or a pad aims at the block it hangs from")
