--!strict
-- Points are numbered consecutively around the arena, starting at 1.
local SpawnPlan = {}

function SpawnPlan.choose(total: number, count: number): { number }
	assert(total >= 0 and total % 1 == 0, "Expected a nonnegative whole number of spawn points")
	assert(count >= 0 and count <= total and count % 1 == 0, "Expected one available point per squad")
	local points: { number } = {}
	if count == 0 then
		return points
	end

	-- Rounding cumulative distances distributes the remainder across the ring.
	local offset = math.random(0, total - 1)
	for i = 0, count - 1 do
		points[i + 1] = (offset + math.floor(i * total / count)) % total + 1
	end

	-- Shuffle assignments so consecutive squads need not be neighbors.
	for i = count, 2, -1 do
		local j = math.random(1, i)
		points[i], points[j] = points[j], points[i]
	end
	return points
end

return SpawnPlan
