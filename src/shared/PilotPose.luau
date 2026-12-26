--!strict
-- How a pilot's body acts out what their mech does. Looks only. Angles are in radians, and positive swings forward.
local Gait = require("./Gait")

local PilotPose = {}

-- Pilots step in time with a running mech, as if it walked on legs this long, in studs, whatever their own mech moves on.
local MECH_LEG = 90
-- The furthest an arm turns to the side.
local WIDEST = math.rad(60)
-- How long a punch takes, out and back, in seconds.
local PUNCH_TIME = 0.4
-- When the mech takes a hit, its pilot is thrown back in the rig and comes back: how long that takes, in seconds,
-- and how soon it is at its furthest. Claude's picks, after the pilots who feel every blow in Pacific Rim.
local FLINCH_TIME, FLINCH_PEAK = 0.5, 0.08
-- How far the upper body is thrown back by a hit, and how far it leans into the push of thrusters, in radians.
PilotPose.FLINCH_BACK = math.rad(25)
PilotPose.BOOST_LEAN = math.rad(15)
-- How long it takes a pilot who plugs in to brace into the rig, in seconds.
local BOARD_TIME = 0.8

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

-- How far a pilot is thrown back by a hit, from 0 to 1, this many seconds after it: fast out, slower back.
function PilotPose.flinch(seconds: number): number
	if seconds < 0 or seconds > FLINCH_TIME then
		return 0
	elseif seconds < FLINCH_PEAK then
		return math.sin(seconds / FLINCH_PEAK * math.pi / 2)
	end
	return (1 + math.cos((seconds - FLINCH_PEAK) / (FLINCH_TIME - FLINCH_PEAK) * math.pi)) / 2
end

-- How far a pilot who just plugged in is braced into the rig, from 0 when they step in to 1, this many seconds later.
-- Until then everything they act out is that much smaller.
function PilotPose.braced(seconds: number): number
	local share = math.clamp(seconds / BOARD_TIME, 0, 1)
	return share * share * (3 - 2 * share)
end

return PilotPose
