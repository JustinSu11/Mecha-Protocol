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
		build = BuildEdit.add(build, ids[math.random(#ids)], at, math.random(0, 3))
		-- The new part has to touch the ball the player tapped.
		-- A drone floats that far off the ball, and nothing else does.
		local off = (Parts.list[build[#build].id].gap or 0) + 1e-6
		local low, high = MechLayout.bounds({ build[#build] }, { MechLayout.place(build)[#build] })
		assert(point.x >= low.x - off and point.x <= high.x + off, "A part landed away from its snap")
		assert(point.y >= low.y - off and point.y <= high.y + off, "A part landed away from its snap")
		assert(point.z >= low.z - off and point.z <= high.z + off, "A part landed away from its snap")
	else
		build = BuildEdit.remove(build, math.random(#build))
	end
	for _, problem in BuildRules.problems(build, plenty) do
		-- What the mech carries is up to the player. Only how its parts hang together must never break.
		local isChoice = string.find(problem, "A mech needs a ", 1, true)
			or string.find(problem, "one ability part", 1, true)
		assert(isChoice, `An edit broke the build: {problem}`)
	end
end

-- A full turn is no turn, so it isn't stored.
assert(BuildEdit.add(legless, "JunkBeam", { parent = 1, snap = 2 }, 4)[6].turn == nil)
assert(BuildEdit.add(legless, "JunkBeam", { parent = 1, snap = 2 }, 5)[6].turn == 1)

-- Pointing at a part picks its nearest free snap. The CPU's left side is the only one still free.
local starter = StarterKit.build
local spots = MechLayout.place(starter)
local onCpu = BuildEdit.nearestSnap(starter, spots, 1, { x = -10, y = 3, z = 2 })
assert(onCpu and onCpu.parent == 1 and onCpu.snap == 3)
-- The frame on top: pointing at its front picks the front, and at its top the top.
local onFront = BuildEdit.nearestSnap(starter, spots, 5, { x = 4, y = 22, z = -10 })
assert(onFront and onFront.parent == 5 and Parts.list.JunkFrame.snaps[onFront.snap].face == "Front")
local onTop = BuildEdit.nearestSnap(starter, spots, 5, { x = 9, y = 30, z = 0 })
assert(onTop and onTop.parent == 5 and Parts.list.JunkFrame.snaps[onTop.snap].face == "Top")
-- A leg has no snaps. Pointing at its top gives the end of the beam next to it, and its foot gives nothing.
local nextToLeg = BuildEdit.nearestSnap(starter, spots, 3, { x = -20, y = -20, z = 0 })
assert(nextToLeg and nextToLeg.parent == 2 and nextToLeg.snap == 3)
assert(BuildEdit.nearestSnap(starter, spots, 3, { x = -20, y = -66, z = 0 }) == nil)

-- With the mirror on, a part on one side comes with its twin on the other.
local core: BuildRules.Build = { { id = "JunkCpu" } }
local coreSpots = MechLayout.place(core)
local pair = BuildEdit.plan(core, coreSpots, "JunkCannon", { parent = 1, snap = 4 }, 0, true, plenty)
assert(#pair == 2 and pair[2].at.snap == 3 and not pair[1].blocked and not pair[2].blocked)
-- Both barrels point forward, so one of the two cannons hangs upside down.
assert(pair[1].spot.back.z == 1 and pair[2].spot.back.z == 1 and pair[2].spot.position.x == -16)
local armed = BuildEdit.commit(core, "JunkCannon", pair)
assert(#armed == 3 and armed[3].parent == 1 and armed[3].snap == 3)
local armedSpots = MechLayout.place(armed)
assert(BuildEdit.twin(armed, armedSpots, 2) == 3 and BuildEdit.twin(armed, armedSpots, 3) == 2)
assert(BuildEdit.twin(armed, armedSpots, 1) == nil, "The CPU sits in the middle")
assert(#BuildEdit.remove(armed, 2, 3) == 1, "A part and its twin come off together")
-- A snap in the middle is its own mirror image, and without the mirror there is never a twin.
assert(#BuildEdit.plan(core, coreSpots, "JunkFrame", { parent = 1, snap = 1 }, 0, true, plenty) == 1)
assert(#BuildEdit.plan(core, coreSpots, "JunkCannon", { parent = 1, snap = 4 }, 0, false, plenty) == 1)
assert(BuildEdit.mirrorSnap(armed, armedSpots, { parent = 1, snap = 5 }) == nil)

-- What stops a part: no copies left, something in the way, the size limit and the part limit.
local oneCannon = BuildEdit.plan(core, coreSpots, "JunkCannon", { parent = 1, snap = 4 }, 0, true, { JunkCannon = 1 })
assert(not oneCannon[1].blocked and oneCannon[2].blocked == "No Scrapshot left", "The twin needs its own copy")
assert(#BuildEdit.commit(core, "JunkCannon", oneCannon) == 2, "The side that fits still goes on")
local sideBeam = BuildEdit.add(core, "JunkBeam", { parent = 1, snap = 3 })
local sideSpots = MechLayout.place(sideBeam)
local across = BuildEdit.plan(sideBeam, sideSpots, "JunkBeam", { parent = 1, snap = 1 }, 0, false, plenty)
assert(across[1].blocked == "Another part is in the way")
assert(not BuildEdit.plan(sideBeam, sideSpots, "JunkBeam", { parent = 1, snap = 1 }, 1, false, plenty)[1].blocked)
assert(BuildEdit.commit(sideBeam, "JunkBeam", across) == sideBeam, "A blocked part changes nothing")
local tower = core
for _ = 1, 5 do
	tower = BuildEdit.add(tower, "JunkFrame", { parent = #tower, snap = 1 })
end
local tooTall = BuildEdit.plan(tower, MechLayout.place(tower), "JunkFrame", { parent = 6, snap = 1 }, 0, false, plenty)
assert(tooTall[1].blocked == "That makes the mech bigger than 120 studs")
local full = core
while #full < BuildRules.MAX_PARTS do
	full = BuildEdit.add(full, "JunkFrame", BuildEdit.freeSnaps(full)[1])
end
local noRoom = BuildEdit.plan(full, MechLayout.place(full), "JunkPlate", BuildEdit.freeSnaps(full)[1], 0, false, plenty)
assert(noRoom[1].blocked == "A mech can have at most 40 parts")

-- A leg on the side of a mech gets a twin that stands the same way up.
for _, id in { "JunkSpiderLeg", "JunkQuadLeg" } do
	local steps = BuildEdit.plan(core, MechLayout.place(core), id, { parent = 1, snap = 3 }, 0, true, plenty)
	local legged = BuildEdit.commit(core, id, steps)
	local layout = MechLayout.place(legged)
	assert(#legged == 3 and layout[2].up.y == 1 and layout[3].up.y == 1, `A mirrored {id} stands on its head`)
	assert(layout[2].position.x == -layout[3].position.x and layout[2].position.y == layout[3].position.y)
end

-- Thousands of mirrored edits: whenever the other side has a matching snap, the two new parts are mirror images
-- of each other, and they come off together again.
local mirroredBuild = core
local pairsMade = 0
for _ = 1, 3000 do
	local at = BuildEdit.freeSnaps(mirroredBuild)
	local layout = MechLayout.place(mirroredBuild)
	if #at > 0 and math.random() < 0.7 then
		local id = ids[math.random(#ids)]
		local steps = BuildEdit.plan(mirroredBuild, layout, id, at[math.random(#at)], math.random(0, 3), true, plenty)
		local fits = true
		for _, step in steps do
			fits = fits and not step.blocked
		end
		if fits then
			mirroredBuild = BuildEdit.commit(mirroredBuild, id, steps)
			layout = MechLayout.place(mirroredBuild)
			local last = #mirroredBuild
			if #steps == 2 then
				pairsMade += 1
				assert(BuildEdit.twin(mirroredBuild, layout, last) == last - 1, `{id} didn't land opposite its twin`)
				local low, high = MechLayout.bounds({ mirroredBuild[last] }, { layout[last] })
				local twinLow, twinHigh = MechLayout.bounds({ mirroredBuild[last - 1] }, { layout[last - 1] })
				assert(
					math.abs(low.x + twinHigh.x) < 1e-6 and math.abs(high.x + twinLow.x) < 1e-6,
					"A twin is out of line"
				)
				assert(
					math.abs(low.y - twinLow.y) < 1e-6 and math.abs(high.y - twinHigh.y) < 1e-6,
					"A twin is out of line"
				)
				assert(
					math.abs(low.z - twinLow.z) < 1e-6 and math.abs(high.z - twinHigh.z) < 1e-6,
					"A twin is out of line"
				)
				assert(not MechLayout.overlaps({ mirroredBuild[last] }, { layout[last] }, id, layout[last - 1]))
			end
		end
	else
		local index = math.random(#mirroredBuild)
		local twin = BuildEdit.twin(mirroredBuild, layout, index)
		local before = #mirroredBuild
		mirroredBuild = BuildEdit.remove(mirroredBuild, index, twin)
		assert(index == 1 or #mirroredBuild <= before - (if twin then 2 else 1))
	end
	assert(#mirroredBuild <= BuildRules.MAX_PARTS)
	for _, problem in BuildRules.problems(mirroredBuild, plenty) do
		-- A mirrored ability part is two of them, which the builder then asks the player to fix.
		local isChoice = string.find(problem, "A mech needs a ", 1, true)
			or string.find(problem, "one ability part", 1, true)
		assert(isChoice, `A mirrored edit broke the build: {problem}`)
	end
end
assert(pairsMade > 100, "The mirror hardly ever found the other side")
print("ok: removing branches, rebuilding, turns, pointing, mirroring, blocked parts and 8000 random edits")
