--!strict
-- Works out where every part of a build sits, using only the part list. Models are just a skin on top,
-- so a wrong model can't change a mech's shape. The mech faces -Z and the CPU's middle is at 0, 0, 0.
local BuildRules = require("./BuildRules")
local Parts = require("./Parts")

local MechLayout = {}

export type Vec = { x: number, y: number, z: number }
-- Where the part's middle is and which way its own right, up and back point.
export type Spot = { position: Vec, right: Vec, up: Vec, back: Vec }

-- The widest a mech can be in any direction, in studs, so it fits through the airlocks.
MechLayout.MAX_SIZE = 120

local function vec(x: number, y: number, z: number): Vec
	return { x = x, y = y, z = z }
end

local FACES: { [Parts.Face]: Vec } = {
	Top = vec(0, 1, 0),
	Bottom = vec(0, -1, 0),
	Left = vec(-1, 0, 0),
	Right = vec(1, 0, 0),
	Front = vec(0, 0, -1),
	Back = vec(0, 0, 1),
}

local function add(a: Vec, b: Vec, scale: number): Vec
	return vec(a.x + b.x * scale, a.y + b.y * scale, a.z + b.z * scale)
end

local function dot(a: Vec, b: Vec): number
	return a.x * b.x + a.y * b.y + a.z * b.z
end

local function cross(a: Vec, b: Vec): Vec
	return vec(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x)
end

-- Turns a direction from a part's own space into the mech's space.
local function outward(spot: Spot, v: Vec): Vec
	return add(add(add(vec(0, 0, 0), spot.right, v.x), spot.up, v.y), spot.back, v.z)
end

-- Turns `v` by the smallest turn that takes `from` to `to`. Both are face directions.
local function turn(v: Vec, from: Vec, to: Vec): Vec
	local facing = dot(from, to)
	if facing == 1 then
		return v
	end
	if facing == -1 then
		-- Half a turn. Spin around the up axis when possible, so the part stays upright.
		local axis = if from.y == 0 then vec(0, 1, 0) else vec(1, 0, 0)
		return add(vec(-v.x, -v.y, -v.z), axis, 2 * dot(v, axis))
	end
	local axis = cross(from, to)
	return add(cross(axis, v), axis, dot(axis, v))
end

-- A point on one of the part's faces, in the part's own space. `height` moves it up a side, from -1 to 1.
local function pointOn(part: Parts.Part, face: Parts.Face, shift: number, height: number?): Vec
	local out = FACES[face]
	local half = vec(part.size[1] / 2, part.size[2] / 2, part.size[3] / 2)
	local point = vec(out.x * half.x, out.y * half.y, out.z * half.z)
	if out.x == 0 then
		point.x = shift * half.x
	else
		point.z = shift * half.z
	end
	if out.y == 0 then
		point.y = (height or 0) * half.y
	end
	return point
end

-- Where one of a placed part's snaps is, in the mech's space.
function MechLayout.snapPoint(build: BuildRules.Build, spots: { Spot }, index: number, snap: number): Vec
	local part, spot = Parts.list[build[index].id], spots[index]
	local at = part.snaps[snap]
	return add(spot.position, outward(spot, pointOn(part, at.face, at.shift)), 1)
end

-- Which way one of a placed part's snaps points, in the mech's space.
function MechLayout.snapOut(build: BuildRules.Build, spots: { Spot }, index: number, snap: number): Vec
	return outward(spots[index], FACES[Parts.list[build[index].id].snaps[snap].face])
end

-- Where a part would sit on a snap of a placed part, spun `turns` quarter turns around that snap.
-- The builder uses it to show a part before it is added.
function MechLayout.spotFor(
	build: BuildRules.Build,
	spots: { Spot },
	id: string,
	parent: number,
	snap: number,
	turns: number?
): Spot
	local part = Parts.list[id]
	assert(part.mount, "Can't lay out a part without a mount")
	local parentSpot = spots[parent]
	local out = FACES[Parts.list[build[parent].id].snaps[snap].face]

	-- The mount has to face straight into the snap.
	local from = FACES[part.mount]
	local to = vec(-out.x, -out.y, -out.z)
	local right, up, back = turn(FACES.Right, from, to), turn(FACES.Top, from, to), turn(FACES.Back, from, to)
	for _ = 1, turns or 0 do
		right = add(cross(out, right), out, dot(out, right))
		up = add(cross(out, up), out, dot(out, up))
		back = add(cross(out, back), out, dot(out, back))
	end
	local spot: Spot = {
		position = vec(0, 0, 0),
		right = outward(parentSpot, right),
		up = outward(parentSpot, up),
		back = outward(parentSpot, back),
	}
	-- A drone floats off its snap.
	local joint = add(MechLayout.snapPoint(build, spots, parent, snap), outward(parentSpot, out), part.gap or 0)
	spot.position = add(joint, outward(spot, pointOn(part, part.mount, 0, part.mountHeight)), -1)
	return spot
