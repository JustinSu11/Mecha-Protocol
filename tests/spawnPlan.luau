--!strict
local SpawnPlan = require("../src/server/SpawnPlan")

local function check(total: number, count: number)
	local points = SpawnPlan.choose(total, count)
	assert(#points == count, "Each squad gets a spawn point")
	local seen: { [number]: boolean } = {}
	for _, index in points do
		assert(index % 1 == 0 and index >= 1 and index <= total)
		assert(not seen[index], "Two squads share a spawn point")
		seen[index] = true
	end
	if count == 0 then
		return
	end

	table.sort(points)
	local shortest, longest = math.floor(total / count), math.ceil(total / count)
	for i, point in points do
		local following = if i == count then points[1] + total else points[i + 1]
		local gap = following - point
		assert(gap == shortest or gap == longest, "Uneven spacing around the ring")
	end
end

for _, total in { 32, 16, 11 } do
	for count = 0, total do
		for _ = 1, 32 do
			check(total, count)
		end
	end
end
check(0, 0)
check(1, 1)
assert(not pcall(SpawnPlan.choose, 0, 1))
assert(not pcall(SpawnPlan.choose, 32, 33))
assert(not pcall(SpawnPlan.choose, 16, -1))
assert(not pcall(SpawnPlan.choose, 11, 2.5))
assert(not pcall(SpawnPlan.choose, -1, 0))
assert(not pcall(SpawnPlan.choose, 16.5, 2))
assert(not pcall(SpawnPlan.choose, math.huge, 1))
print("ok: Solo, Duo and Trio spawn counts, unique points, circular spacing and invalid inputs")
