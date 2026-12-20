--!strict
-- The boost meter. Holding the boost key makes any mech go faster on whatever it moves on, until the meter runs
-- out. It fills again once the key is let go. Thrusters and jumping legs do what they always did on top of it.
-- Justin chose a meter that drains while held on 2026-12-20. The numbers are Claude's, to tune in playtests.
local Boost = {}

-- How much faster a boosting mech goes than its movement parts carry it.
Boost.SPEED = 1.4
-- Seconds of boost in a full meter, seconds for an empty one to fill, and how long it waits after the key goes up.
Boost.LASTS = 5
Boost.FILLS_IN = 5
Boost.WAITS = 1

-- `left` goes from 0 to 1. `rest` is how long it has not been used, in seconds.
export type Meter = { left: number, rest: number }

function Boost.new(): Meter
	return { left = 1, rest = Boost.WAITS }
end

-- Moves the meter on by `seconds`. Returns whether the mech boosts now. Standing still with the key held costs
-- nothing, and an empty meter needs the key let go before it fills.
function Boost.step(meter: Meter, seconds: number, holding: boolean, moving: boolean): boolean
	if holding and moving and meter.left > 0 then
		meter.left = math.max(0, meter.left - seconds / Boost.LASTS)
		meter.rest = 0
		return true
	end
	if holding and meter.left == 0 then
		meter.rest = 0
		return false
	end
	meter.rest += seconds
	local filling = math.max(0, meter.rest - Boost.WAITS)
	meter.left = math.min(1, meter.left + math.min(seconds, filling) / Boost.FILLS_IN)
	return false
end

-- The server can't see the boost key, so it keeps its own meter from how fast the mech went. `speed` is how fast it
-- moved, flat, `walk` how fast its movement parts carry it and `push` what its thrusters add. Returns the fastest it
-- may go now. The server's meter holds a little more, so that lag never stops a pilot whose own meter has some left.
local SPARE = 1.25

function Boost.allowed(meter: Meter, seconds: number, speed: number, walk: number, push: number): number
	local boosted = speed > walk + push
	if boosted and meter.left > 0 then
		meter.left = math.max(0, meter.left - seconds / (Boost.LASTS * SPARE))
		meter.rest = 0
	elseif not boosted then
		Boost.step(meter, seconds, false, false)
	end
	return (if meter.left > 0 then walk * Boost.SPEED else walk) + push
end

return Boost
