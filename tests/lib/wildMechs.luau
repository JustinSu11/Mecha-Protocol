-- Mechs like the ones the owners build: up to the limits of BuildRules, lopsided, hollow, with guns on every side and
-- every kind of movement part mixed, and tiny ones. Every build is one the game allows. Tests share this generator, so
-- none of them checks only small, tidy mechs. It only picks parts and places, and MechLayout says what fits there.
-- `lune run check` also runs this file on its own, which does nothing.
local BuildRules = require("../../src/shared/BuildRules")
local MechLayout = require("../../src/shared/MechLayout")
local Parts = require("../../src/shared/Parts")

local WildMechs = {}

-- Returns a whole number from 1 to `most`, or a number from 0 up to 1 without it. The same seed, the same numbers.
export type Random = (most: number?) -> number

function WildMechs.random(seed: number): Random
	local state = seed % 2147483646 + 1
	return function(most: number?): number
		state = state * 48271 % 2147483647
		local share = (state - 1) / 2147483646
		return if most then math.floor(share * most) + 1 else share
	end
end

-- "tiny" is a cube with one leg and one gun. "huge" goes up to the part limit and has 30 guns or more.
export type Size = "tiny" | "small" | "big" | "huge"

-- Body parts, guns, movement parts and other parts of each size, at least and at most.
local COUNTS = {
	tiny = { body = { 1, 1 }, guns = { 1, 1 }, movement = { 1, 1 }, extras = { 0, 0 } },
	small = { body = { 4, 20 }, guns = { 1, 6 }, movement = { 1, 6 }, extras = { 0, 5 } },
	big = { body = { 40, 120 }, guns = { 8, 30 }, movement = { 2, 16 }, extras = { 4, 24 } },
	huge = { body = { 250, 400 }, guns = { 34, 60 }, movement = { 8, 30 }, extras = { 10, 40 } },
}

local ids: { [string]: { string } } = { body = {}, guns = {}, movement = {}, extras = {} }
for id, part in Parts.list do
	if BuildRules.FREE[id] then
		table.insert(ids.body, id)
	elseif part.kind == "Weapon" then
		table.insert(ids.guns, id)
	elseif part.kind == "Movement" then
		table.insert(ids.movement, id)
	else
		table.insert(ids.extras, id)
	end
end
for _, list in ids do
	table.sort(list)
end

-- One part of each job, such as a cannon or a track, and then one of its grades and designs, so every job comes up as
-- often as the others.
local jobs: { [string]: { { string } } } = {}
for name, list in ids do
	local byJob: { [string]: { string } } = {}
	local order: { string } = {}
	for _, id in list do
		local job = Parts.jobs[id] or id
		if not byJob[job] then
			byJob[job] = {}
			table.insert(order, job)
		end
		table.insert(byJob[job], id)
	end
	jobs[name] = {}
	for _, job in order do
		table.insert(jobs[name], byJob[job])
	end
end

