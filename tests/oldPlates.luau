--!strict
-- Armor plates left the game on 2026-12-22. A save, a shared build or a Black Market pick from before must never lose a
-- player anything: owned plates become frames of the same grade, and every mech that was valid stays valid.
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
assert(OldPlates.frame("GodPlate") == "GodFrame" and not OldPlates.frame("GodRamPlate"), "Ram plates stay")

-- What a player owned. Junk plates pay 160 Scrap each, the price of a new one, because Scrap Frames are free.
local owned = { JunkPlate = 6, RiotPlate = 2, RiotFrame = 1, GodPlate = 1, JunkRamPlate = 3 }
assert(OldPlates.trade(owned) == 960, "Six Junk plates are worth 960 Scrap")
assert(owned.RiotFrame == 3 and owned.GodFrame == 1 and owned.JunkRamPlate == 3)
assert(not owned.JunkPlate and not owned.RiotPlate and not owned.GodPlate)
assert(OldPlates.trade(owned) == 0 and owned.RiotFrame == 3, "Trading twice gave something twice")

-- The save of a new player from the day before: its mech opens as today's starter mech, with the paint of its plates.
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
record.save.owned = { JunkCpu = 1, JunkBeam = 1, JunkLeg = 2, JunkFrame = 1, JunkPlate = 2, JunkCannon = 1 }
record.save.scrap = 100
local status, opened = SaveRecord.open(record, "A", 1000)
assert(status == "ok" and opened, "A save with plates counts as broken")
local save = opened.save
assert(save.scrap == 420 and not save.owned.JunkPlate, "Two Junk plates pay 320 Scrap")
local function boxes(build: BuildRules.Build): string
	local lines: { string } = {}
	for index, spot in MechLayout.place(build) do
		local p = spot.position
		table.insert(lines, `{build[index].id} {p.x} {p.y} {p.z}`)
	end
	table.sort(lines)
	return table.concat(lines, "\n")
end
assert(boxes(save.builds[1]) == boxes(StarterKit.build), "Yesterday's starter mech isn't today's")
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
assert(again and again.save.scrap == 420, "Opening the save again paid again")

local function count(build: BuildRules.Build): { [string]: number }
	local counts: { [string]: number } = {}
	for _, placed in build do
		counts[placed.id] = (counts[placed.id] or 0) + 1
	end
	return counts
end

-- A plate with something 10 studs in front of it has no room for a frame. Cubes fill its own four cells instead.
local tight: BuildRules.Build = {
	{ id = "JunkCpu", grid = 10 },
	{ id = "JunkCube", cell = cell(-1, 1, -1), face = 1 },
	{ id = "JunkCube", cell = cell(-1, 1, -2), face = 5 },
	{ id = "JunkCube", cell = cell(-1, 1, -3), face = 5 },
	{ id = "JunkCube", cell = cell(-1, 0, -3), face = 2 },
	{ id = "RiotPlate", cell = cell(-1, -1, -2), face = 5 },
}
local eased = assert(MechLayout.read(tight))
assert(count(eased).JunkCube == 8 and not count(eased).RiotFrame and #eased == 9, "Four cubes take the plate's place")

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
assert(count(snapped).MilitaryFrame == 1 and #MechLayout.problems(snapped) == 0, "An old mech lost its front")
local coarse = assert(MechLayout.read({
	{ id = "JunkCpu" },
	{ id = "JunkFrame", cell = cell(1, 0, 0), face = 4 },
	{ id = "SiegePlate", cell = cell(1, 0, -1), face = 5 },
	{ id = "JunkLeg", cell = cell(1, -1, 0), face = 2 },
}))
assert(count(coarse).SiegeFrame == 1 and count(coarse).JunkLeg == 1 and #coarse == 4)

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
		local ghosts = BuildEdit.plan(build, MechLayout.place(build), piece, target, roll(4) - 1, false, {
			JunkRamPlate = 99,
			JunkCannon = 99,
			JunkLeg = 99,
		})
		if not ghosts[1].blocked then
			build = BuildEdit.commit(build, piece, ghosts) or build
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
	OldPlates.trade(had)
	for id, many in count(after) do
		if string.match(id, "Frame$") and id ~= "JunkFrame" then
			assert(many <= (had[id] or 0), `The mech has {many} of {id}, and the player owns {had[id]}`)
			frames += many
			plates -= many
		end
	end
	local extra = 0
	for _, placed in after do
		local name = `{placed.id} {key(placed.cell)} {placed.face} {placed.turn}`
		if stays[name] and stays[name] > 0 then
			stays[name] -= 1
		elseif placed.id == "JunkCube" then
			extra += 1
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
