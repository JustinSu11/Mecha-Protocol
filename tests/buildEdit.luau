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

-- Builds are made on the grid, like Robocraft's cubes. Taking off a frame also takes off what only it held: the
-- leg under it. The old build stays as it was.
local starter = StarterKit.build
assert(BuildRules.onGrid(starter) and #starter == 9)
local rightFrame = assert(find(starter, "JunkFrame", 1, 0, 0))
local oneLeg = BuildEdit.remove(starter, rightFrame)
assert(#oneLeg == 7 and #starter == 9, "The leg under the frame should go with it")
assert(find(oneLeg, "JunkLeg", -1, -1, 0) and not find(oneLeg, "JunkLeg", 1, -1, 0))
assert(#BuildEdit.remove(starter, 1) == 9, "The CPU can't be removed")
-- Every part still leads back to the CPU through its parent, which comes first.
for index, placed in oneLeg do
	assert(index == 1 or (placed.parent and placed.parent < index), "A part hangs from a later part")
end

-- Putting the same parts back makes it valid again.
local rebuilt = BuildEdit.add(oneLeg, "JunkFrame", { cell = cell(1, 0, 0), face = 4 })
rebuilt = BuildEdit.add(rebuilt, "JunkLeg", { cell = cell(1, -1, 0), face = 2 })
assert(#BuildRules.problems(rebuilt, StarterKit.owned) == 0 and #MechLayout.problems(rebuilt) == 0)

-- A frame between two others holds on, like a cube in Robocraft: a part only falls off once nothing holds it.
local bridge: BuildRules.Build = { { id = "JunkCpu" } }
for _, at in { { 1, 0, 0, 4 }, { 2, 0, 0, 4 }, { 2, 0, 1, 6 }, { 1, 0, 1, 3 }, { 0, 0, 1, 3 } } do
	bridge = BuildEdit.add(bridge, "JunkFrame", { cell = cell(at[1], at[2], at[3]), face = at[4] })
end
assert(#bridge == 6, "A ring of frames should all go on")
local cut = BuildEdit.remove(bridge, assert(find(bridge, "JunkFrame", 1, 0, 0)))
assert(#cut == 5, "The ring is still held from the other end")

-- A full turn is no turn, so it isn't stored.
local core: BuildRules.Build = { { id = "JunkCpu" } }
local onRight: BuildEdit.Snap = { cell = cell(1, 0, 0), face = 4 }
assert(BuildEdit.add(core, "JunkCannon", onRight, 4)[2].turn == nil)
assert(BuildEdit.add(core, "JunkCannon", onRight, 5)[2].turn == 1)

-- Pointing at a side of a part gives the cell next to that side.
local onCpu = BuildEdit.targetAt(core, 1, { x = 10, y = 3, z = 2 }, { x = 1, y = 0, z = 0 })
assert(onCpu and onCpu.face == 4 and onCpu.cell.x == 1 and onCpu.cell.y == 0 and onCpu.cell.z == 0)
local onTop = BuildEdit.targetAt(core, 1, { x = 2, y = 10, z = -5 }, { x = 0, y = 1, z = 0 })
assert(onTop and onTop.face == 1 and onTop.cell.y == 1)
-- A plate fills only the front of its cell. Pointing at it gives the cell past it, and nothing holds a part there.
local plate = assert(find(starter, "JunkPlate", 0, 0, -1))
local spots = MechLayout.place(starter)
local front = spots[plate].position.z - 2
local pastPlate = BuildEdit.targetAt(starter, plate, { x = 3, y = 2, z = front }, { x = 0, y = 0, z = -1 })
assert(pastPlate and pastPlate.face == 5 and pastPlate.cell.z == -2)
local onPlate = BuildEdit.plan(starter, spots, "JunkFrame", pastPlate, 0, false, plenty)
assert(onPlate[1].blocked == "Nothing holds it there. Put it on a frame or the CPU")

-- With the mirror on, a part on one side comes with its twin on the other.
local coreSpots = MechLayout.place(core)
local pair = BuildEdit.plan(core, coreSpots, "JunkCannon", onRight, 0, true, plenty)
assert(#pair == 2 and pair[2].at.face == 3 and pair[2].at.cell.x == -1 and not pair[1].blocked and not pair[2].blocked)
-- Both barrels point forward, so one of the two cannons hangs upside down.
assert(pair[1].spot.back.z == 1 and pair[2].spot.back.z == 1)
assert(math.abs(pair[1].spot.position.x + pair[2].spot.position.x) < 1e-6)
local armed = BuildEdit.commit(core, "JunkCannon", pair)
assert(#armed == 3)
local armedSpots = MechLayout.place(armed)
assert(BuildEdit.twin(armed, armedSpots, 2) == 3 and BuildEdit.twin(armed, armedSpots, 3) == 2)
assert(BuildEdit.twin(armed, armedSpots, 1) == nil, "The CPU sits in the middle")
assert(#BuildEdit.remove(armed, 2, 3) == 1, "A part and its twin come off together")
-- A spot in the middle is its own mirror image, and without the mirror there is never a twin.
local middle: BuildEdit.Snap = { cell = cell(0, 1, 0), face = 1 }
assert(#BuildEdit.plan(core, coreSpots, "JunkFrame", middle, 0, true, plenty) == 1)
assert(#BuildEdit.plan(core, coreSpots, "JunkCannon", onRight, 0, false, plenty) == 1)
assert(BuildEdit.mirrorSnap({ cell = cell(0, 0, -1), face = 5 }) == nil)
-- The mirror line moves in half cells. One step right puts it on the side between the CPU and the cell beside it.
local moved = BuildEdit.mirrorSnap({ cell = cell(3, 0, 0), face = 4 }, 1)
assert(moved and moved.cell.x == -2 and moved.face == 3, "One half cell right, the cell three over mirrors two over")
assert(BuildEdit.mirrorSnap({ cell = cell(1, 1, 0), face = 1 }, 2) == nil, "A cell on the moved line is its own mirror")
local wide: BuildRules.Build = {
	{ id = "JunkCpu" },
	{ id = "JunkFrame", cell = cell(1, 0, 0), face = 4 },
	{ id = "JunkFrame", cell = cell(2, 0, 0), face = 4 },
	{ id = "JunkFrame", cell = cell(-1, 0, 0), face = 3 },
}
local wideSpots = MechLayout.place(wide)
assert(
	BuildEdit.twin(wide, wideSpots, 3, 1) == 4 and BuildEdit.twin(wide, wideSpots, 2, 1) == nil,
	"A frame mirrors a frame only"
)
assert(BuildEdit.twin(wide, wideSpots, 3) == nil, "Without the moved line, the far frame has no twin")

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
local tower = core
for height = 1, 5 do
	tower = BuildEdit.add(tower, "JunkFrame", { cell = cell(0, height, 0), face = 1 })
end
assert(#tower == 6, "Six cubes make a mech 120 studs tall")
local tooTall =
	BuildEdit.plan(tower, MechLayout.place(tower), "JunkFrame", { cell = cell(0, 6, 0), face = 1 }, 0, false, plenty)
assert(tooTall[1].blocked == "That makes the mech bigger than 120 studs")
local full = core
local free = 0
while #full < BuildRules.MAX_PARTS do
	free += 1
	local x, z = (free - 1) % 5 - 2, (free - 1) // 5 % 5 - 2
	local y = (free - 1) // 25
	if x == 0 and y == 0 and z == 0 then
		continue
	end
	local below = if y > 0 then { cell = cell(x, y, z), face = 1 } else nil
	full = BuildEdit.add(full, "JunkFrame", below or { cell = cell(x, y, z), face = if z < 0 then 5 else 6 })
	if free > 200 then
		break
	end
end
assert(#full == BuildRules.MAX_PARTS, `Only {#full} frames fit`)
local noRoom =
	BuildEdit.plan(full, MechLayout.place(full), "JunkPlate", { cell = cell(3, 0, 0), face = 4 }, 0, false, plenty)
assert(noRoom[1].blocked == "A mech can have at most 100 parts")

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

-- Thousands of random edits never leave a loose part or two parts in one cell.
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
		build = BuildEdit.remove(build, math.random(#build))
	end
	local _, dropped = MechLayout.tidy(build)
	assert(dropped == 0, "An edit left a loose part or two parts in one cell")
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
for turnNumber = 1, 3000 do
	-- The mirror line moves in half cells, as [ and ] do: it stays put for a while, then steps.
	local line = math.floor(turnNumber / 600) - 2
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
			local mirrorX = 2 * 10 * line
			assert(
				math.abs(low.x + twinHigh.x - mirrorX) < 1e-6 and math.abs(high.x + twinLow.x - mirrorX) < 1e-6,
				"A twin is out of line"
			)
			assert(math.abs(low.y - twinLow.y) < 1e-6 and math.abs(high.y - twinHigh.y) < 1e-6, "A twin is out of line")
		end
	else
		local index = math.random(#mirroredBuild)
		local twin = BuildEdit.twin(mirroredBuild, layout, index, line)
		local before = #mirroredBuild
		mirroredBuild = BuildEdit.remove(mirroredBuild, index, twin)
		assert(index == 1 or #mirroredBuild <= before - (if twin then 2 else 1))
	end
	assert(#mirroredBuild <= BuildRules.MAX_PARTS)
	local _, dropped = MechLayout.tidy(mirroredBuild)
	assert(dropped == 0, "A mirrored edit left a loose part")
end
-- With the line off the middle, many twins land in taken cells: 80 runs made 80 to 170 pairs.
assert(pairsMade > 40, `The mirror hardly ever found the other side: {pairsMade}`)
print("ok: grid edits, what falls off, turns, pointing at sides, mirroring, blocked parts and 6000 random edits")
