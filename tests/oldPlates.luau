--!strict
-- Armor plates left the game on 2026-12-22. A save, a shared build or a Black Market pick from before must still
-- work: every mech that was valid stays valid. Plates and blocks a save has copies of just go, since blocks are free.
local BuildEdit = require("../src/shared/BuildEdit")
local BuildRules = require("../src/shared/BuildRules")
local Grades = require("../src/shared/Grades")
local MechLayout = require("../src/shared/MechLayout")
local OldPlates = require("../src/shared/OldPlates")
local Parts = require("../src/shared/Parts")
local SaveRecord = require("../src/shared/SaveRecord")
local StarterKit = require("../src/shared/StarterKit")

local function cell(x: number, y: number, z: number): BuildRules.Cell
	return { x = x, y = y, z = z }
end

local function key(c: BuildRules.Cell?): string
	return if c then `{c.x},{c.y},{c.z}` else "?"
end

for id in Parts.list do
	assert(Parts.jobs[id] ~= "Plate" and not OldPlates.frame(id), `{id} still is a plate`)
end
assert(OldPlates.frame("GodPlate") == "JunkFrame" and not OldPlates.frame("GodRamPlate"), "Ram plates stay")

-- The save of a new player from the day before: its mech opens as today's starter mech, with the paint of its plates.
-- Only the cannon stays where that player had it, 10 studs further forward, because no saved part ever moves.
local yesterday: BuildRules.Build = {
	{ id = "JunkCpu", grid = 10 },
	{ id = "JunkFrame", parent = 1, cell = cell(1, 0, 0), face = 4 },
	{ id = "JunkFrame", parent = 1, cell = cell(-2, -1, 0), face = 3 },
	{ id = "JunkFrame", parent = 1, cell = cell(-1, 1, 0), face = 1 },
	{ id = "JunkPlate", parent = 1, cell = cell(-1, -1, -2), face = 5, paint = { 4, 2, 7 }, finish = 2 },
	{ id = "JunkPlate", parent = 1, cell = cell(0, -1, 1), face = 6 },
	{ id = "JunkLeg", parent = 2, cell = cell(2, -2, 0), face = 2 },
	{ id = "JunkLeg", parent = 3, cell = cell(-3, -2, 0), face = 2 },
	{ id = "JunkCannon", parent = 4, cell = cell(1, 2, 0), face = 4 },
}
local _, fresh = SaveRecord.open(nil, "A", 1000)
local record = assert(fresh)
record.save.builds[1] = yesterday
record.save.owned =
	{ JunkCpu = 1, JunkBeam = 1, JunkLeg = 2, JunkFrame = 1, GodFrame = 2, JunkPlate = 2, JunkCannon = 1 }
record.save.scrap = 100
local status, opened = SaveRecord.open(record, "A", 1000)
assert(status == "ok" and opened, "A save with plates counts as broken")
local save = opened.save
assert(save.scrap == 100, "Plates pay nothing back, because the game has no players yet")
assert(not save.owned.JunkPlate and not save.owned.JunkFrame and not save.owned.GodFrame and save.owned.JunkLeg == 2)
local function boxes(build: BuildRules.Build): string
	local lines: { string } = {}
	for index, spot in MechLayout.place(build) do
		local p = spot.position
		table.insert(lines, `{build[index].id} {p.x} {p.y} {p.z}`)
	end
	table.sort(lines)
	return table.concat(lines, "\n")