end

-- Only call this with a build that BuildRules accepts.
function MechLayout.place(build: BuildRules.Build): { Spot }
	local spots: { Spot } = { { position = vec(0, 0, 0), right = FACES.Right, up = FACES.Top, back = FACES.Back } }
	for index = 2, #build do
		local placed = build[index]
		assert(placed.parent and placed.snap, "Can't lay out an invalid build")
		spots[index] = MechLayout.spotFor(build, spots, placed.id, placed.parent, placed.snap, placed.turn)
	end
	return spots
end

-- The lowest and highest corner of one part.
local function reach(part: Parts.Part, spot: Spot): (Vec, Vec)
	local w, h, d = part.size[1] / 2, part.size[2] / 2, part.size[3] / 2
	local half = vec(
		math.abs(spot.right.x) * w + math.abs(spot.up.x) * h + math.abs(spot.back.x) * d,
		math.abs(spot.right.y) * w + math.abs(spot.up.y) * h + math.abs(spot.back.y) * d,
		math.abs(spot.right.z) * w + math.abs(spot.up.z) * h + math.abs(spot.back.z) * d
	)
	return add(spot.position, half, -1), add(spot.position, half, 1)
end

-- The lowest and highest corner of the whole mech.
function MechLayout.bounds(build: BuildRules.Build, spots: { Spot }): (Vec, Vec)
	local low, high = vec(math.huge, math.huge, math.huge), vec(-math.huge, -math.huge, -math.huge)
	for index, placed in build do
		local from, to = reach(Parts.list[placed.id], spots[index])
		low = vec(math.min(low.x, from.x), math.min(low.y, from.y), math.min(low.z, from.z))
		high = vec(math.max(high.x, to.x), math.max(high.y, to.y), math.max(high.z, to.z))
	end
	return low, high
end

-- Parts may touch, and sink into each other by less than this many studs.
local SLACK = 0.05

-- Whether a part at `spot` would sit inside a part of the build. Every part is a box turned by quarter turns,
-- so comparing corners is exact.
function MechLayout.overlaps(build: BuildRules.Build, spots: { Spot }, id: string, spot: Spot): boolean
	local low, high = reach(Parts.list[id], spot)
	for index, placed in build do
		local from, to = reach(Parts.list[placed.id], spots[index])
		if
			low.x < to.x - SLACK
			and high.x > from.x + SLACK
			and low.y < to.y - SLACK
			and high.y > from.y + SLACK
			and low.z < to.z - SLACK
			and high.z > from.z + SLACK
		then
			return true
		end
	end
	return false
end

-- Whether a movement part stands on the ground, which is as low as the lowest part. A hover pad anywhere counts.
function MechLayout.grounded(build: BuildRules.Build, spots: { Spot }): boolean
	local low = MechLayout.bounds(build, spots)
	for index, placed in build do
		local part = Parts.list[placed.id]
		-- Hover pads float on air, so like Robocraft's hovers they count wherever they sit.
		if Parts.jobs[placed.id] == "HoverPad" then
			return true
		end
		if part.kind == "Movement" and reach(part, spots[index]).y <= low.y + 0.01 then
			return true
		end
	end
	return false
end

-- Legs and wheels this much above the ground still reach it when the mech moves, in studs.
local HANGS = 2

-- How far the highest leg, wheel or track hangs above the ground, or nothing if all of them stand on it. The shorter
-- legs of a mixed set hang in the air. Hover pads never touch the ground, so they don't count.
function MechLayout.hanging(build: BuildRules.Build, spots: { Spot }): number?
	local low = MechLayout.bounds(build, spots)
	local most = 0
	for index, placed in build do
		local part = Parts.list[placed.id]
		if part.kind == "Movement" and Parts.jobs[placed.id] ~= "HoverPad" then
			most = math.max(most, reach(part, spots[index]).y - low.y)
		end
	end
	return if most > HANGS then most else nil
end

-- What is wrong with the mech's shape. Like BuildRules.problems, an empty list means it is fine.
function MechLayout.problems(build: BuildRules.Build): { string }
	local problems: { string } = {}
	local spots = MechLayout.place(build)
	local low, high = MechLayout.bounds(build, spots)
	local sizes: { [string]: number } = { width = high.x - low.x, height = high.y - low.y, length = high.z - low.z }
	for name, size in sizes do
		if size > MechLayout.MAX_SIZE then
			table.insert(problems, `Too big: the {name} is {math.ceil(size)} of {MechLayout.MAX_SIZE} studs`)
		end
	end
	if not MechLayout.grounded(build, spots) then
		table.insert(problems, "No movement part reaches the ground")
	end
	return problems
end

return MechLayout
