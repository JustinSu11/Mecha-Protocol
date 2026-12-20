--!strict
-- How a drone drifts around the spot where it floats. Only its model moves: the block that gets hit stays put.
local Drift = {}

-- The furthest it gets from its spot, in studs. A drone floats further off its mech than this, so it never touches it.
Drift.MOST = 2.5

-- Seconds for one sway to each side, up and down, and back and forth. They never line up, so it doesn't loop visibly.
local PERIODS = { 3.1, 2.3, 4.3 }

-- Where it is at `clock` seconds, measured from its spot. `seed` is different for every drone of a mech, so that they
-- don't move in step.
function Drift.offset(clock: number, seed: number): (number, number, number)
	local reach = Drift.MOST / math.sqrt(3)
	local function sway(period: number, shift: number): number
		return reach * math.sin((clock / period + seed * shift) * 2 * math.pi)
	end
	return sway(PERIODS[1], 0.37), sway(PERIODS[2], 0.61), sway(PERIODS[3], 0.83)
end

return Drift
