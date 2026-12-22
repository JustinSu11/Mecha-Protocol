--!strict
-- Decides whether a build is a valid mech. The server has the final say; the builder shows the same answers.
-- MechLayout checks the shape: reaching the ground and the size limit.
local Paint = require("./Paint")
local Parts = require("./Parts")

local BuildRules = {}

-- `paint` is missing on a part that was never painted, and `finish` on one that never got a finish.
-- `parent` is the position in the list of the part this one hangs from, and `snap` is the snap it uses there.
-- `turn` is how many quarter turns the part is spun around that snap, from 1 to 3. It is missing on a part left as it came.
-- A build on the grid uses `cell` and `face` instead of `snap`, the way Robocraft built from cubes: `cell` is the grid
-- cell the part starts in, counted from the CPU's, and `face` is the side of the part it sits on, as a number in
-- `BuildRules.FACES`. There `parent` is worked out from which parts touch, and only helps the code that uses it.
export type Cell = { x: number, y: number, z: number }
export type Placed = {
	id: string,
	parent: number?,
	snap: number?,
	cell: Cell?,
	face: number?,
	turn: number?,
	paint: Paint.Coat?,
	finish: number?,
	-- On the CPU only: how many studs a grid cell is. Builds from before 10-stud cells have none.
	grid: number?,
}
export type Build = { Placed }