local function pick<T>(random: Random, list: { T }): T
	return list[random(#list)]
end

local function between(random: Random, range: { number }): number
	return range[1] + random(range[2] - range[1] + 1) - 1
end

-- A build as the builder would save it: joined from its first block and around the middle.
function WildMechs.wildMech(random: Random, size: Size): BuildRules.Build
	local counts = COUNTS[size]
	local build: BuildRules.Build = {}
	local spots: { MechLayout.Spot } = {}
	local taken: { [string]: number } = {}
	-- The cells that something can be put on.
	local holding: { BuildRules.Cell } = {}
	local parts = 0
	local hasAbility = false
	local low, high =
		{ x = math.huge, y = math.huge, z = math.huge }, { x = -math.huge, y = -math.huge, z = -math.huge }
	-- Nothing but movement parts goes lower than this.
	local floor = -math.huge

	local function put(id: string, cell: BuildRules.Cell, face: number, turns: number, first: boolean?): boolean
		local part = Parts.list[id]
		if parts + (part.counts or 1) > BuildRules.MAX_PARTS or (part.ability and hasAbility) then
			return false
		end
		if not MechLayout.goesOn(id, face) then
			return false
		end
		turns = MechLayout.turned(id, face, turns)
		local spot, cells = MechLayout.gridSpot(id, cell, face, turns)
		local out = MechLayout.faceOut(face)
		local held = first == true
		for _, c in cells do
			if
				taken[MechLayout.cellKey(c)]
				or math.max(math.abs(c.x), math.abs(c.y), math.abs(c.z)) > BuildRules.MAX_CELL
			then
				return false
			end
			local below = taken[MechLayout.cellKey({ x = c.x - out.x, y = c.y - out.y, z = c.z - out.z })]
			held = held or (below ~= nil and MechLayout.holdsToward(build, below, out))
		end
		if not held then
			return false
		end
		local from, to = MechLayout.bounds({ { id = id } }, { spot })
		if part.kind ~= "Movement" and from.y < floor then
			return false
		end
		for _, axis in { "x", "y", "z" } do
			local a, b = (from :: any)[axis], (to :: any)[axis]
			local least, most = math.min((low :: any)[axis], a), math.max((high :: any)[axis], b)
			if most - least > MechLayout.MAX_SIZE then
				return false
			end
		end
		for _, axis in { "x", "y", "z" } do
			(low :: any)[axis] = math.min((low :: any)[axis], (from :: any)[axis]);
			(high :: any)[axis] = math.max((high :: any)[axis], (to :: any)[axis])
		end
		table.insert(build, {
			id = id,
			cell = cell,
			face = face,
			turn = if turns ~= 0 then turns else nil,
			paint = if random() < 0.3 then { random(20), random(20), 0, random(20) } else nil,
		})
		table.insert(spots, spot)
		for _, c in cells do
			taken[MechLayout.cellKey(c)] = #build
			if MechLayout.holds(id) then
				table.insert(holding, c)
			end
		end
		parts += part.counts or 1
		hasAbility = hasAbility or part.ability ~= nil
		return true
	end

	-- Puts a part of `list` on a side of a cell that holds. `near` picks the cell, and `lean` the side most of the time.
	local function add(list: { { string } }, near: (() -> BuildRules.Cell)?, lean: number?): boolean
		for _ = 1, 60 do
			local id = pick(random, pick(random, list))
			local under = if near then near() else pick(random, holding)
			local face = if lean and random() < 0.5 then lean else random(6)
			local out = MechLayout.faceOut(face)
			local cell = { x = under.x + out.x, y = under.y + out.y, z = under.z + out.z }
			if put(id, cell, face, random(4) - 1) then
				return true
			end
		end
		return false
	end

	-- Some mechs grow to one side, and some are a ring around an empty middle.
	local lean = if random() < 0.4 then pick(random, { 1, 3, 4, 5, 6 }) else nil
	if size ~= "tiny" and random() < 0.3 then
		local wide, long = 3 + random(3), 3 + random(3)
		-- Wherever it starts, its sides pass the middle of the grid by, so nothing of the ring is in the middle.
		local x, z = -1 - random(wide - 2), -1 - random(long - 2)
		put("JunkCube", { x = x, y = 0, z = z }, 1, 0, true)
		for step = 1, wide do
			put("JunkCube", { x = x + step, y = 0, z = z }, 4, 0)
		end
		for step = 1, long do
			put("JunkCube", { x = x + wide, y = 0, z = z + step }, 6, 0)
			put("JunkCube", { x = x, y = 0, z = z + step }, 6, 0)
		end
		for step = 1, wide - 1 do
			put("JunkCube", { x = x + step, y = 0, z = z + long }, 4, 0)
		end
	else
		put("JunkCube", { x = -1, y = 0, z = 0 }, 1, 0, true)
	end

	local body, movement = between(random, counts.body), between(random, counts.movement)
	-- Most of the body first, so legs and guns have somewhere to go. The rest comes last, around them.
	for _ = #build + 1, math.ceil(body * 0.6) do
		-- Mostly plain cubes, as shaped ones hold on fewer sides.
		add(if random() < 0.7 then { { "JunkCube" } } else jobs.body, nil, lean)
	end

	-- Legs often stand right next to the one before.
	local last: BuildRules.Cell? = nil
	local function beside(): BuildRules.Cell
		local at = last
		if at and random() < 0.6 then
			for _ = 1, 8 do
				local cell = pick(random, holding)
				if math.abs(cell.x - at.x) + math.abs(cell.y - at.y) + math.abs(cell.z - at.z) <= 2 then
					return cell
				end
			end
		end
		return pick(random, holding)
	end
	local moved = 0
	for _ = 1, movement do
		if add(jobs.movement, beside) then
			moved += 1
			local cell = build[#build].cell :: BuildRules.Cell
			last = cell
		end
	end
	if moved == 0 then
		-- A hover pad goes on any side, so there is always a place for one.
		for _, under in holding do
			for face = 1, 6 do
				local out = MechLayout.faceOut(face)
				local cell = { x = under.x + out.x, y = under.y + out.y, z = under.z + out.z }
				if moved == 0 and put("JunkHoverPad", cell, face, 0) then
					moved = 1
				end
			end
		end
	end
	floor = math.huge
	for index, placed in build do
		if Parts.list[placed.id].kind == "Movement" then
			local from = MechLayout.bounds({ placed }, { spots[index] })
			floor = math.min(floor, from.y)
		end
	end

	local guns = between(random, counts.guns)
	local armed = 0
	for _ = 1, guns * 2 do
		if armed < guns and add(jobs.guns) then
			armed += 1
		end
	end
	for _ = 1, between(random, counts.extras) do
		add(jobs.extras)
	end
	while #build < body + movement + armed and add({ { "JunkCube" } }, nil, lean) do
	end

	local tidy = MechLayout.center((MechLayout.tidy(build)))
	-- A part that only hung on a part that doesn't hold, or nowhere to put a gun: try again.
	if #BuildRules.problems(tidy, WildMechs.owned(tidy)) > 0 or #MechLayout.problems(tidy) > 0 or #tidy ~= #build then
		return WildMechs.wildMech(random, size)
	end
	return tidy
end

-- The parts a player needs to have to own this build, without the free ones.
function WildMechs.owned(build: BuildRules.Build): { [string]: number }
	local owned: { [string]: number } = {}
	for _, placed in build do
		if not BuildRules.FREE[placed.id] then
			owned[placed.id] = (owned[placed.id] or 0) + 1
		end
	end
	return owned
end

return WildMechs