end
local expected = table.clone(StarterKit.build)
expected[9] = { id = "JunkCannon", parent = 4, cell = cell(1, 2, 0), face = 4 }
assert(boxes(save.builds[1]) == boxes(expected), "Yesterday's starter mech changed")
assert(#BuildRules.problems(save.builds[1], save.owned) == 0 and #MechLayout.problems(save.builds[1]) == 0)
local isPainted = false
for index, spot in MechLayout.place(save.builds[1]) do
	local placed = save.builds[1][index]
	if spot.position.z == -20 then
		isPainted = placed.paint ~= nil and placed.paint[1] == 4 and placed.finish == 2
	end
end
assert(isPainted, "The front lost its paint")
local _, again = SaveRecord.open(opened, "A", 1000)
assert(again and again.save.scrap == 100, "Opening the save again changed it")

local function count(build: BuildRules.Build): { [string]: number }
	local counts: { [string]: number } = {}
	for _, placed in build do
		counts[placed.id] = (counts[placed.id] or 0) + 1
	end
	return counts
end

-- A plate with something 10 studs in front of it has no room for a frame. Cubes fill its own four cells instead. The one
-- frame is where the CPU was.
local tight: BuildRules.Build = {
	{ id = "JunkCpu", grid = 10 },
	{ id = "JunkCube", cell = cell(-1, 1, -1), face = 1 },
	{ id = "JunkCube", cell = cell(-1, 1, -2), face = 5 },
	{ id = "JunkCube", cell = cell(-1, 1, -3), face = 5 },
	{ id = "JunkCube", cell = cell(-1, 0, -3), face = 2 },
	{ id = "RiotPlate", cell = cell(-1, -1, -2), face = 5 },
}
local eased = assert(MechLayout.read(tight))
assert(count(eased).JunkCube == 8 and count(eased).JunkFrame == 1 and #eased == 9, "Four cubes take the plate's place")

-- Under the CPU a frame would lift the legs off the ground, and so would a cube. The plate only goes.
local low: BuildRules.Build = {
	{ id = "JunkCpu", grid = 10 },
	{ id = "JunkWheel", cell = cell(1, 0, 0), face = 4 },
	{ id = "JunkCannon", cell = cell(-1, 1, 0), face = 1 },
	{ id = "GodPlate", cell = cell(-1, -2, -1), face = 2 },
}
local grounded = assert(MechLayout.read(low))
assert(not Parts.list.GodPlate and not count(grounded).GodPlate)
local lowest = MechLayout.bounds(grounded, MechLayout.place(grounded))
local without = assert(MechLayout.read({ low[1], low[2], low[3] }))
assert(lowest.y >= MechLayout.bounds(without, MechLayout.place(without)).y, "The mech stands on what was a plate")

-- Builds from before the 10-stud grid. Snaps come first, then 20-stud cells.
local snapped = assert(MechLayout.read({
	{ id = "JunkCpu" },
	{ id = "JunkBeam", parent = 1, snap = 2 },
	{ id = "JunkLeg", parent = 2, snap = 1 },
	{ id = "MilitaryPlate", parent = 1, snap = 5 },
	{ id = "JunkLeg", parent = 2, snap = 2 },
	{ id = "JunkCannon", parent = 1, snap = 3 },
}))
assert(BuildRules.onGrid(snapped) and count(snapped).JunkLeg == 2 and count(snapped).JunkCannon == 1)
-- One big cube for the CPU, and one for each plate and frame.
assert(count(snapped).JunkFrame == 2 and #MechLayout.problems(snapped) == 0, "An old mech lost its front")
local coarse = assert(MechLayout.read({
	{ id = "JunkCpu" },
	{ id = "JunkFrame", cell = cell(1, 0, 0), face = 4 },
	{ id = "SiegePlate", cell = cell(1, 0, -1), face = 5 },
	{ id = "JunkLeg", cell = cell(1, -1, 0), face = 2 },
}))
assert(count(coarse).JunkFrame == 3 and count(coarse).JunkLeg == 1 and #coarse == 4)

-- Random mechs. A ram plate fills the same cells as a plate did, so a mech with ram plates in their place was valid
-- with plates. Every other part has to stay exactly where it was, and the mech has to stay as valid.
local random = 7
local function roll(most: number): number
	random = (random * 48271) % 2147483647
	return random % most + 1
end
local pieces =
	{ "JunkFrame", "JunkCube", "JunkCube", "JunkSlope", "JunkRamPlate", "JunkRamPlate", "JunkCannon", "JunkLeg" }
local tried, frames, cubes, gone = 0, 0, 0, 0
for _ = 1, 300 do
	local build = StarterKit.build
	for _ = 1, 30 do
		local at = build[roll(#build)]
		local from, face = at.cell or cell(0, 0, 0), roll(6)
		local out = MechLayout.faceOut(face)
		local far = roll(3)
		local target = { cell = cell(from.x + out.x * far, from.y + out.y * far, from.z + out.z * far), face = face }
		local piece = pieces[roll(#pieces)]
		-- Back then every part started in the cell that was pointed at, so that's how these go on.
		local turn = MechLayout.turned(piece, face, BuildEdit.turnOn(piece, face, roll(4) - 1))
		local _, cells = MechLayout.gridSpot(piece, target.cell, face, turn)
		if
			MechLayout.goesOn(piece, face) and MechLayout.isFree(MechLayout.roomOf((MechLayout.cells(build))), cells)
		then
			local more = BuildEdit.add(build, piece, target, turn)
			build = if next(BuildEdit.loose(more)) then build else more
		end
	end
	local before: BuildRules.Build = {}
	local had: { [string]: number } = {}
	local stays: { [string]: number } = {}
	for index, placed in build do
		local copy = table.clone(placed)
		if placed.id == "JunkRamPlate" then
			copy.id = `{Grades.names[1 + roll(11)]}Plate`
			had[copy.id] = (had[copy.id] or 0) + 1
		else
			local name = `{placed.id} {key(placed.cell)} {placed.face} {placed.turn}`
			stays[name] = (stays[name] or 0) + 1
		end
		before[index] = copy
	end
	if #MechLayout.problems(build) > 0 then
		continue
	end
	tried += 1
	local after = assert(MechLayout.read(before), "A build with plates can't be read")
	assert(#MechLayout.problems(after) == 0, table.concat(MechLayout.problems(after), "\n"))
	local plates = 0
	for _, many in had do
		plates += many
	end
	local more = (count(after).JunkFrame or 0) - (count(before).JunkFrame or 0)
	assert(more >= 0 and more <= plates, `The mech got {more} big blocks for {plates} plates`)
	frames += more
	plates -= more
	local extra = 0
	for _, placed in after do
		local name = `{placed.id} {key(placed.cell)} {placed.face} {placed.turn}`
		if stays[name] and stays[name] > 0 then
			stays[name] -= 1
		elseif placed.id == "JunkCube" then
			extra += 1
		else
			assert(placed.id == "JunkFrame", `{name} came out of nowhere`)
		end
	end
	for name, left in stays do
		assert(left == 0, `{name} moved or went missing`)
	end
	assert(extra % 4 == 0, "Cubes only come four at a time")
	cubes += extra // 4
	gone += plates - extra // 4
end
assert(tried > 100 and frames > 0 and cubes > 0, `Only {tried} mechs, {frames} frames and {cubes} times cubes`)
print(`ok: plates turned into {frames} frames, {cubes} times cubes and {gone} times nothing on {tried} mechs`)
