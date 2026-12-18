--!strict
-- Pure rules for where squads come up in the arena. Uses plain numbers so Lune can test it.
local Plan = {}

export type Point = { x: number, z: number }

-- A point counts as far enough when its gap is at least this share of the widest gap left.
-- Below 1 so that the same start doesn't always lead to the same set of points.
local FAR_ENOUGH = 0.8

-- Returns one point index per squad. No point is used twice, and squads are spread out
-- when there are more points than squads.
function Plan.pick(points: { Point }, squads: number): { number }
	assert(squads % 1 == 0 and squads >= 1, "Expected a whole number of squads")
	assert(squads <= #points, `{squads} squads need {squads} spawn points, but the map has {#points}`)
	local gaps: { number } = table.create(#points, math.huge)
	local picked: { number } = {}
	for _ = 1, squads do
		local widest = 0
		for _, gap in gaps do
			widest = math.max(widest, gap)
		end
		assert(widest > 0, "Two spawn points are in the same place")
		local options: { number } = {}
		for index, gap in gaps do
			if gap >= widest * FAR_ENOUGH then
				table.insert(options, index)
			end
		end
		local choice = options[math.random(1, #options)]
		table.insert(picked, choice)
		local from = points[choice]
		for index, point in points do
			gaps[index] = math.min(gaps[index], math.sqrt((point.x - from.x) ^ 2 + (point.z - from.z) ^ 2))
		end
	end
	-- Later picks depend on earlier ones, so shuffle to keep squad order from hinting at positions.
	for index = #picked, 2, -1 do
		local other = math.random(1, index)
		picked[index], picked[other] = picked[other], picked[index]
	end
	return picked
end

return Plan
