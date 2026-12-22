--!strict
-- How far a weapon can aim away from straight ahead, and which way a mech turns to face what its pilot aims at.
local Parts = require("./Parts")

local Aim = {}

-- In degrees to each side. Every gun aims all the way around, as Justin chose on 2026-12-22. A fist still punches ahead.
Aim.ALL_AROUND = 180
Aim.PUNCH = 45
-- A gun aims this close to straight ahead even if its model clips a little into the part next to it.
Aim.AHEAD = 45
-- A crosshair closer to the mech than this is on the ground at its own feet. In studs.
local TOO_NEAR = 30

function Aim.reach(id: string): number
	local gun = Parts.list[id].gun
	return if gun and gun.punch then Aim.PUNCH else Aim.ALL_AROUND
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
