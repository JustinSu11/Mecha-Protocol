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

-- The outline of a drone that turns around its own upright: how high each corner is and how far out, in studs from the
-- middle. Danny's agent measured the first two models. Every drone model has to stay inside it.
local OUTLINE = { { -6, 1.28 }, { -5, 4.85 }, { -1.25, 8.18 }, { -0.22, 8.18 }, { 5.82, 5.95 }, { 6, 0.55 } }

-- The furthest point of that outline from the middle. A drone never reaches further than this, however it is turned.
Drift.WIDEST = 0
for _, corner in OUTLINE do
	Drift.WIDEST = math.max(Drift.WIDEST, math.sqrt(corner[1] ^ 2 + corner[2] ^ 2))
end

-- How far a drone reaches in one direction, whichever way it faces. `upright` is how much that direction points along
-- the drone's own up: 1 is straight up, 0 is sideways and -1 is down.
function Drift.reach(upright: number): number
	local sideways = math.sqrt(math.max(0, 1 - upright * upright))
	local most = 0
	for _, corner in OUTLINE do
		most = math.max(most, corner[1] * upright + corner[2] * sideways)
	end
	return most
end

-- Keeps a drift between `lows` and `highs`, one number for each axis. Those can push it away from its spot. Between two
-- parts that are too close it stays in the middle. It never gets further from its spot than `MOST`.
function Drift.fit(drift: { number }, lows: { number }, highs: { number }): (number, number, number)
	-- `close` is the allowed spot closest to its own, and `way` leads from there to where it drifts.
	local close, way = {}, {}
	local far, along, long = 0, 0, 0
	for axis = 1, 3 do
		local low, high = lows[axis], highs[axis]
		if low > high then
			low = (low + high) / 2
			high = low
		end
		close[axis] = math.clamp(0, low, high)
		way[axis] = math.clamp(drift[axis], low, high) - close[axis]
		far += close[axis] ^ 2
		along += close[axis] * way[axis]
		long += way[axis] ^ 2
	end
	local room = Drift.MOST ^ 2 - far
	if room <= 0 then
		local share = Drift.MOST / math.sqrt(far)
		return close[1] * share, close[2] * share, close[3] * share
	end
	local share = if long > 0 then math.min(1, (math.sqrt(along ^ 2 + long * room) - along) / long) else 0
	return close[1] + way[1] * share, close[2] + way[2] * share, close[3] + way[3] * share
end

return Drift
