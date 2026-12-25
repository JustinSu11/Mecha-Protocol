--!strict
-- How wheels and tracks steer, as in Robocraft with its default mouse steering: the mech turns toward where its pilot
-- aims, but a car or a tank only drives along the way its body points. It can't slide sideways. Wheels need speed to
-- turn, and tracks turn fastest standing still ("can turn on the spot but have difficulties turning while moving",
-- Robocraft's manual on Steam). Legs, rotors and wings still go any way, as Robocraft's legs and fliers strafe.
local Pace = require("./Pace")

local Steering = {}

-- The share of its turn rate a car keeps standing still, so it can still creep round. Claude's choice.
Steering.CAR_STILL = 0.25
-- The share of its turn rate a tank keeps at full speed. Claude's choice.
Steering.TANK_FAST = 0.5

-- Where a car or tank goes: along `forward`, its body's flat facing, as fast as the keys push toward `ahead`, the flat
-- way the camera looks, or backward when they pull away from it. Anything that strafes goes where the keys say.
function Steering.drive(steer: string, direction: Vector3, forward: Vector3, ahead: Vector3?): Vector3
	if steer ~= "car" and steer ~= "tank" or direction.Magnitude < 1e-3 then
		return direction
	end
	local throttle = if ahead then direction:Dot(ahead) else direction.Magnitude
	return forward * throttle
end

-- The share of its turn rate a mech has now, at `share` of its top speed. A car has all of it well before its top speed, or
-- it would need as wide a turn when it goes slowly.
function Steering.turn(steer: string, share: number): number
	local moving = math.clamp(share, 0, 1)
	if steer == "car" then
		return math.clamp(moving * Pace, Steering.CAR_STILL, 1)
	elseif steer == "tank" then
		return 1 - (1 - Steering.TANK_FAST) * moving
	end
	return 1
end

-- The slowest share of its top speed at which it still turns as fast as it can, and so in the least room.
function Steering.easy(steer: string): number
	return if steer == "car" then 1 / Pace elseif steer == "tank" then 0 else 1
end

return Steering
