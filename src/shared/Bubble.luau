--!strict
-- The shape of the bubble that a shield draws around its mech.
local Bubble = {}

-- The bubble is this much wider than the longest side of its mech.
local ROOM = 1.2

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

return Bubble
