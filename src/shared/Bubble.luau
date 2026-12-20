--!strict
-- The shape of the bubble that a shield draws around its mech.
local Bubble = {}

-- The bubble is this much wider than the longest side of its mech.
local ROOM = 1.2

-- A wave on a small bubble grows to at most this share of the bubble's radius.
local WIDEST = 0.9
-- How far a wave floats over the bubble, in studs.
local LIFT = 0.5

-- How wide the bubble around a mech of this size is, in studs.
function Bubble.width(size: Vector3): number
	return math.max(size.X, size.Y, size.Z) * ROOM
end

-- Where a shot from `from` to `to` goes into a bubble. Nothing if it misses the bubble, ends in front of it, or was
-- fired from inside it.
function Bubble.entry(from: Vector3, to: Vector3, middle: Vector3, width: number): Vector3?
	local path = to - from
	local length, radius = path.Magnitude, width / 2
	if length < 1e-3 or (from - middle).Magnitude <= radius then
		return nil
	end
	local way = path / length
	local along = (middle - from):Dot(way)
	local off = (from + way * along - middle).Magnitude
	if off >= radius then
		return nil
	end
	local far = along - math.sqrt(radius * radius - off * off)
	return if far >= 0 and far <= length then from + way * far else nil
end

-- What a shot into a shield shows: whether the bubble ripples, and whether the armor behind it shows a hit. `soaked` is
-- the share of the damage that the shield took, if the server said so. Without that, a bubble stops everything.
function Bubble.shows(soaked: number?): (boolean, boolean)
	if not soaked then
		return true, false
	end
	-- Many small hits of one blast add up to almost 1.
	return soaked > 0, soaked < 0.999
end

-- The share of a missile's damage that a shield takes, as a device guesses it when the missile gets there. The server
-- only sends a missile when it leaves. `left` is what the shield has on this device, and `broke` says whether it broke
-- a moment ago, which is likely what this missile did.
function Bubble.guess(left: number?, damage: number, broke: boolean): number?
	if broke then
		return 0.5
	elseif not left or damage <= 0 then
		return nil
	end
	return math.clamp(left / damage, 0, 1)
end

-- A flat ring that spreads over a bubble of this radius: how wide it may be at most, and how far above the middle of
-- the bubble its plane is while the ring has the radius `ring`. The plane slides inward as the ring grows, so that the
-- ring's edge stays on the bubble.
function Bubble.wave(radius: number, ring: number): (number, number)
	local wide = math.min(ring, radius * WIDEST)
	return wide, math.sqrt((radius + LIFT) ^ 2 - wide * wide)
end

return Bubble
