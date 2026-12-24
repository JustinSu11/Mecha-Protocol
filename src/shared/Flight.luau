--!strict
-- How thrusters that push up carry a mech, and how fast it may fall.
local Pace = require("./Pace")

local Flight = {}

-- The fastest thrusters lift a mech, in studs per second. The server allows climbing at this speed.
Flight.MAX_RISE = 60 * Pace
-- A mech never falls faster than this, in studs per second, or it could end up below the ground.
Flight.MAX_FALL = 200
-- How hard thrusters catch a falling mech, on top of carrying its weight, in studs per second squared.
local CATCH = 160 * Pace

-- `speed` is how fast the mech rises now and `rise` how fast its thrusters lift it, or 0 while they are off.
-- `seconds` is how long until the next call, so gravity is caught before it takes the mech below either speed.
-- Returns the speed to aim for and the most acceleration to use for it. No acceleration leaves it to gravity.
function Flight.vertical(speed: number, rise: number, gravity: number, seconds: number): (number, number)
	if rise > 0 then
		-- A jump starts faster than the thrusters lift, and gravity slows it down to their speed.
		return rise, if speed - gravity * seconds < rise then gravity + CATCH else 0
	end
	return -Flight.MAX_FALL, if speed - gravity * seconds < -Flight.MAX_FALL then gravity + CATCH else 0
end

return Flight
