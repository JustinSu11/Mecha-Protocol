--!strict
-- How far a weapon can aim away from straight ahead. Joints between it and the CPU let it reach further.
local BuildRules = require("./BuildRules")
local Parts = require("./Parts")

local Aim = {}

-- Starting values, in degrees. Every gun reaches at least FIXED.
Aim.FIXED = 45
local JOINTS: { [string]: number } = { Hinge = 90, BallJoint = 135 }
-- A crosshair closer to the mech than this is on the ground at its own feet. In studs.
local TOO_NEAR = 30

-- How far guns behind a joint can aim, or nothing for a part that isn't a joint.
function Aim.joint(id: string): number?
	local usual = JOINTS[Parts.jobs[id]]
	return if usual then usual + (Parts.list[id].reach or 0) else nil
end

-- The best joint counts. Joints never add up, so a stack of them can't shoot backward.
function Aim.reach(build: BuildRules.Build, index: number): number
	-- A drone turns freely in the air.
	if Parts.list[build[index].id].gap then
		return 180
	end
	local reach = Aim.FIXED
	local at: number? = index
	while at do
		local placed = build[at]
		reach = math.max(reach, Aim.joint(placed.id) or 0)
		at = placed.parent
	end
	return reach
end

-- Which way a mech turns to face what its pilot aims at: the x and z of a flat direction, 1 long.
-- `x` and `z` are how far the crosshair's target is from the mech. Returns nothing when that is too close to tell.
function Aim.toward(x: number, z: number): (number?, number?)
	local far = math.sqrt(x * x + z * z)
	if far < TOO_NEAR then
		return nil, nil
	end
	return x / far, z / far
end

-- `straightness` is how closely the aim lines up with straight ahead: 1 is dead ahead, 0 is sideways and -1 is behind.
-- The small tolerance lets a gun reach its exact limit in spite of rounding.
function Aim.within(straightness: number, reach: number): boolean
	return straightness >= math.cos(math.rad(reach)) - 1e-4
end

-- Whether a point measured from the middle of a block is inside it. Touching the surface only counts with `touching`.
function Aim.inside(x: number, y: number, z: number, size: { number }, touching: boolean?): boolean
	local more = if touching then 0.1 else -0.1
	return math.abs(x) < size[1] / 2 + more and math.abs(y) < size[2] / 2 + more and math.abs(z) < size[3] / 2 + more
end

return Aim
