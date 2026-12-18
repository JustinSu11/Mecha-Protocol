--!strict
-- How a pilot's body acts out what their mech does. Looks only. Angles are in radians, and positive swings forward.
local Gait = require("./Gait")

local PilotPose = {}

-- Pilots step in time with a mech on legs this long, in studs, whatever their own mech moves on.
local MECH_LEG = 48
-- The furthest an arm turns to the side.
local WIDEST = math.rad(60)
-- How long a punch takes, out and back, in seconds.
local PUNCH_TIME = 0.4

-- The angles of one hip and knee. `order` is 1 for the right leg and 2 for the left one.
function PilotPose.leg(distance: number, speed: number, order: number): (number, number)
	local hip = Gait.legAngle(distance, speed, MECH_LEG, order)
	-- The knee only bends while the leg is behind.
	return hip, math.min(hip, 0)
end

-- How far an arm rises from hanging down and turns to the left, to point along a direction seen from the mech.
function PilotPose.aim(x: number, y: number, z: number): (number, number)
	local length = math.sqrt(x * x + y * y + z * z)
	if length < 1e-3 then
		return math.pi / 2, 0
	end
	return math.pi / 2 + math.asin(y / length), math.clamp(math.atan2(-x, -z), -WIDEST, WIDEST)
end

-- How far an arm is stretched into a punch, from 0 to 1, this many seconds after it started.
function PilotPose.punch(seconds: number): number
	if seconds < 0 or seconds > PUNCH_TIME then
		return 0
	end
	return math.sin(seconds / PUNCH_TIME * math.pi)
end

return PilotPose
