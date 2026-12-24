--!strict
-- Movement parts only go where they can stand on the ground, and always stand upright (Justin, 2026-12-24).
local BuildEdit = require("../src/shared/BuildEdit")
local BuildRules = require("../src/shared/BuildRules")
local MechLayout = require("../src/shared/MechLayout")
local Parts = require("../src/shared/Parts")
local StarterKit = require("../src/shared/StarterKit")

local plenty: { [string]: number } = {}
for id in Parts.list do
	plenty[id] = 1000
end

local function cell(x: number, y: number, z: number): MechLayout.Cell
	return { x = x, y = y, z = z }
end
local function near(a: number, b: number): boolean
	return math.abs(a - b) < 1e-6
end

local TOP, UNDER, LEFT, RIGHT, FRONT, BACK = 1, 2, 3, 4, 5, 6
-- The sides from "Movement" in the design doc.
local STANDS: { [string]: { number } } = {
	Leg = { UNDER },
	ReverseLeg = { UNDER },
	SkateLeg = { UNDER },
	Wheel = { UNDER },
	Track = { UNDER },
	QuadLeg = { LEFT, RIGHT, FRONT, BACK },
	SpiderLeg = { LEFT, RIGHT, FRONT, BACK },
	ArchSpiderLeg = { LEFT, RIGHT, FRONT, BACK },
	HoverPad = { TOP, UNDER, LEFT, RIGHT, FRONT, BACK },
	Rotor = { TOP },
	Wing = { LEFT, RIGHT },
}
-- What a side that a part can't go on says.
local SAYS: { [string]: string } = { Rotor = "only go on top", Wing = "only go on the left or right" }

