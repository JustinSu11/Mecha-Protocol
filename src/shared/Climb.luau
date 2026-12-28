--!strict
-- How steep the ground a mech climbs is, and how much that slows it down.
local Pace = require("./Pace")

local Climb = {}

-- The slope is an average over about this many studs, so one step up doesn't count as a hill.
local SMOOTH_OVER = 30 * Pace

-- The slope after the ground rose by `rise` while the mech moved `travel` studs across. 1 is 45 degrees uphill,
-- 0 is flat or downhill.
function Climb.next(slope: number, rise: number, travel: number): number
	local share = 1 - math.exp(-travel / SMOOTH_OVER)
	local here = if travel > 0 then rise / travel else 0
	return math.clamp(slope + (here - slope) * share, 0, 1)
end

-- The share of its speed a mech keeps on a slope. `steepest` is the share it keeps at 45 degrees.
function Climb.speed(slope: number, steepest: number): number
	return 1 + (steepest - 1) * slope
end

return Climb
