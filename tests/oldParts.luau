--!strict
-- CPUs, beams, hinges, ball joints, arms and tails left the game on 2026-12-22, because Robocraft has none of them. Mechs saved before
-- keep their shape: a CPU becomes the big block, and the others become cubes in the cells they filled, with their paint.
local BlackMarket = require("../src/shared/BlackMarket")
local BuildRules = require("../src/shared/BuildRules")
local Crates = require("../src/shared/Crates")
local Grades = require("../src/shared/Grades")
local Levels = require("../src/shared/Levels")
local MechLayout = require("../src/shared/MechLayout")
local OldParts = require("../src/shared/OldParts")
local Parts = require("../src/shared/Parts")
local SaveRecord = require("../src/shared/SaveRecord")

local JOBS = { "Cpu", "Beam", "Hinge", "BallJoint", "Arm", "Tail" }
local function isGone(id: string): boolean
	return not Parts.list[id]
end
for _, grade in Grades.names do
	for _, job in JOBS do
		assert(isGone(grade .. job) and OldParts.has(grade .. job), `{grade}{job}`)
	end
end
assert(not OldParts.has("JunkRepairBeam") and Parts.list.JunkRepairBeam, "Repair beams are weapons and stay")
assert(not OldParts.has("JunkFrame") and not OldParts.has("NoSuchCpu"))

-- Nothing gives one any more.
for id, crate in Crates.list do
	for _, choice in Crates.CHOICES do
		local main, extra = Crates.chances(crate, choice)
		for _, list in { main, extra } do
			for _, chance in list do
				assert(not isGone(chance.id), `{id} holds {chance.id}`)
			end
		end
	end
end
for level = 2, Levels.HIGHEST do
	assert(not isGone(assert(Levels.reward(level)).id), `Level {level}`)
end
for _ = 1, 100 do
	for _, offer in BlackMarket.stock(math.random) do
		assert(not isGone(offer.id), offer.id)
	end
end

local function cell(x: number, y: number, z: number): BuildRules.Cell
	return { x = x, y = y, z = z }
end
local function filled(build: BuildRules.Build): { [string]: BuildRules.Placed }
	local _, taken = MechLayout.cells(build)
	local by: { [string]: BuildRules.Placed } = {}
	for key, index in taken do
		by[key] = build[index]
	end
	return by
end

-- One of each on the grid. The sizes are those the parts had: a beam 40 x 8 x 12 studs, a hinge and a ball joint 10 each way, an arm 36 high
-- and a tail 44 long, so they filled 4, 1, 1, 4 and 4 cells.
local old: BuildRules.Build = {
	{ id = "GodCpu", grid = 10, paint = { 1, 2, 3 } },
	{ id = "RiotBeam", cell = cell(0, -2, 0), face = 2, paint = { 4, 5, 6 }, finish = 2 },
	{ id = "JunkHinge", cell = cell(0, 1, 0), face = 1, paint = { 7, 0, 0 } },
	{ id = "SiegeArm", cell = cell(-2, 0, 0), face = 3, paint = { 8, 0, 0 } },
	{ id = "GodTail", cell = cell(0, 0, 1), face = 6, paint = { 9, 0, 0 } },
	{ id = "JunkCannon", cell = cell(0, 3, 0), face = 1 },
	{ id = "GodBallJoint", cell = cell(0, 2, 0), face = 1, paint = { 10, 0, 0 } },
	{ id = "JunkLeg", cell = cell(0, -3, 0), face = 2 },
}
local _, before = MechLayout.cells(OldParts.swapCpu(old))
local read = assert(MechLayout.read(old))
local after = filled(read)
local PAINT = { [1] = 1, [2] = 4, [3] = 7, [4] = 8, [5] = 9, [7] = 10 }
local cubes = 0
for key, index in before do
	local now = assert(after[key], `The cell {key} of a {old[index].id} is empty now`)
	local paint = PAINT[index]
	assert(not paint or (now.paint and now.paint[1] == paint), `{key} lost the paint of the {old[index].id}`)
	assert(index ~= 1 or now.id == "JunkFrame", "The CPU isn't a big cube")
	if (index >= 2 and index <= 5) or index == 7 then
		assert(now.id == "JunkCube", `{now.id} in place of a {old[index].id}`)
		cubes += 1
	end
