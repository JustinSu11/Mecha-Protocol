--!strict
-- How the air from a hover pad blows dust off the ground. It goes down, turns outward along the ground and is fastest
-- just outside the pad, as under a helicopter: https://ntrs.nasa.gov/citations/20190001362
local Pace = require("./Pace")

local HoverAir = {}

-- Up to this many studs over the ground the air blows at full strength. A mech on nothing but pads starts there.
local FULL_GAP = 8
-- From here up no air reaches the ground anymore, in studs. A mech can rise this high on its pads.
HoverAir.MOST_GAP = 40
-- What blows while the mech floats on the spot, as a share, and the speed from which all of it does, in studs per second.
local STANDING, MOVING = 0.5, 40 * Pace
-- The air is fastest this far from the middle of the pad, in widths of the pad.
local OUT = 0.7
-- Turning by this much from one puff to the next spreads them evenly around the pad, in radians.
local TURN = math.pi * (3 - math.sqrt(5))

-- How hard the air blows on the ground, from 0 to 1.
function HoverAir.strength(gap: number, speed: number): number
	local near = math.clamp((HoverAir.MOST_GAP - gap) / (HoverAir.MOST_GAP - FULL_GAP), 0, 1)
	return near * (STANDING + (1 - STANDING) * math.clamp(speed / MOVING, 0, 1))
end

-- Where puff number `index` of a pad `width` studs wide starts, from the middle of the pad: right and back, in studs.
function HoverAir.spot(index: number, width: number): (number, number)
	local angle = index * TURN
	return math.cos(angle) * width * OUT, math.sin(angle) * width * OUT
end

return HoverAir
