--!strict
local Plan = require("../src/server/SpawnPlan")

-- The Solo belt: 32 points evenly spaced on a circle.
local belt: { Plan.Point } = {}
for index = 1, 32 do
	local angle = index * math.pi / 16
	table.insert(belt, { x = 2600 * math.cos(angle), z = 2600 * math.sin(angle) })
end

local function distance(a: Plan.Point, b: Plan.Point): number
	return math.sqrt((a.x - b.x) ^ 2 + (a.z - b.z) ^ 2)
end
local neighbors = distance(belt[1], belt[2])

local firstSquad: { [number]: boolean } = {}
for _, squads in { 1, 3, 8, 16, 32 } do
	for _ = 1, 300 do
		local picked = Plan.pick(belt, squads)
		assert(#picked == squads, "Every squad needs a spawn point")
		local used: { [number]: boolean } = {}
		for _, index in picked do
			assert(belt[index], "Picked a spawn point that isn't on the map")
			assert(not used[index], "Two squads got the same spawn point")
			used[index] = true
		end
		firstSquad[picked[1]] = true
		if squads <= 8 then
			for a = 1, squads do
				for b = a + 1, squads do
					local gap = distance(belt[picked[a]], belt[picked[b]])
					assert(gap > neighbors * 1.5, "Squads came up next to each other in a small match")
				end
			end
		end
	end
end
for index = 1, 32 do
	assert(firstSquad[index], `The first squad never came up at point {index}`)
end

assert(not pcall(Plan.pick, belt, 33), "More squads than points must fail")
assert(not pcall(Plan.pick, belt, 0), "A launch needs a squad")
assert(not pcall(Plan.pick, belt, 1.5), "Half a squad must fail")
assert(not pcall(Plan.pick, { { x = 0, z = 0 }, { x = 0, z = 0 } }, 2), "Stacked points must fail")
print("ok: 1500 launches with unique spawn points, small matches spread out, every point reachable")
