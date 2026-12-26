--!strict
-- Pure rule for how far a mech may move. Every mech saves up distance as time passes and spends it by moving,
-- so network hiccups are fine but staying too fast isn't.
local SpeedLimit = {}

export type Allowance = { flat: number, up: number }

-- Room for lag and for a push from a collision.
local LENIENCY = 1.3
-- The most distance a mech can save up, in seconds of movement.
local SAVED_SECONDS = 1.5
local SPARE_STUDS = 50
-- The fastest a mech climbs, in studs per second, as `Flight.MAX_RISE`. Falling is never limited.
local CLIMB_SPEED = 150

function SpeedLimit.new(): Allowance
	return { flat = SPARE_STUDS, up = SPARE_STUDS }
end

-- `flat` and `up` are how far the mech moved in `seconds`. Returns false if that was too far.
function SpeedLimit.allows(allowance: Allowance, flat: number, up: number, seconds: number, topSpeed: number): boolean
	local function save(saved: number, speed: number): number
		return math.min(saved + speed * LENIENCY * seconds, speed * LENIENCY * SAVED_SECONDS + SPARE_STUDS)
	end
	local flatLeft = save(allowance.flat, topSpeed) - flat
	local upLeft = save(allowance.up, CLIMB_SPEED) - math.max(up, 0)
	-- Written this way around so a position that isn't a number fails too.
	if not (flatLeft >= 0 and upLeft >= 0) then
		return false
	end
	allowance.flat = flatLeft
	allowance.up = upLeft
	return true
end

return SpeedLimit
