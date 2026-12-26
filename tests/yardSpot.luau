-- A test drive stands near the practice targets and faces them, inside the yard. The sizes are from
-- docs/maps/giant-bay.md: the yard reaches 3,202 studs from its middle, the targets stand 1,400 out, in eight groups,
-- and the docks are 4,170 out.
local YardSpot = require("../src/shared/YardSpot")

local middle = { x = 100, z = 7500 }
local targets = {}
for index = 0, 7 do
	local angle = index * math.pi / 4
	table.insert(targets, { x = middle.x + math.sin(angle) * 1400, z = middle.z + math.cos(angle) * 1400 })
end

local function away(a: { x: number, z: number }, b: { x: number, z: number }): number
	return math.sqrt((a.x - b.x) ^ 2 + (a.z - b.z) ^ 2)
end

for dock = 0, 31 do
	local angle = dock * math.pi / 16
	local home = { x = middle.x + math.sin(angle) * 4170, z = middle.z + math.cos(angle) * 4170 }
	local spots = YardSpot.candidates(middle, 3202, targets, home)
	assert(#spots >= 32, "Too few spots for a full server")
	local first = spots[1]
	for _, target in targets do
		assert(
			away(home, { x = first.faceX, z = first.faceZ }) <= away(home, target) + 0.01,
			"The first spot is not by the closest target"
		)
	end
	for _, spot in spots do
		-- With room for half of the biggest mech, 330 studs, before the yard's edge.
		assert(away(spot, middle) <= 3202 - 165, "A spot is outside the yard")
		local far = away(spot, { x = spot.faceX, z = spot.faceZ })
		assert(far >= 400 and far <= 1200, `A spot {far} studs from its target`)
		assert(away(spot, middle) > 1400, "A spot between the targets and the stage")
	end
end

-- A map with a yard and no targets still has somewhere to stand.
assert(#YardSpot.candidates(middle, 3202, {}, { x = middle.x, z = middle.z + 4170 }) > 0)

print("ok: a test drive stands near the targets, facing them, inside the yard")
