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

return Bounds