end
for key in after do
	assert(before[key], `The cell {key} was empty`)
end
assert(cubes == 4 + 1 + 1 + 4 + 4, `{cubes} cubes`)
assert(#MechLayout.problems(read) == 0 and #BuildRules.problems(read, { JunkCannon = 1, JunkLeg = 1 }) == 0)
-- Reading it again changes nothing.
local again = assert(MechLayout.read(read))
assert(#again == #read)
for key, placed in filled(again) do
	assert(placed.id == after[key].id, key)
end

-- A mech at the part limit stays within it, so the server can still read what it saved.
local full: BuildRules.Build = { { id = "JunkCpu", grid = 10 } }
for x = 1, 24 do
	for y = -8, 7 do
		if #full < BuildRules.MAX_PARTS - 1 then
			table.insert(full, { id = "JunkCube", cell = cell(x, y, 0), face = 4 })
		end
	end
end
while #full < BuildRules.MAX_PARTS - 1 do
	table.insert(full, { id = "JunkCube", cell = cell(#full - 383, 0, 1), face = 6 })
end
table.insert(full, { id = "JunkBeam", cell = cell(-1, 1, 0), face = 1 })
local capped = assert(MechLayout.read(full))
assert(BuildRules.partCount(capped) <= BuildRules.MAX_PARTS and MechLayout.read(capped))

-- The copies a save has of them go, and nothing else does.
local _, fresh = SaveRecord.open(nil, "A", 1000)
local record = assert(fresh)
record.save.owned = {
	JunkCpu = 1,
	GodBeam = 2,
	RiotHinge = 3,
	SiegeArm = 1,
	JunkTail = 4,
	JunkLeg = 2,
	RiotBallJoint = 5,
	RiotWheel = 5,
}
record.save.builds[1] = old
local status, opened = SaveRecord.open(record, "A", 1000)
assert(status == "ok" and opened, "A save with old parts counts as broken")
local owned = opened.save.owned
assert(owned.JunkLeg == 2 and owned.RiotWheel == 5)
for id in owned do
	assert(not OldParts.has(id), `The save still has {id}`)
end
assert(#opened.save.builds[1] == #read)

-- Without a CPU, a mech in several pieces is about the one with the most Power, whichever comes first.
local split: BuildRules.Build = {
	{ id = "JunkCube", cell = cell(5, 0, 0), face = 1 },
	{ id = "JunkFrame", cell = cell(-1, -1, 0), face = 1 },
	{ id = "JunkCannon", cell = cell(1, 0, 0), face = 4 },
}
local strongest, dropped = MechLayout.tidy(split)
assert(dropped == 1 and strongest[1].id == "JunkFrame" and #strongest == 2)
-- One that grew away from the middle moves back by whole cells, and one that is around it stays.
local far: BuildRules.Build = { { id = "JunkFrame", cell = cell(7, 3, 5), face = 1 } }
local low, high = MechLayout.bounds(MechLayout.center(far), MechLayout.place(MechLayout.center(far)))
assert(math.abs(low.x + high.x) <= 10 and math.abs(low.y + high.y) <= 10 and math.abs(low.z + high.z) <= 10)
assert(MechLayout.center(strongest) == strongest)
-- Fists were small blocks on any side until 2026-12-22, and are now arms 76 studs high on the left or right. A mech saved
-- with one keeps it where there is room, moved as little as needed, and never loses anything else.
do
	local StarterKit = require("../src/shared/StarterKit")
	local function withParts(base: BuildRules.Build, extra: BuildRules.Build): BuildRules.Build
		local build = table.clone(base)
		for _, placed in extra do
			table.insert(build, placed)
		end
		return build
	end
	local function ids(build: BuildRules.Build): { [string]: number }
		local counts: { [string]: number } = {}
		for _, placed in build do
			counts[placed.id] = (counts[placed.id] or 0) + 1
		end
		return counts
	end
	-- Loads the mech, checks that nothing but arms can be missing and that loading again changes nothing.
	local function load(build: BuildRules.Build): BuildRules.Build
		local loaded = assert(MechLayout.read(build), "A mech with a fist doesn't load")
		local have = ids(loaded)
		for id, count in ids(build) do
			assert(id == "JunkFist" or have[id] == count, `The mech lost a {id}`)
		end
		local problems = MechLayout.problems(loaded)
		assert(#problems == 0, `The mech can't fight: {table.concat(problems, ", ")}`)
		local twice = assert(MechLayout.read(loaded))
		assert(#twice == #loaded, "Loading again changes the mech")
		for index, placed in twice do
			local was = loaded[index]
			local at, before = placed.cell :: BuildRules.Cell, was.cell :: BuildRules.Cell
			assert(
				placed.id == was.id and at.x == before.x and at.y == before.y and at.z == before.z,
				`Loading again moves part {index}`
			)
		end
		return loaded
	end
	local function fist(x: number, y: number, z: number, face: number): BuildRules.Placed
		return { id = "JunkFist", cell = cell(x, y, z), face = face }
	end

	-- On the right side of the starter mech, where it was. It is now longer than the legs, so it has to go higher.
	local beside = load(withParts(StarterKit.build, { fist(3, -1, 0, 4) }))
	assert(ids(beside).JunkFist == 1, "The fist on the side left the mech")
	-- One on each side both stay.
	local pair = load(withParts(StarterKit.build, { fist(3, -1, 0, 4), fist(-4, -1, 0, 3) }))
	assert(ids(pair).JunkFist == 2, "A pair of fists didn't stay")
	-- In front, where arms no longer go, it moves to a side.
	local front = load(withParts(StarterKit.build, { fist(-1, -1, -4, 5) }))
	assert(ids(front).JunkFist == 1, "The fist in front left the mech")

	-- A mech whose only weapon was a fist is still armed.
	local unarmed = {}
	for _, placed in StarterKit.build do
		if placed.id ~= "JunkCannon" then
			table.insert(unarmed, placed)
		end
	end
	assert(ids(load(withParts(unarmed, { fist(3, -1, 0, 4) }))).JunkFist == 1, "The only weapon is gone")

	-- A cube that was built under the fist stays, and the arm makes way for it.
	load(withParts(StarterKit.build, {
		fist(3, 0, 0, 4),
		{ id = "JunkCube", cell = cell(3, -1, 0), face = 4 },
	}))

	-- An arm that fits where it is stays exactly there.
	local tall: BuildRules.Build = { { id = "JunkFrame", cell = cell(-1, -1, 0), face = 1, grid = 10 } }
	for level = 1, 2 do
		table.insert(tall, { id = "JunkFrame", cell = cell(-1, 2 * level - 1, 0), face = 1 })
	end
	table.insert(tall, { id = "JunkLeg", cell = cell(0, -2, 0), face = 2 })
	table.insert(tall, { id = "JunkLeg", cell = cell(-1, -2, 0), face = 2 })
	table.insert(tall, fist(1, 2, 0, 4))
	local stays = load(tall)
	for _, placed in stays do
		if placed.id == "JunkFist" then
			local at = placed.cell :: BuildRules.Cell
			assert(at.x == 1 and at.y == 2 and at.z == 0 and placed.face == 4, "An arm that fits moved")
		end
	end

	-- A mech too small for an arm gives it back and keeps the rest.
	local small: BuildRules.Build = {
		{ id = "JunkCube", cell = cell(0, 0, 0), face = 1, grid = 10 },
		{ id = "JunkWheel", cell = cell(0, -1, 0), face = 2 },
		{ id = "JunkCannon", cell = cell(0, 1, 0), face = 1 },
		fist(1, 0, 0, 4),
	}
	assert(not ids(load(small)).JunkFist, "A small mech has no room for an arm")
end

print("ok: the parts that left the game, mechs that had them, their paint, the part limit and mechs in pieces")
