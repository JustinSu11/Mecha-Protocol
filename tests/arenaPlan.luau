--!strict
local Plan = require("../src/server/ArenaPlan")

local function exercise(modules: { string }, skies: { string }, size: number)
	local previous: { string } = {}
	local sky: string? = nil
	for _ = 1, 200 do
		local plan = Plan.nextLayout(modules, skies, previous, sky, size, Plan.grid(size))
		assert(#plan.slots == 16)
		assert(table.find(skies, plan.sky) and plan.sky ~= sky)
		sky = plan.sky
		local visited: { [string]: boolean } = {}
		local used: { [string]: boolean } = {}
		for index, slot in plan.slots do
			assert(slot.module ~= previous[index] and table.find(modules, slot.module))
			if #modules > #plan.slots then
				assert(not used[slot.module], "A landmark appeared twice despite unused alternatives")
				used[slot.module] = true
			end
			assert(slot.turns % 1 == 0 and slot.turns >= 0 and slot.turns <= 3)
			assert(math.abs(slot.x) <= size * 1.5 and math.abs(slot.z) <= size * 1.5)
			assert((slot.x + size * 1.5) % size == 0 and (slot.z + size * 1.5) % size == 0)
			local key = `{slot.x}/{slot.z}`
			assert(not visited[key])
			visited[key] = true
			previous[index] = slot.module
		end
	end
end

exercise({ "A", "B" }, { "Day", "Night" }, 250)
exercise(
	{ "A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L" },
	{ "Day", "Night", "Pall", "Sunset", "Cloudy" },
	800
)
local expanded = {}
for id = 1, 24 do
	table.insert(expanded, `Module{id}`)
end
exercise(expanded, { "Day", "Night", "Pall", "Sunset", "Cloudy" }, 800)
assert(not pcall(Plan.nextLayout, { "A" }, { "Day", "Night" }, {}, nil, 800, Plan.grid(800)))
assert(not pcall(Plan.nextLayout, { "A", "B" }, { "Day" }, {}, nil, 800, Plan.grid(800)))
assert(not pcall(Plan.nextLayout, { "A", "B" }, { "Day", "Night" }, {}, nil, 0, Plan.grid(800)))
assert(not pcall(Plan.nextLayout, { "A", "B" }, { "Day", "Night" }, {}, nil, 800, {}))

-- A map can mark more slots than there are modules. Each one changes every match, and none is all over the arena.
local ring: { Plan.Place } = {}
for x = -2000, 2000, 800 do
	for z = -2000, 2000, 800 do
		if math.abs(x) + math.abs(z) < 4000 then
			table.insert(ring, { x = x, z = z })
		end
	end
end
assert(#ring == 32)
local before: { string } = {}
for _ = 1, 200 do
	local plan = Plan.nextLayout(expanded, { "Day", "Night" }, before, nil, 800, ring)
	assert(#plan.slots == 32)
	local uses: { [string]: number } = {}
	for index, slot in plan.slots do
		assert(slot.x == ring[index].x and slot.z == ring[index].z, "A module missed its slot")
		assert(slot.module ~= before[index], "A slot kept its module")
		uses[slot.module] = (uses[slot.module] or 0) + 1
		assert(uses[slot.module] <= 3, "One module is all over the arena")
		before[index] = slot.module
	end
end

-- With as many modules as slots, every module shows up once, also when the last one left was there before.
local exact: { Plan.Place } = {}
for at = 1, 24 do
	exact[at] = { x = at * 800, z = 0 }
end
local shown: { string } = table.clone(expanded)
for _ = 1, 500 do
	local plan = Plan.nextLayout(expanded, { "Day", "Night" }, shown, nil, 800, exact)
	local seen: { [string]: boolean } = {}
	for index, slot in plan.slots do
		assert(slot.module ~= shown[index], "A slot kept its module")
		assert(not seen[slot.module], `{slot.module} shows up twice while another one is missing`)
		seen[slot.module] = true
	end
	for index, slot in plan.slots do
		shown[index] = slot.module
	end
end
-- The arena has hills, so each slot stands at the height of its own level ground. A slot the map gives no height
-- stands level with the middle. A slot can be turned to fit the roads and rocks around it, and keeps that turn.
local hills: { Plan.Place } =
	{ { x = -1700, z = -2000, y = 100, turn = 0.6 }, { x = 450, z = 1350, y = -35 }, { x = 0, z = 0 } }
for index, slot in Plan.nextLayout(expanded, { "Day", "Night" }, {}, nil, 800, hills).slots do
	local place = hills[index]
	assert(slot.x == place.x and slot.z == place.z, "A slot moved")
	assert(slot.y == (place.y or 0), `A slot stands at {slot.y} instead of {place.y or 0}`)
	assert(slot.turn == (place.turn or 0), `A slot is turned by {slot.turn} instead of {place.turn or 0}`)
end

print(
	"ok: 800 arena layouts, slots from the map at their own heights, unique landmarks with the expanded kit, rotations, sky changes and spacing"
)
