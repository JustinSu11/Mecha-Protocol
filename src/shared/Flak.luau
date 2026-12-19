--!strict
-- Flak is the answer to flying: its shells burst near a mech that is off the ground, and do little to one on it.
local Flak = {}

-- A mech counts as off the ground when its lowest point is more than this many studs above whatever is under it.
-- Higher than a hop on a Spring, lower than a jump on reverse-joint legs.
Flak.CLEARANCE = 25
-- The share of its damage a shell deals when it hits something without bursting.
Flak.GROUND_SHARE = 0.3

function Flak.isAirborne(gap: number): boolean
	return gap > Flak.CLEARANCE
end

-- Where along its path a shell bursts, or nothing if it flies past. `along` is how far down the path the mech is,
-- `off` how far to the side of it, and `length` how far the shell gets before it hits something.
function Flak.fuse(along: number, off: number, length: number, radius: number): number?
	if off > radius or along < -radius or along > length + radius then
		return nil
	end
	return math.clamp(along, 0, length)
end

return Flak
