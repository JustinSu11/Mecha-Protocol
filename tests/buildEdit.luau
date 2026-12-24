--!strict
local BuildEdit = require("../src/shared/BuildEdit")
local BuildRules = require("../src/shared/BuildRules")
local LoadTestBuild = require("../src/shared/LoadTestBuild")
local MechLayout = require("../src/shared/MechLayout")
local Parts = require("../src/shared/Parts")
local StarterKit = require("../src/shared/StarterKit")

local plenty: { [string]: number } = {}
local ids: { string } = {}
for id in Parts.list do
	plenty[id] = 1000
	table.insert(ids, id)
end
table.sort(ids)

local function cell(x: number, y: number, z: number): MechLayout.Cell
	return { x = x, y = y, z = z }
end
local function find(build: BuildRules.Build, id: string, x: number, y: number, z: number): number?
	for index, placed in build do
		local c = placed.cell
		if placed.id == id and c and c.x == x and c.y == y and c.z == z then
			return index
		end
	end
	return nil
end

local function count(list: { [number]: boolean }): number
	local total = 0
	for _ in list do
		total += 1
	end
	return total
end
-- No two parts share any space, joined or loose. Cells are one wide each way, and some start halfway along another.
local function overlapFree(build: BuildRules.Build): boolean
	local each = MechLayout.cells(build)
	for index, cells in each do
		for other = 1, index - 1 do
			for _, a in cells do
				for _, b in each[other] do
					if math.abs(a.x - b.x) < 1 and math.abs(a.y - b.y) < 1 and math.abs(a.z - b.z) < 1 then
						return false
					end
				end
			end
		end
	end
	return true
end

