--!strict
-- Checks points and shots against a box, without any Roblox objects. Points are measured from the box's middle.
local Bounds = {}

function Bounds.contains(point: { number }, size: { number }): boolean
	for axis = 1, 3 do
		if math.abs(point[axis]) > size[axis] / 2 then
			return false
		end
	end
	return true
end

-- The share of a straight path, from 0 to 1, that it covers before it leaves the box. `from` has to be inside.
function Bounds.shareInside(from: { number }, path: { number }, size: { number }): number
	local share = 1
	for axis = 1, 3 do
		if path[axis] ~= 0 then
			local edge = if path[axis] > 0 then size[axis] / 2 else -size[axis] / 2
			share = math.min(share, (edge - from[axis]) / path[axis])
		end
	end
	return math.max(share, 0)
end

-- Whether a point is in a round space that stands upright: within `radius` of its middle across, and between `low` and
-- `high` above the middle.
function Bounds.inRound(point: { number }, radius: number, low: number, high: number): boolean
	return point[1] ^ 2 + point[3] ^ 2 <= radius ^ 2 and point[2] >= low and point[2] <= high
end

-- Like `shareInside`, for a round space. `from` has to be inside.
function Bounds.shareInRound(from: { number }, path: { number }, radius: number, low: number, high: number): number
	local share = 1
	if path[2] ~= 0 then
		local edge = if path[2] > 0 then high else low
		share = math.min(share, (edge - from[2]) / path[2])
	end
	-- Where the path crosses the round wall, seen from above.
	local a = path[1] ^ 2 + path[3] ^ 2
	if a > 0 then
		local b = from[1] * path[1] + from[3] * path[3]
		local c = from[1] ^ 2 + from[3] ^ 2 - radius ^ 2
		share = math.min(share, (math.sqrt(math.max(b ^ 2 - a * c, 0)) - b) / a)
	end
	return math.max(share, 0)
end

-- A vector counted along a turned box's own axes. Roblox's vectors round to about 0.0005 studs this far from the middle
-- of the map, so this uses plain numbers.
function Bounds.along(vector: { number }, axes: { { number } }): { number }
	local result = {}
	for index, axis in axes do
		local length = math.sqrt(axis[1] ^ 2 + axis[2] ^ 2 + axis[3] ^ 2)
		result[index] = (vector[1] * axis[1] + vector[2] * axis[2] + vector[3] * axis[3]) / length
	end
	return result
end

return Bounds