-- One frame, which fills cells -1 and 0 up and across and 0 and 1 back, so its sides are 10 studs from its middle.
local core: BuildRules.Build = { { id = "JunkFrame", cell = cell(-1, -1, 0), face = 1 } }
local coreSpots = MechLayout.place(core)
local BESIDE: { BuildEdit.Snap } = {
	{ cell = cell(0, 1, 0), face = TOP },
	{ cell = cell(0, -2, 0), face = UNDER },
	{ cell = cell(-2, 0, 0), face = LEFT },
	{ cell = cell(1, 0, 0), face = RIGHT },
	{ cell = cell(0, 0, coreSpots[1].position.z // 10 - 2), face = FRONT },
	{ cell = cell(0, 0, coreSpots[1].position.z // 10 + 1), face = BACK },
}
local _, coreTaken = MechLayout.cells(core)
for _, at in BESIDE do
	local out = MechLayout.faceOut(at.face)
	local below = cell(at.cell.x - out.x, at.cell.y - out.y, at.cell.z - out.z)
	assert(coreTaken[MechLayout.cellKey(below)] == 1 and not coreTaken[MechLayout.cellKey(at.cell)])
end

local checked = 0
for id, part in Parts.list do
	if part.kind ~= "Movement" then
		continue
	end
	local sides = assert(STANDS[Parts.jobs[id]], `Nobody decided where {id} goes`)
	for _, at in BESIDE do
		for turns = 0, 3 do
			local where = `{id} on side {at.face}, turned {turns} times`
			local step = BuildEdit.plan(core, coreSpots, id, at, turns, false, plenty)[1]
			if not table.find(sides, at.face) then
				local says = SAYS[Parts.jobs[id]] or "reach the ground"
				assert(step.blocked and string.find(step.blocked, says), `{where}: {step.blocked}`)
				continue
			end
			assert(not step.blocked, `{where} is refused: {step.blocked}`)
			-- The block of a wing on the left is upside down with its front ahead, and its mirror image stands upright in
			-- it, see tests/partBlock.luau.
			local up = if Parts.jobs[id] == "Wing" and at.face == LEFT then -1 else 1
			assert(step.spot.up.y == up, `{where} doesn't stand upright`)
			checked += 1
			-- It touches the block it sits on.
			local low, high = MechLayout.bounds({ { id = id } }, { step.spot })
			local out = MechLayout.faceOut(at.face)
			local middle = coreSpots[1].position
			local gap = if out.x + out.y + out.z > 0
				then (low.x - middle.x) * out.x + (low.y - middle.y) * out.y + (low.z - middle.z) * out.z
				else (high.x - middle.x) * out.x + (high.y - middle.y) * out.y + (high.z - middle.z) * out.z
			assert(near(gap, 10), `{where} is {gap - 10} studs from the block`)
			-- It stays there once it is on, and the mech drives.
			local placed = BuildEdit.commit(core, id, { step })
			assert(#placed == 2 and MechLayout.place(placed)[2].up.y == up, where)
			assert(near(MechLayout.place(placed)[2].position.x, step.spot.position.x), where)
			-- Its twin on the other side of the mech is its mirror image.
			local pair = BuildEdit.plan(core, coreSpots, id, at, turns, true, plenty)
			if #pair == 2 and not pair[2].blocked then
				local one, two = pair[1].spot, pair[2].spot
				-- A leg that joins with its side reaches away from the mech on both sides. Others face the same way.
				local isTwin = if part.mount == "Left"
						and at.face ~= TOP
						and at.face ~= UNDER
					then near(two.right.x, -one.right.x) and near(two.right.z, one.right.z)
					else near(two.back.x, -one.back.x) and near(two.back.z, one.back.z)
				assert(
					two.up.y == (if Parts.jobs[id] == "Wing" then -one.up.y else 1) and isTwin,
					`{where}: its twin faces another way`
				)
				assert(near(two.position.x, -one.position.x) and near(two.position.z, one.position.z), where)
				assert(near(two.position.y, one.position.y), where)
			end
		end
	end
end
assert(checked > 500, `Only {checked} movement parts and sides were checked`)

-- A hover pad lies flat on the side of a block, 20 studs out and 8 high, as Robocraft's hover blades did.
local pad = BuildEdit.plan(core, coreSpots, "JunkHoverPad", BESIDE[RIGHT], 0, false, plenty)[1].spot
local padLow, padHigh = MechLayout.bounds({ { id = "JunkHoverPad" } }, { pad })
assert(near(padLow.x, 10) and near(padHigh.x, 30) and near(padHigh.y - padLow.y, 8), "The pad doesn't lie flat")
assert(pad.back.z == 1, "The front of the pad is at the front of the mech")
-- Turning it spins it flat.
local spun = BuildEdit.plan(core, coreSpots, "JunkHoverPad", BESIDE[RIGHT], 1, false, plenty)[1].spot
assert(spun.up.y == 1 and near(spun.back.z, 0), "Turning a pad on a side does nothing")
-- The spellbook pad joins with its left side, so that side is against the mech however it is turned.
for _, at in { BESIDE[LEFT], BESIDE[RIGHT], BESIDE[FRONT], BESIDE[BACK] } do
	for turns = 0, 3 do
		local spot = BuildEdit.plan(core, coreSpots, "ForbiddenHoverPad2", at, turns, false, plenty)[1].spot
		local out = MechLayout.faceOut(at.face)
		assert(spot.right.x == out.x and spot.right.z == out.z, "The arm of the spellbook pad hangs in the air")
	end
end

-- Mechs saved before. A leg on top of the starter mech goes back to the player, and everything else stays as it was.
local before = table.clone(StarterKit.build)
table.insert(before, { id = "JunkLeg", parent = 4, cell = cell(0, 3, 0), face = TOP })
local after = assert(MechLayout.read(before))
assert(#after == #StarterKit.build and #MechLayout.problems(after) == 0)
for index, spot in MechLayout.place(after) do
	assert(after[index].id == StarterKit.build[index].id)
	assert(near(spot.position.y, MechLayout.place(StarterKit.build)[index].position.y))
end
-- A spider mech whose legs were turned upside down hung 30 studs below the cells they sit on. They stand upright in the
-- same place now, close together or not, so the mech keeps every leg and still stands on them.
for _, id in { "JunkSpiderLeg", "JunkArchSpiderLeg", "JunkQuadLeg" } do
	local spider: BuildRules.Build = {
		{ id = "JunkFrame", cell = cell(-1, 0, 0), face = 1, grid = BuildRules.GRID },
		{ id = "JunkFrame", parent = 1, cell = cell(-1, 0, 1), face = BACK },
		{ id = "JunkCannon", parent = 1, cell = cell(0, 2, 0), face = TOP },
	}
	for z = if id == "JunkQuadLeg" then 0 else -1, 2, if id == "JunkQuadLeg" then 2 else 1 do
		local parent = if z > 0 then 2 else 1
		table.insert(spider, { id = id, parent = parent, cell = cell(-2, 0, z), face = LEFT, turn = 2 })
		table.insert(spider, { id = id, parent = parent, cell = cell(1, 0, z), face = RIGHT, turn = 2 })
	end
	local stood = assert(MechLayout.read(spider))
	assert(#stood == #spider, `{#spider - #stood} of {id} got lost`)
	assert(#MechLayout.problems(stood) == 0, `{id}: {MechLayout.problems(stood)[1]}`)
	local spots = MechLayout.place(stood)
	for index, placed in stood do
		if placed.id == id then
			local low = MechLayout.bounds({ placed }, { spots[index] })
			assert(spots[index].up.y == 1 and low.y < -29, `{id} doesn't stand where it hung`)
		end
	end
end
-- A pad that was saved on its edge lies flat now.
local edge = table.clone(StarterKit.build)
table.insert(edge, { id = "JunkHoverPad", parent = 5, cell = cell(1, 0, -3), face = RIGHT, turn = 2 })
local flat = assert(MechLayout.read(edge))
assert(#flat == #edge and #MechLayout.problems(flat) == 0, "The pad got lost")
for index, placed in flat do
	assert(placed.id ~= "JunkHoverPad" or MechLayout.place(flat)[index].up.y == 1)
end
-- Lying flat it reaches further out. Whatever is already there stays, also when it comes later in the list, and the pad
-- moves over to where it has room.
local crowded: BuildRules.Build = {
	{ id = "JunkFrame", cell = cell(-1, -1, 0), face = 1, grid = BuildRules.GRID },
	{ id = "JunkHoverPad", parent = 1, cell = cell(1, 0, 0), face = RIGHT },
	{ id = "JunkCube", parent = 1, cell = cell(1, -1, 0), face = RIGHT },
	{ id = "JunkCube", parent = 3, cell = cell(2, -1, 0), face = RIGHT },
	{ id = "JunkCube", parent = 4, cell = cell(2, 0, 0), face = TOP },
	{ id = "JunkCube", parent = 5, cell = cell(3, 0, 0), face = RIGHT },
}

-- How many parts of a build don't move it, and how many do.
local function counts(build: BuildRules.Build): (number, number)
	local others, movers = 0, 0
	for _, placed in build do
		if Parts.list[placed.id].kind == "Movement" then
			movers += 1
		else
			others += 1
		end
	end
	return others, movers
end
local function shareCells(build: BuildRules.Build): boolean
	local each = MechLayout.cells(build)
	local taken: { [string]: boolean } = {}
	for _, cells in each do
		for _, c in cells do
			if taken[MechLayout.cellKey(c)] then
				return true
			end
			taken[MechLayout.cellKey(c)] = true
		end
	end
	return false
end
local eased = assert(MechLayout.read(crowded))
assert(#eased == #crowded and not shareCells(eased), "The pad and the blocks don't fit together")

-- The alpha test found these on 2026-12-24. The lower leg was saved tilted. It stands up where it has room, and the
-- upper one, which was fine all along, isn't the one that goes.
local stacked = assert(MechLayout.read({
	{ id = "JunkFrame", cell = cell(-1, -1, 0), face = 1, grid = BuildRules.GRID },
	{ id = "JunkSpiderLeg", parent = 1, cell = cell(-2, -1, 0), face = LEFT, turn = 1 },
	{ id = "JunkSpiderLeg2", parent = 1, cell = cell(-2, 0, 0), face = LEFT },
	{ id = "JunkCannon", parent = 1, cell = cell(0, 1, 0), face = TOP },
}))
assert(#stacked == 4 and not shareCells(stacked) and #MechLayout.problems(stacked) == 0)
for index, spot in MechLayout.place(stacked) do
	local isLeg = Parts.list[stacked[index].id].kind == "Movement"
	assert(not isLeg or spot.up.y == 1, "A leg is still tilted though it has room to stand")
end
-- Mechs that stand on a tilted leg alone, and can't once it stands up, keep it as it was.
local propped: BuildRules.Build = {
	{ id = "JunkFrame", cell = cell(-1, 1, 0), face = 1, grid = BuildRules.GRID },
	{ id = "JunkLauncher2", parent = 1, cell = cell(0, 2, -2), face = FRONT, turn = 3 },
	{ id = "JunkQuadLeg", parent = 1, cell = cell(-2, 1, -1), face = LEFT, turn = 3 },
	{ id = "JunkFrame", parent = 1, cell = cell(-1, 3, -1), face = TOP },
	{ id = "JunkQuadLeg", parent = 4, cell = cell(1, 4, -2), face = RIGHT, turn = 3 },
	{ id = "JunkCube", parent = 4, cell = cell(-2, 3, -2), face = LEFT, turn = 1 },
	{ id = "JunkCube", parent = 6, cell = cell(-2, 3, -3), face = FRONT },
	{ id = "JunkCube", parent = 1, cell = cell(1, 1, 0), face = RIGHT },
}
assert(#MechLayout.problems(propped, true) == 0, "The mech couldn't fight before either")
local prop = assert(MechLayout.read(propped))
assert(#prop == #propped and #MechLayout.problems(prop) == 0, MechLayout.problems(prop)[1])

-- Random mechs from before the update, with movement parts on any side and turned any way, on today's grid and on the
-- 20-stud cells before it. Each one that could fight still can, and no block or gun is ever lost.
local random = 4242
local function roll(most: number): number
	random = random * 48271 % 2147483647
	return random % most + 1
end
local MOVERS: { string } = {}
for id, part in Parts.list do
	-- Without rotors and wings, which no mech saved before they came can have. tests/rotorsWings.luau has their sides.
	if part.kind == "Movement" and part.grade == 1 and not part.lifts then
		table.insert(MOVERS, id)
	end
end
table.sort(MOVERS)
local fought, stoodUp = 0, 0
for trial = 1, 240 do
	local isCoarse = trial % 4 == 0
	local build: BuildRules.Build = { { id = "JunkFrame", cell = cell(-1, -1, 0), face = 1, grid = BuildRules.GRID } }
	if isCoarse then
		build[1].cell, build[1].grid = cell(0, 0, 0), nil
	end
	local function cellsOf(placed: BuildRules.Placed): { MechLayout.Cell }
		if isCoarse then
			return { placed.cell :: MechLayout.Cell }
		end
		local _, cells = MechLayout.gridSpot(placed.id, placed.cell :: any, placed.face :: number, placed.turn, true)
		return cells
	end
	local taken: { [string]: number } = {}
	for _, c in cellsOf(build[1]) do
		taken[MechLayout.cellKey(c)] = 1
	end
	for _ = 1, if isCoarse then 40 else 120 do
		local kind = roll(10)
		local id = if kind <= 4 then "JunkFrame" elseif kind <= 9 then MOVERS[roll(#MOVERS)] else "JunkCannon"
		local from = build[roll(#build)]
		if not MechLayout.holds(from.id) then
			continue
		end
		local cells = cellsOf(from)
		local under, face, turns = cells[roll(#cells)], roll(6), roll(4) - 1
		local out = MechLayout.faceOut(face)
		local placed: BuildRules.Placed = {
			id = id,
			parent = table.find(build, from),
			cell = cell(under.x + out.x, under.y + out.y, under.z + out.z),
			face = face,
			turn = if turns ~= 0 then turns else nil,
		}
		local isFree = true
		for _, c in cellsOf(placed) do
			isFree = isFree and not taken[MechLayout.cellKey(c)]
		end
		if isFree then
			table.insert(build, placed)
			for _, c in cellsOf(placed) do
				taken[MechLayout.cellKey(c)] = #build
			end
			if not isCoarse and string.find(MechLayout.problems(build, true)[1] or "", "Too big") then
				table.remove(build)
				for _, c in cellsOf(placed) do
					taken[MechLayout.cellKey(c)] = nil
				end
			end
		end
	end
	local was = if isCoarse then MechLayout.fromCoarse(build, true) else MechLayout.tidy(build, true)
	assert(isCoarse or #was == #build, "The random mech has parts that nothing holds")
	local now = assert(MechLayout.read(build), "A mech is gone")
	local others = counts(was)
	assert(counts(now) >= others, `Mech {trial} lost {others - counts(now)} blocks or guns`)
	assert(not shareCells(now), `Two parts of mech {trial} share a cell`)
	if #MechLayout.problems(was, true) == 0 then
		fought += 1
		assert(#MechLayout.problems(now) == 0, `Mech {trial} can't fight any more: {MechLayout.problems(now)[1]}`)
		local isUpright = true
		for index, spot in MechLayout.place(now) do
			isUpright = isUpright and (Parts.list[now[index].id].kind ~= "Movement" or spot.up.y == 1)
		end
		stoodUp += if isUpright then 1 else 0
	end
	for index, spot in MechLayout.place(now) do
		assert(not Parts.list[now[index].id].hover or spot.up.y == 1, `Mech {trial} has a pad on its edge`)
	end
end
assert(fought > 100, `Only {fought} random mechs could fight`)
-- These mechs are packed much tighter than anything a player builds, so some can only fight on a tilted leg.
assert(stoodUp > 0.8 * fought, `Only {stoodUp} of {fought} mechs stand on upright legs now`)

print("ok: movement parts stand upright and only go where they can")