-- Builds are made on the grid, like Robocraft's cubes. Taking off a frame leaves the leg under it where it was, loose,
-- as Robocraft's garage did with cubes that weren't connected. The old build stays as it was.
local starter = StarterKit.build
assert(BuildRules.onGrid(starter) and #starter == 9)
local rightFrame = assert(find(starter, "JunkFrame", 1, 0, 0))
local withLoose = BuildEdit.remove(starter, rightFrame)
assert(#withLoose == 8 and #starter == 9, "Only the frame comes off")
local hanging = assert(find(withLoose, "JunkLeg", 2, -2, 0), "The leg stays where it was")
assert(count(BuildEdit.loose(withLoose)) == 1 and BuildEdit.loose(withLoose)[hanging], "Only that leg is loose")
assert(#MechLayout.problems(withLoose) > 0, "A mech with a loose part isn't ready")
-- Saving takes the loose leg off.
local oneLeg = BuildEdit.joined(withLoose)
assert(#oneLeg == 7 and not find(oneLeg, "JunkLeg", 2, -2, 0) and #BuildEdit.joined(starter) == 9)
-- Putting the frame back joins the leg again, with nothing lost.
local again = BuildEdit.add(withLoose, "JunkFrame", { cell = cell(1, 0, 0), face = 4 })
assert(#again == 9 and count(BuildEdit.loose(again)) == 0 and #MechLayout.problems(again) == 0)
-- The first block comes off like any other. What it held falls into three pieces, and the top one, a frame and the
-- cannon, has the most Power. Putting the block back joins all of them again.
local hollow = BuildEdit.remove(starter, 1)
assert(#hollow == 8 and count(BuildEdit.loose(hollow)) == 6, "The strongest piece is the mech")
assert(#BuildEdit.joined(hollow) == 2)
local filled = BuildEdit.add(hollow, "JunkFrame", { cell = cell(-1, -1, 0), face = 1 })
assert(#filled == 9 and count(BuildEdit.loose(filled)) == 0 and #MechLayout.problems(filled) == 0)
-- Only the last block stays, because nothing could be built on what is left without it.
local armedBlock: BuildRules.Build = {
	{ id = "JunkFrame", cell = cell(-1, -1, 0), face = 1 },
	{ id = "JunkCannon", cell = cell(1, 0, 0), face = 4 },
}
assert(#BuildEdit.remove(armedBlock, 1) == 2, "The last block was removed")
assert(#BuildEdit.remove(armedBlock, 2) == 1, "The cannon on the last block can go")
-- Every part still leads back to the first one through its parent, which comes first.
for index, placed in oneLeg do
	assert(index == 1 or (placed.parent and placed.parent < index), "A part hangs from a later part")
end

-- Putting the same parts back makes it valid again.
local rebuilt = BuildEdit.add(oneLeg, "JunkFrame", { cell = cell(1, 0, 0), face = 4 })
rebuilt = BuildEdit.add(rebuilt, "JunkLeg", { cell = cell(1, -2, 0), face = 2 })
assert(#BuildRules.problems(rebuilt, StarterKit.owned) == 0 and #MechLayout.problems(rebuilt) == 0)

-- A cube between two others holds on, like a cube in Robocraft: a part only falls off once nothing holds it.
local bridge: BuildRules.Build = { { id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 } }
for _, at in { { 1, 0, 0, 4 }, { 2, 0, 0, 4 }, { 2, 0, 1, 6 }, { 1, 0, 1, 3 }, { 0, 0, 1, 3 } } do
	bridge = BuildEdit.add(bridge, "JunkCube", { cell = cell(at[1], at[2], at[3]), face = at[4] })
end
assert(#bridge == 6, "A ring of cubes should all go on")
local cut = BuildEdit.remove(bridge, assert(find(bridge, "JunkCube", 1, 0, 0)))
assert(#cut == 5 and count(BuildEdit.loose(cut)) == 0, "The ring is still held from the other end")

-- A full turn is no turn, so it isn't stored.
local core: BuildRules.Build = { { id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 } }
local onRight: BuildEdit.Snap = { cell = cell(1, 0, 0), face = 4 }
assert(BuildEdit.add(core, "JunkCannon", onRight, 4)[2].turn == nil)
assert(BuildEdit.add(core, "JunkCannon", onRight, 5)[2].turn == 1)

-- Pointing at a side of a part gives the cell next to that side.
local onFrame = BuildEdit.targetAt(core, 1, { x = 10, y = 3, z = 2 }, { x = 1, y = 0, z = 0 })
assert(onFrame and onFrame.face == 4 and onFrame.cell.x == 1 and onFrame.cell.y == 0 and onFrame.cell.z == 0)
local onTop = BuildEdit.targetAt(core, 1, { x = 2, y = 10, z = -5 }, { x = 0, y = 1, z = 0 })
assert(onTop and onTop.face == 1 and onTop.cell.y == 1 and onTop.cell.z == -1, "The frame fills cells -1 and 0")
-- A ram plate fills only the front of its cell. Pointing at it gives the cell past it, and nothing holds a part there.
local plowed = BuildEdit.add(core, "JunkRamPlate", { cell = cell(-1, -1, -2), face = 5 })
local spots = MechLayout.place(plowed)
local front = spots[2].position.z - 4
local pastPlow = BuildEdit.targetAt(plowed, 2, { x = 3, y = 2, z = front }, { x = 0, y = 0, z = -1 })
assert(pastPlow and pastPlow.face == 5 and pastPlow.cell.z == -3)
local onPlow = BuildEdit.plan(plowed, spots, "JunkFrame", pastPlow, 0, false, plenty)
assert(onPlow[1].blocked == "Nothing holds it there. Put it on a square side of a cube or a frame")

-- With the mirror on, a part on one side comes with its twin on the other.
local coreSpots = MechLayout.place(core)
local pair = BuildEdit.plan(core, coreSpots, "JunkCannon", onRight, 0, true, plenty)
assert(#pair == 2 and pair[2].at.face == 3 and pair[2].at.cell.x == -2 and not pair[1].blocked and not pair[2].blocked)
-- Both barrels point forward, so one of the two cannons hangs upside down.
assert(pair[1].spot.back.z == 1 and pair[2].spot.back.z == 1)
assert(math.abs(pair[1].spot.position.x + pair[2].spot.position.x) < 1e-6)
local armed = BuildEdit.commit(core, "JunkCannon", pair)
assert(#armed == 3)
local armedSpots = MechLayout.place(armed)
assert(BuildEdit.twin(armed, armedSpots, 2) == 3 and BuildEdit.twin(armed, armedSpots, 3) == 2)
assert(BuildEdit.twin(armed, armedSpots, 1) == nil, "The first frame sits in the middle")
assert(#BuildEdit.remove(armed, 2, 3) == 1, "A part and its twin come off together")
-- A gun points forward as soon as it is put on, on every side where one of its turns does (Justin, 2026-12-23). That is
-- every gun and repair beam on the left, right, top and bottom, and a mortar or a drone on any side but front and back.
local pointed = 0
for id, part in Parts.list do
	for face = 1, if part.gun then 6 else 0 do
		local canPoint = false
		for turns = 0, 3 do
			canPoint = canPoint or MechLayout.gridSpot(id, cell(0, 0, 0), face, turns).back.z == 1
		end
		if canPoint and MechLayout.goesOn(id, face) then
			pointed += 1
			-- The cell next to the frame, which fills cells -1 and 0 each way.
			local out = MechLayout.faceOut(face)
			local at = { cell = cell(math.min(out.x * 2, 1), math.min(out.y * 2, 1), 0), face = face }
			local step = BuildEdit.plan(core, coreSpots, id, at, 0, false, plenty)[1]
			assert(step.spot.back.z == 1, `{id} on side {face} doesn't start out pointing forward`)
			local placed = BuildEdit.commit(core, id, { step })
			assert(MechLayout.place(placed)[2].back.z == 1, `{id} on side {face} doesn't stay pointing forward`)
		end
	end
end
assert(pointed > 500, `Only {pointed} guns and sides were checked`)
-- Turning it once points it up on the left as on the right, then back, then down.
local onLeft: BuildEdit.Snap = { cell = cell(-2, 0, 0), face = 3 }
for turns, way in { { y = -1, z = 0 }, { y = 0, z = -1 }, { y = 1, z = 0 } } do
	for _, at in { onRight, onLeft } do
		local back = BuildEdit.plan(core, coreSpots, "JunkCannon", at, turns, false, plenty)[1].spot.back
		assert(back.y == way.y and back.z == way.z, `Side {at.face}, turned {turns} times: {back.y}, {back.z}`)
	end
end
-- Picking up a placed gun and putting it on again keeps the way it points.
for _, id in { "JunkCannon", "JunkRepairBeam", "JunkMortar", "JunkDrone", "JunkLeg", "JunkCube" } do
	for face = 1, 6 do
		for stored = 0, 3 do
			local turns = BuildEdit.turnOn(id, face, stored)
			assert(BuildEdit.turnOn(id, face, turns) == stored, `{id} on side {face} loses turn {stored}`)
		end
	end
end
-- A saved gun without a turn keeps pointing the way it did.
local before = MechLayout.place({ core[1], { id = "JunkCannon", cell = cell(-2, 0, 0), face = 3 } })
assert(before[2].back.z == -1, "A saved gun turned around")
-- A spot in the middle is its own mirror image, and without the mirror there is never a twin.
local middle: BuildEdit.Snap = { cell = cell(-1, 1, 0), face = 1 }
assert(#BuildEdit.plan(core, coreSpots, "JunkFrame", middle, 0, true, plenty) == 1)
assert(#BuildEdit.plan(core, coreSpots, "JunkCannon", onRight, 0, false, plenty) == 1)
-- The mirror runs between cells -1 and 0, so a cube is never its own mirror image there.
local nextTo = BuildEdit.mirrorSnap({ cell = cell(0, 0, -3), face = 5 })
assert(nextTo and nextTo.cell.x == -1, "Cell 0 mirrors cell -1")
-- The mirror line moves in half cells. One step right puts it through the middle of cell 0.
assert(
	BuildEdit.mirrorSnap({ cell = cell(0, 0, -3), face = 5 }, 1) == nil,
	"A cell on the moved line is its own mirror"
)
local moved = BuildEdit.mirrorSnap({ cell = cell(3, 0, 0), face = 4 }, 1)
assert(moved and moved.cell.x == -3 and moved.face == 3, "One half cell right, cell 3 mirrors cell -3")
local wide: BuildRules.Build = {
	{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 },
	{ id = "JunkCube", cell = cell(1, 0, 0), face = 4 },
	{ id = "JunkCube", cell = cell(2, 0, 0), face = 4 },
	{ id = "JunkCube", cell = cell(-2, 0, 0), face = 3 },
}
local wideSpots = MechLayout.place(wide)
assert(
	BuildEdit.twin(wide, wideSpots, 3, 1) == 4 and BuildEdit.twin(wide, wideSpots, 2, 1) == nil,
	"A cube mirrors a cube only"
)
assert(BuildEdit.twin(wide, wideSpots, 3) == nil, "Without the moved line, the far cube has no twin")

-- What stops a part: no copies left, something in the way, the size limit and the part limit.
local oneCannon = BuildEdit.plan(core, coreSpots, "JunkCannon", onRight, 0, true, { JunkCannon = 1 })
assert(not oneCannon[1].blocked and oneCannon[2].blocked == "No Scrapshot left", "The twin needs its own copy")
assert(#BuildEdit.commit(core, "JunkCannon", oneCannon) == 2, "The side that fits still goes on")
-- Scrap Frames are free, so owning none still leaves plenty.
assert(not BuildEdit.plan(core, coreSpots, "JunkFrame", middle, 0, false, {})[1].blocked)
local topped = BuildEdit.add(core, "JunkFrame", middle)
local inTheWay = BuildEdit.plan(topped, MechLayout.place(topped), "JunkFrame", middle, 0, false, plenty)
assert(inTheWay[1].blocked == "Another part is in the way")
assert(BuildEdit.commit(topped, "JunkFrame", inTheWay) == topped, "A blocked part changes nothing")
-- Cubes on top of a 20-stud frame, 10 studs each: 31 of them make a mech 330 studs tall, which is 33 cubes, the limit.
local tower = core
for height = 1, 31 do
	tower = BuildEdit.add(tower, "JunkCube", { cell = cell(0, height, 0), face = 1 })
end
assert(#tower == 32, "31 cubes on the frame make a mech 330 studs tall")
local tooTall =
	BuildEdit.plan(tower, MechLayout.place(tower), "JunkCube", { cell = cell(0, 32, 0), face = 1 }, 0, false, plenty)
assert(tooTall[1].blocked == "That makes the mech bigger than 330 studs")
local full = LoadTestBuild()
assert(#full == BuildRules.MAX_PARTS, `Only {#full} parts fit`)
local fullSpots = MechLayout.place(full)
local _, fullTaken = MechLayout.cells(full)
local room: BuildEdit.Snap? = nil
for index, placed in full do
	if not room and MechLayout.holds(placed.id) then
		local c = (MechLayout.cells(full))[index][1]
		for face = 1, 6 do
			local out = MechLayout.faceOut(face)
			local next = cell(c.x + out.x, c.y + out.y, c.z + out.z)
			if not room and not fullTaken[MechLayout.cellKey(next)] then
				room = { cell = next, face = face }
			end
		end
	end
end
local noRoom = BuildEdit.plan(full, fullSpots, "JunkCube", assert(room), 0, false, plenty)
assert(noRoom[1].blocked == "A mech can have at most 400 parts", noRoom[1].blocked)

-- A leg on the side of a mech gets a twin that stands the same way up.
for _, id in { "JunkSpiderLeg", "JunkQuadLeg" } do
	local steps = BuildEdit.plan(core, coreSpots, id, onRight, 0, true, plenty)
	local legged = BuildEdit.commit(core, id, steps)
	local layout = MechLayout.place(legged)
	assert(#legged == 3 and layout[2].up.y == 1 and layout[3].up.y == 1, `A mirrored {id} stands on its head`)
	assert(layout[2].position.x == -layout[3].position.x and layout[2].position.y == layout[3].position.y)
end

-- Every free side next to a part that holds things, as a builder would point at it.
local function freeSides(build: BuildRules.Build): { BuildEdit.Snap }
	local each, taken = MechLayout.cells(build)
	local sides: { BuildEdit.Snap } = {}
	for index, placed in build do
		if MechLayout.holds(placed.id) then
			for _, c in each[index] do
				for face = 1, 6 do
					local out = MechLayout.faceOut(face)
					local next = cell(c.x + out.x, c.y + out.y, c.z + out.z)
					if not taken[MechLayout.cellKey(next)] then
						table.insert(sides, { cell = next, face = face })
					end
				end
			end
		end
	end
	return sides
end

-- Whether nothing else would hold parts once these are gone.
local function isLast(build: BuildRules.Build, index: number, also: number?): boolean
	for other, placed in build do
		if other ~= index and other ~= also and MechLayout.holds(placed.id) then
			return false
		end
	end
	return true
end

-- Thousands of random edits never lose a part or put two in one cell, and saving always gives a mech in one piece.
local build = StarterKit.build
for _ = 1, 3000 do
	local sides = freeSides(build)
	if #sides > 0 and math.random() < 0.6 then
		local id = ids[math.random(#ids)]
		local at = sides[math.random(#sides)]
		local steps = BuildEdit.plan(build, MechLayout.place(build), id, at, math.random(0, 3), false, plenty)
		local before = #build
		build = BuildEdit.commit(build, id, steps)
		assert((#build == before + 1) == (steps[1].blocked == nil), "A part that fit didn't go on")
	else
		local index, before, old = math.random(#build), #build, build
		build = BuildEdit.remove(build, index)
		assert(#build == before - (if isLast(old, index) then 0 else 1), "Taking one part off took others with it")
	end
	assert(overlapFree(build), "Two parts are in one cell")
	local joined, dropped = MechLayout.tidy(build)
	assert(dropped == count(BuildEdit.loose(build)), "The loose parts aren't the ones that nothing holds")
	assert(#BuildEdit.joined(build) == #joined and count(BuildEdit.loose(joined)) == 0)
	for _, problem in BuildRules.problems(build, plenty) do
		-- What the mech carries is up to the player. Only how its parts hang together must never break.
		local isChoice = string.find(problem, "A mech needs a ", 1, true)
			or string.find(problem, "one ability part", 1, true)
		assert(isChoice, `An edit broke the build: {problem}`)
	end
end

-- Thousands of mirrored edits: the two new parts are mirror images of each other, and they come off together.
local mirroredBuild = core
local pairsMade = 0
-- Four builds, because one that keeps falling apart makes few pairs.
for turnNumber = 1, 12000 do
	if turnNumber % 3000 == 1 then
		mirroredBuild = core
	end
	-- The mirror line moves in half cells, as [ and ] do: it stays put for a while, then steps.
	local line = math.floor((turnNumber - 1) % 3000 / 600) - 2
	local sides = freeSides(mirroredBuild)
	local layout = MechLayout.place(mirroredBuild)
	if #sides > 0 and math.random() < 0.7 then
		local id = ids[math.random(#ids)]
		local steps =
			BuildEdit.plan(mirroredBuild, layout, id, sides[math.random(#sides)], math.random(0, 3), true, plenty, line)
		local fits = true
		for _, step in steps do
			fits = fits and not step.blocked
		end
		if fits and #steps == 2 then
			mirroredBuild = BuildEdit.commit(mirroredBuild, id, steps)
			layout = MechLayout.place(mirroredBuild)
			pairsMade += 1
			local a, b = nil, nil
			for index, spot in layout do
				local placed = mirroredBuild[index]
				if placed.id == id and spot.position.x == steps[1].spot.position.x then
					if spot.position.y == steps[1].spot.position.y and spot.position.z == steps[1].spot.position.z then
						a = index
					end
				end
			end
			assert(a, `{id} didn't go on`)
			b = BuildEdit.twin(mirroredBuild, layout, a, line)
			assert(b, `{id} didn't land opposite its twin`)
			local low, high = MechLayout.bounds({ mirroredBuild[a] }, { layout[a] })
			local twinLow, twinHigh = MechLayout.bounds({ mirroredBuild[b] }, { layout[b] })
			local mirrorX = MechLayout.CELL * line
			assert(
				math.abs(low.x + twinHigh.x - mirrorX) < 1e-6 and math.abs(high.x + twinLow.x - mirrorX) < 1e-6,
				"A twin is out of line"
			)
			assert(math.abs(low.y - twinLow.y) < 1e-6 and math.abs(high.y - twinHigh.y) < 1e-6, "A twin is out of line")
		end
	else
		local index = math.random(#mirroredBuild)
		local twin = BuildEdit.twin(mirroredBuild, layout, index, line)
		local old, before = mirroredBuild, #mirroredBuild
		mirroredBuild = BuildEdit.remove(mirroredBuild, index, twin)
		local gone = if isLast(old, index, twin) then 0 elseif twin then 2 else 1
		assert(#mirroredBuild == before - gone, "Only the pair comes off")
	end
	assert(#mirroredBuild <= BuildRules.MAX_PARTS)
	assert(overlapFree(mirroredBuild), "A mirrored edit put two parts in one cell")
end
-- With the line off the middle, many twins land in taken cells: one build makes 40 to 260 pairs, and 40 is what stopped a check once.
assert(pairsMade > 160, `The mirror hardly ever found the other side: {pairsMade}`)
-- Shaped cubes hold other parts on every side but their slanted ones, as in Robocraft, where an edge connects on 4 sides,
-- a corner with a square base on 3 and an inner on all it has (https://wikiwiki.jp/robocraftjp/Chassis).
local function blockedOn(build: BuildRules.Build, id: string, x: number, y: number, z: number, face: number): string?
	return BuildEdit.plan(build, MechLayout.place(build), id, { cell = cell(x, y, z), face = face }, 0, false, plenty)[1].blocked
end
local slope = BuildEdit.add(
	{ { id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 } },
	"JunkSlope",
	{ cell = cell(0, 1, 0), face = 1 }
)
assert(#slope == 2, "A slope goes on the frame")
assert(blockedOn(slope, "JunkCube", 0, 1, 1, 6) == nil, "A slope holds a cube on its back")
assert(blockedOn(slope, "JunkCube", 0, 2, 0, 1) ~= nil, "A slope holds nothing on its slanted top")
assert(blockedOn(slope, "JunkCube", 1, 1, 0, 4) == nil, "A slope holds a cube on its right triangle")
assert(blockedOn(slope, "JunkCube", -1, 1, 0, 3) == nil, "A slope holds a cube on its left triangle")
assert(blockedOn(slope, "JunkCube", 0, 1, -1, 5) ~= nil, "A slope holds nothing in front")
local turned = BuildEdit.add(
	{ { id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 } },
	"JunkSlope",
	{ cell = cell(0, 1, 0), face = 1 },
	1
)
local turnedBack = MechLayout.place(turned)[2].back
local behind = cell(turnedBack.x, 1 + turnedBack.y, turnedBack.z)
assert(blockedOn(turned, "JunkCube", behind.x, behind.y, behind.z, MechLayout.faceAlong(turnedBack)) == nil)
assert(turnedBack.z ~= 1, "A quarter turn turns the slope's back")
assert(blockedOn(
	turned,
	"JunkCube",
	-turnedBack.x,
	1,
	-turnedBack.z,
	MechLayout.faceAlong({
		x = -turnedBack.x,
		y = 0,
		z = -turnedBack.z,
	})
) ~= nil, "A turned slope holds nothing on its low side")
local inner = BuildEdit.add(
	{ { id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 } },
	"JunkInnerCorner",
	{ cell = cell(0, 1, 0), face = 1 }
)
assert(blockedOn(inner, "JunkCube", 0, 1, 1, 6) == nil and blockedOn(inner, "JunkCube", 1, 1, 0, 4) == nil)
assert(blockedOn(inner, "JunkCube", 0, 1, -1, 5) == nil and blockedOn(inner, "JunkCube", -1, 1, 0, 3) == nil)
assert(blockedOn(inner, "JunkCube", 0, 2, 0, 1) ~= nil, "An inner corner holds nothing on its slanted top")
-- Where each piece holds, as left, right, front, back and top. The rest of a corner and a pyramid is slanted.
local ends = { { -1, 1, 0, 3 }, { 1, 1, 0, 4 }, { 0, 1, -1, 5 }, { 0, 1, 1, 6 }, { 0, 2, 0, 1 } }
local holding = {
	JunkCorner = { false, true, false, true, false },
	JunkPoint = { false, true, false, true, false },
	JunkCutCorner = { true, true, true, true, true },
	JunkRoundSlope = { true, true, false, true, false },
	JunkRoundCorner = { false, true, false, true, false },
	JunkRoundInner = { true, true, true, true, true },
	JunkHollowSlope = { true, true, false, true, false },
	JunkHollowCorner = { false, true, false, true, false },
	JunkHollowInner = { true, true, true, true, true },
	JunkCone = { false, true, false, true, false },
	JunkPyramid = { false, false, false, false, false },
	JunkRodElbow = { false, false, false, true, false },
	JunkRodHub = { true, true, true, true, true },
}
for id, wanted in holding do
	local one = BuildEdit.add(
		{ { id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 } },
		id,
		{ cell = cell(0, 1, 0), face = 1 }
	)
	for place, side in ends do
		local held = blockedOn(one, "JunkCube", side[1], side[2], side[3], side[4]) == nil
		assert(held == wanted[place], `{id} on side {side[4]}: {held}`)
	end
end
-- A rod reaches 2, 3 or 5 cells, as in Robocraft, and holds only at its far end. Without the rod, a cube there stays, loose.
for id, long in { JunkShortRod = 2, JunkRod = 3, JunkLongRod = 5 } do
	local rod = BuildEdit.add(
		{ { id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 } },
		id,
		{ cell = cell(0, 1, 0), face = 1 }
	)
	for up = 1, long do
		assert(blockedOn(rod, "JunkCube", 1, up, 0, 4) ~= nil, `{id} holds a cube on its side`)
	end
	local far = BuildEdit.add(rod, "JunkCube", { cell = cell(0, long + 1, 0), face = 1 })
	assert(#far == 3 and MechLayout.place(far)[3].position.y == 10 + long * 10 + 5, `{id} isn't {long} cells long`)
	local cut = BuildEdit.remove(far, 2)
	assert(#cut == 2 and count(BuildEdit.loose(cut)) == 1, "Without its rod, the cube stays and is loose")
	-- Lying down, it reaches out to the side.
	local out = BuildEdit.add(
		{ { id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 } },
		id,
		{ cell = cell(1, 0, 0), face = 4 }
	)
	assert(blockedOn(out, "JunkCube", long + 1, 0, 0, 4) == nil, `{id} lying down holds nothing at its end`)
end
-- A cube that touches a slope's slanted side isn't joined to it, so breaking the frame under it doesn't hold it up.
local touching = BuildEdit.add(slope, "JunkCube", { cell = cell(0, 1, -1), face = 1 })
local links = MechLayout.links(touching)
assert(not table.find(links[2], 3) and table.find(links[3], 1), "A cube was joined to a slanted side")

-- A click that can't add anything is refused with the reason, so the builder can say it and make the Failure sound.
local overlap = BuildEdit.plan(core, coreSpots, "JunkCube", { cell = cell(0, 0, 0), face = 4 }, 0, false, plenty)
assert(BuildEdit.refusal(overlap) == "Another part is in the way")
local none = BuildEdit.plan(core, coreSpots, "JunkCannon", onRight, 0, false, {})
assert(BuildEdit.refusal(none) == `No {Parts.list.JunkCannon.name} left`)
assert(BuildEdit.refusal(pair) == nil)
-- One side of a mirrored pair still goes on, so that click isn't refused.
local half = BuildEdit.plan(core, coreSpots, "JunkCannon", onRight, 0, true, { JunkCannon = 1 })
assert(half[2].blocked and BuildEdit.refusal(half) == nil)
-- Pointing past the last cell of the building space gives no spot, and says why.
local far: BuildRules.Build = { { id = "JunkCube", cell = { x = BuildRules.MAX_CELL, y = 0, z = 0 }, face = 1 } }
local farAt = MechLayout.cellMiddle(cell(BuildRules.MAX_CELL, 0, 0))
local spot, why = BuildEdit.targetAt(far, 1, farAt, { x = 1, y = 0, z = 0 })
assert(spot == nil and why ~= nil, "A spot past the edge was refused without a reason")

-- The mirror's hint goes on after a colon, and the sentences and names after its first letter keep their capitals.
assert(
	BuildEdit.mirrorHint("Nothing holds it there. Put it on a square side of a cube or a frame")
		== "The mirrored side is left out: nothing holds it there. Put it on a square side of a cube or a frame"
)
assert(BuildEdit.mirrorHint("No Rivet Gun left") == "The mirrored side is left out: no Rivet Gun left")

print(
	"ok: grid edits, what falls off, turns, pointing at sides, mirroring, blocked parts, shaped cubes and 15000 random edits"
)
