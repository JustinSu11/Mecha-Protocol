--!strict
-- The order in which the clamp lights around a dock's turntable light up.
local DockSweep = {}

-- Clamps are at least 30 degrees apart. This much covers a clamp that isn't placed exactly, in radians.
local SAME = math.rad(5)

-- Groups clamps by their angle from the way out, in radians, nearest first. Two that mirror each other across the way
-- out share a step, and one that sits right on that line has a step of its own. Returns places in `angles`.
function DockSweep.steps(angles: { number }): { { number } }
	local order: { number } = {}
	for index in angles do
		table.insert(order, index)
	end
	table.sort(order, function(a: number, b: number): boolean
		return math.abs(angles[a]) < math.abs(angles[b])
	end)
	local steps: { { number } } = {}
	local step: { number } = {}
	local from = -math.huge
	for _, index in order do
		local away = math.abs(angles[index])
		if away - from > SAME then
			from = away
			step = {}
			table.insert(steps, step)
		end
		table.insert(step, index)
	end
	return steps
end

return DockSweep
