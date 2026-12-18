--!strict
local BuildEdit = require("../src/shared/BuildEdit")
local BuildRules = require("../src/shared/BuildRules")
local MechLayout = require("../src/shared/MechLayout")
local Parts = require("../src/shared/Parts")
local StarterKit = require("../src/shared/StarterKit")

local plenty: { [string]: number } = {}
local ids: { string } = {}
for id, part in Parts.list do
	plenty[id] = 1000
	if part.kind ~= "Cpu" then
		table.insert(ids, id)
	end
end
table.sort(ids)

-- Removing the beam takes both legs with it, and everything after them still hangs from the right part.
local legless = BuildEdit.remove(StarterKit.build, 2)
assert(#legless == 5 and #StarterKit.build == 8, "The old build has to stay as it was")
assert(legless[2].id == "JunkFrame" and legless[5].id == "JunkCannon" and legless[5].parent == 1)
assert(#BuildEdit.remove(StarterKit.build, 1) == 8, "The CPU can't be removed")

-- Putting the same parts back makes it valid again.
local rebuilt = BuildEdit.add(legless, "JunkBeam", { parent = 1, snap = 2 })
rebuilt = BuildEdit.add(rebuilt, "JunkLeg", { parent = #rebuilt, snap = 1 })
rebuilt = BuildEdit.add(rebuilt, "JunkLeg", { parent = #rebuilt - 1, snap = 2 })
assert(#BuildRules.problems(rebuilt, StarterKit.owned) == 0 and #MechLayout.problems(rebuilt) == 0)

-- Thousands of random edits never leave a loose part, a shared spot or a floating snap.
local build = StarterKit.build
for _ = 1, 5000 do
	local free = BuildEdit.freeSnaps(build)
	if #free > 0 and #build < BuildRules.MAX_PARTS and math.random() < 0.6 then
		local at = free[math.random(#free)]
		local spots = MechLayout.place(build)
		local point = MechLayout.snapPoint(build, spots, at.parent, at.snap)
		build = BuildEdit.add(build, ids[math.random(#ids)], at)
		-- The new part has to touch the ball the player tapped.
		local low, high = MechLayout.bounds({ build[#build] }, { MechLayout.place(build)[#build] })
		assert(point.x >= low.x - 1e-6 and point.x <= high.x + 1e-6, "A part landed away from its snap")
		assert(point.y >= low.y - 1e-6 and point.y <= high.y + 1e-6, "A part landed away from its snap")
		assert(point.z >= low.z - 1e-6 and point.z <= high.z + 1e-6, "A part landed away from its snap")
	else
		build = BuildEdit.remove(build, math.random(#build))
	end
	for _, problem in BuildRules.problems(build, plenty) do
		assert(string.find(problem, "A mech needs a ", 1, true), `An edit broke the build: {problem}`)
	end
end
print("ok: removing branches, rebuilding and 5000 random edits")
