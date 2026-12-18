--!strict
local Plan = require("../src/server/ArenaPlan")

local function exercise(modules: { string }, skies: { string }, size: number)
	local previous: { string } = {}
	local sky: string? = nil
	for _ = 1, 200 do
		local plan = Plan.nextLayout(modules, skies, previous, sky, size)
		assert(#plan.slots == 16)
		assert(table.find(skies, plan.sky) and plan.sky ~= sky)
		sky = plan.sky
		local total = 0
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
			local center = math.abs(slot.x) == size / 2 and math.abs(slot.z) == size / 2
			assert(slot.scrapWeight == (if center then 2 else 1))
			total += slot.scrapWeight
			previous[index] = slot.module
		end
		assert(total == 20)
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
assert(not pcall(Plan.nextLayout, { "A" }, { "Day", "Night" }, {}, nil, 800))
assert(not pcall(Plan.nextLayout, { "A", "B" }, { "Day" }, {}, nil, 800))
assert(not pcall(Plan.nextLayout, { "A", "B" }, { "Day", "Night" }, {}, nil, 0))
print(
	"ok: 600 arena layouts, unique landmarks with the expanded kit, rotations, sky changes, spacing and Scrap weights"
)