-- The load test in milestone 1 sets the real limit. A body built from cubes takes many more parts than one built on
-- snaps did: 100 with 20-stud cells, and 400 since Justin chose 10-stud cells on 2026-12-21 (the numbers are Claude's).
BuildRules.MAX_PARTS = 400
-- How far a cell may be from the CPU's on each axis. The size limit keeps real builds well inside it.
BuildRules.MAX_CELL = 24
-- How many studs a grid cell is, as the CPU of a build says it. Justin chose 10 on 2026-12-21, down from 20.
BuildRules.GRID = 10
-- The six sides of a grid cell, in the order `face` counts them: which way each points out of the part below.
BuildRules.FACES = { "Top", "Bottom", "Left", "Right", "Front", "Back" }
-- Parts every player has as many of as they like: the plain cubes that bodies are built from. Justin chose this for
-- the Scrap Frame on 2026-12-21, and the Scrap Cube is its one-cell size (Claude's reading).
BuildRules.FREE = {
	JunkFrame = true,
	JunkCube = true,
	JunkSlope = true,
	JunkCorner = true,
	JunkInnerCorner = true,
	JunkPyramid = true,
	JunkPoint = true,
	JunkCutCorner = true,
	JunkRoundSlope = true,
	JunkRoundCorner = true,
	JunkRoundInner = true,
	JunkHollowSlope = true,
	JunkHollowCorner = true,
	JunkHollowInner = true,
	JunkCone = true,
	JunkShortRod = true,
	JunkRod = true,
	JunkLongRod = true,
	JunkRodElbow = true,
	JunkRodHub = true,
} :: { [string]: boolean }
-- Every design of a free part is free, because only the look differs.
for id in table.clone(BuildRules.FREE) do
	for _, design in Parts.designs[id] do
		BuildRules.FREE[design] = true
	end
end

-- How many copies of a part a player can use.
function BuildRules.have(owned: { [string]: number }, id: string): number
	return if BuildRules.FREE[id] then math.huge else owned[id] or 0
end

-- Whether a build sits on the grid. Older builds hang from snaps.
function BuildRules.onGrid(build: Build): boolean
	return build[2] ~= nil and build[2].cell ~= nil
end

function BuildRules.power(build: Build): number
	local total = 0
	for _, placed in build do
		total += Parts.list[placed.id].power
	end
	return total
end

local function readCell(raw: unknown): Cell?
	if type(raw) ~= "table" then
		return nil
	end
	local data = raw :: { [string]: unknown }
	local x, y, z = data.x, data.y, data.z
	local limit = BuildRules.MAX_CELL
	for _, value in { x, y, z } do
		if type(value) ~= "number" or value % 1 ~= 0 or math.abs(value) > limit then
			return nil
		end
	end
	return { x = x :: number, y = y :: number, z = z :: number }
end

-- Reads a build from a client or a save without trusting it. Returns nothing if it isn't shaped like a build.
-- The result can still break the rules, so check `problems` before using it.
function BuildRules.read(raw: unknown): Build?
	if type(raw) ~= "table" then
		return nil
	end
	local build: Build = {}
	for index = 1, BuildRules.MAX_PARTS do
		local item = (raw :: { unknown })[index]
		if item == nil then
			break
		end
		if type(item) ~= "table" then
			return nil
		end
		local data = item :: { [string]: unknown }
		local id, parent, snap, turn = data.id, data.parent, data.snap, data.turn
		local cell, face = readCell(data.cell), data.face
		if
			(data.cell ~= nil and not cell) or (face ~= nil and (type(face) ~= "number" or not BuildRules.FACES[face]))
		then
			return nil
		end
		if type(id) ~= "string" then
			return nil
		end
		if turn ~= nil and turn ~= 0 and turn ~= 1 and turn ~= 2 and turn ~= 3 then
			return nil
		end
		if (parent ~= nil and type(parent) ~= "number") or (snap ~= nil and type(snap) ~= "number") then
			return nil
		end
		local grid = data.grid
		if grid ~= nil and (grid ~= BuildRules.GRID or index ~= 1) then
			return nil
		end
		local paint = Paint.read(data.paint)
		local finish = Paint.readFinish(data.finish)
		if (data.paint ~= nil and not paint) or (data.finish ~= nil and not finish) then
			return nil
		end
		build[index] = {
			id = id,
			parent = if type(parent) == "number" then parent else nil,
			snap = if type(snap) == "number" then snap else nil,
			cell = cell,
			face = if type(face) == "number" then face else nil,
			turn = if type(turn) == "number" and turn ~= 0 then turn else nil,
			paint = paint,
			finish = finish,
			grid = if grid ~= nil then BuildRules.GRID else nil,
		}
	end
	-- Anything else in the table means it wasn't a plain list, or it was too long.
	local count = 0
	for _ in raw :: { [unknown]: unknown } do
		count += 1
	end
	return if #build > 0 and count == #build then build else nil
end

-- Returns everything wrong with the build, in words the builder can show. An empty list means it is valid.
-- `owned` is how many copies of each part the player has.
function BuildRules.problems(build: Build, owned: { [string]: number }): { string }
	local problems: { string } = {}
	local counts: { [string]: number } = {}
	local kinds: { [string]: number } = {}
	local taken: { [string]: boolean } = {}
	local abilities = 0
	local grid = BuildRules.onGrid(build)

	if #build > BuildRules.MAX_PARTS then
		return { `Too many parts: {#build} of {BuildRules.MAX_PARTS}` }
	end
	for index, placed in build do
		local part = Parts.list[placed.id]
		if not part then
			return { `Part {index} doesn't exist` }
		end
		counts[placed.id] = (counts[placed.id] or 0) + 1
		kinds[part.kind] = (kinds[part.kind] or 0) + 1
		abilities += if part.ability then 1 else 0

		if index == 1 then
			if part.kind ~= "Cpu" or placed.parent ~= nil or placed.face ~= nil then
				table.insert(problems, "The build has to start from a CPU")
			end
			continue
		end
		-- On the grid, MechLayout checks where each part is and what holds it.
		if grid then
			if not placed.cell or not placed.face or not part.mount then
				table.insert(problems, `{part.name} isn't attached to anything`)
			end
			continue
		end
		-- A parent always comes earlier in the list, so every part leads back to the CPU and nothing can loop.
		local parent = if placed.parent and placed.parent < index then build[placed.parent] else nil
		local parentPart = parent and Parts.list[parent.id]
		if not parentPart or not placed.snap or not parentPart.snaps[placed.snap] or not part.mount then
			table.insert(problems, `{part.name} isn't attached to anything`)
			continue
		end
		local spot = `{placed.parent}:{placed.snap}`
		if taken[spot] then
			table.insert(problems, `{part.name} is in the same spot as another part`)
		end
		taken[spot] = true
	end

	if kinds.Cpu ~= 1 then
		table.insert(problems, "A mech needs exactly one CPU")
	end
	if not kinds.Movement then
		table.insert(problems, "A mech needs a movement part")
	end
	if not kinds.Weapon then
		table.insert(problems, "A mech needs a weapon")
	end
	if abilities > 1 then
		table.insert(problems, "A mech can only carry one ability part")
	end
	for id, count in counts do
		local have = BuildRules.have(owned, id)
		if count > have then
			table.insert(problems, `{Parts.list[id].name}: uses {count}, you own {have}`)
		end
	end
	return problems
end

return BuildRules
