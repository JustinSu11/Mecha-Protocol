--!strict
-- How far a weapon can aim away from straight ahead. Joints between it and the CPU let it reach further.
local BuildRules = require("./BuildRules")

local Aim = {}

-- Starting values, in degrees.
local FIXED = 45
local JOINTS: { [string]: number } = { JunkHinge = 90, JunkBallJoint = 135 }

-- The best joint counts. Joints never add up, so a stack of them can't shoot backward.
function Aim.reach(build: BuildRules.Build, index: number): number
	local reach = FIXED
	local at: number? = index
	while at do
		local placed = build[at]
		reach = math.max(reach, JOINTS[placed.id] or 0)
		at = placed.parent
	end
	return reach
end

return Aim
