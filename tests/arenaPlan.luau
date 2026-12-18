--!strict
local Plan = require("../src/server/ArenaPlan")

local function exercise(modules: { string }, skies: { string })
	local previous: { string } = {}
	local sky: string? = nil
	for _ = 1, 200 do
		local plan = Plan.nextLayout(modules, skies, previous, sky)
		assert(#plan.slots == 16)
		assert(table.find(skies, plan.sky) and plan.sky ~= sky)
		sky = plan.sky
		local total = 0
		local visited: { [string]: boolean } = {}
		for index, slot in plan.slots do
			assert(slot.module ~= previous[index] and table.find(modules, slot.module))
			assert(slot.turns % 1 == 0 and slot.turns >= 0 and slot.turns <= 3)
			assert(math.abs(slot.x) <= 375 and math.abs(slot.z) <= 375)
			assert((slot.x + 375) % 250 == 0 and (slot.z + 375) % 250 == 0)
			local key = `{slot.x}/{slot.z}`
			assert(not visited[key])
			visited[key] = true
			local center = math.abs(slot.x) == 125 and math.abs(slot.z) == 125
			assert(slot.scrapWeight == (if center then 2 else 1))
			total += slot.scrapWeight
			previous[index] = slot.module
		end
		assert(total == 20)
	end
end

exercise({ "A", "B" }, { "Day", "Night" })
exercise({ "A", "B", "C", "D", "E", "F", "G" }, { "Day", "Night", "Pall", "Sunset", "Cloudy" })
assert(not pcall(Plan.nextLayout, { "A" }, { "Day", "Night" }, {}, nil))
assert(not pcall(Plan.nextLayout, { "A", "B" }, { "Day" }, {}, nil))
print("ok: 400 arena layouts, per-slot and sky changes, rotations, clear grid spacing and fixed Scrap weights")
