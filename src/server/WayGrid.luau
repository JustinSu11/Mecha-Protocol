--!strict
--!native
-- Finds a way across uneven ground for a mech. The ground is a square grid of heights. A mech can't climb steep ground,
-- and has to keep some room from it. No Roblox objects, so Lune can test it.
local WayGrid = {}

-- `steps` is how many cells a side has, and `cell` how wide one is. The grid starts at `x` and `z`. `room` says for each
-- cell how many cells away the closest one is that a mech can't stand on. `exits` has a bit for each of the ways in AROUND
-- that a mech can take from there. A mech walks between any two cells with the same number in `area`, and `main` is the
-- number of the biggest area. A ledge that is too steep on every side is an area of its own.
export type Grid = {
	steps: number,
	cell: number,
	x: number,
	z: number,
	room: { number },
	exits: { number },
	area: { number },
	main: number,
}
export type Spot = { x: number, z: number, room: number }

-- The steepest ground that a mech still walks up, as rise over run. That is 45 degrees, the steepest climb in the design
-- doc. In two recorded matches on 2026-12-24 bots walked up ground this steep 87 times.
local STEEPEST = 1
-- A cliff that goes up this many studs from one cell to the next reaches a mech's body, so it needs room from it.
local WALL = 50
-- Where a mech only just fits costs this much more, so it keeps away from cliffs if it can. For each square that a way is
-- too narrow it costs as much as TIGHT squares in the open, so a mech only tries that when there is nothing else.
local JUST_FITS, TIGHT = 6, 100

-- Cells across, cells along, and how long that is. The four sides come first.
local AROUND = {
	{ 1, 0, 1 },
	{ -1, 0, 1 },
	{ 0, 1, 1 },
	{ 0, -1, 1 },
	{ 1, 1, math.sqrt(2) },
	{ 1, -1, math.sqrt(2) },
	{ -1, 1, math.sqrt(2) },
	{ -1, -1, math.sqrt(2) },
}
local BITS = { 1, 2, 4, 8, 16, 32, 64, 128 }
-- What a diagonal step costs more than a straight one.
local SLANT = math.sqrt(2) - 1

-- Which ways a mech can take from each cell, a bit for each one in AROUND. It only goes diagonally where it could also go
-- around either corner.
local function findExits(
	steps: number,
	cell: number,
	heights: { number | false },
	room: { number },
	rest: () -> ()
): { number }
	local exits = table.create(steps * steps, 0)
	local function isOpen(from: number, to: number): boolean
		local a, b = heights[from], heights[to]
		return room[from] > 0 and room[to] > 0 and a and b and math.abs(a - b) <= STEEPEST * cell or false
	end
	for index = 1, steps * steps do
		if index % steps == 0 then
			rest()
		end
		-- The cells on the rim of the grid are always closed, so this never leaves it.
		if room[index] > 0 then
			local found = 0
			for number, way in AROUND do
				local beside, below = index + way[1], index + way[2] * steps
				local other = below + way[1]
				local isStep = way[1] == 0 or way[2] == 0
				if
					if isStep
						then isOpen(index, other)
						else isOpen(index, beside) and isOpen(index, below) and isOpen(beside, other) and isOpen(
							below,
							other
						)
				then
					found += BITS[number]
				end
			end
			exits[index] = found
		end
	end
	return exits
end

-- Numbers the areas that a mech can walk around in, and says which one is the biggest.
local function findAreas(steps: number, exits: { number }, rest: () -> ()): ({ number }, number)
	local area: { number } = table.create(steps * steps, 0)
	local most, best, areas = 0, 0, 0
	for first = 1, steps * steps do
		if exits[first] == 0 or area[first] ~= 0 then
			continue
		end
		areas += 1
		area[first] = areas
		local found, at = { first }, 1
		while at <= #found do
			if at % steps == 0 then
				rest()
			end
			local index = found[at]
			for number = 1, 4 do
				local other = index + AROUND[number][2] * steps + AROUND[number][1]
				if bit32.btest(exits[index], BITS[number]) and area[other] == 0 then
					area[other] = areas
					table.insert(found, other)
				end
			end
			at += 1
		end
		if #found > most then
			most, best = #found, areas
		end
	end
	return area, best
end

-- `heights` has a row of cells along X for each step along Z. A cell without ground is `false`. `roofs` says how many
-- studs are free under what hangs over a cell, or is huge under the open sky, and `tall` is how high the mech is. It
-- calls `rest` again and again, so a big grid can take several frames.
function WayGrid.new(
	steps: number,
	cell: number,
	x: number,
	z: number,
	heights: { number | false },
	roofs: { number },
	tall: number,
	rest: (() -> ())?
): Grid
	assert(#heights == steps * steps and #roofs == #heights, "A way grid needs a height and a roof for each cell")
	local pause = rest or function() end
	local room: { number } = table.create(steps * steps, math.huge)
	local edge: { number } = {}
	for row = 0, steps - 1 do
		pause()
		for column = 0, steps - 1 do
			local index = row * steps + column + 1
			local height = heights[index]
			local isRim = row == 0 or row == steps - 1 or column == 0 or column == steps - 1
			local isOpen = not isRim and typeof(height) == "number" and roofs[index] >= tall
			if isOpen then
				for number = 1, 4 do
					local other = heights[index + AROUND[number][2] * steps + AROUND[number][1]]
					-- It stands right in front of a wall of rock.
					if other and other - (height :: number) > WALL then
						isOpen = false
					end
				end
			end
			if not isOpen then
				room[index] = 0
				table.insert(edge, index)
			end
		end
	end
	-- Goes outward from the closed cells, one ring at a time.
	local distance = 0
	while #edge > 0 do
		distance += 1
		local nextEdge: { number } = {}
		for at, index in edge do
			if at % steps == 0 then
				pause()
			end
			local column, row = (index - 1) % steps, (index - 1) // steps
			for _, way in AROUND do
				local a, b = column + way[1], row + way[2]
				if a >= 0 and a < steps and b >= 0 and b < steps then
					local other = b * steps + a + 1
					if room[other] > distance then
						room[other] = distance
						table.insert(nextEdge, other)
					end
				end
			end
		end
		edge = nextEdge
	end
	local exits = findExits(steps, cell, heights, room, pause)
	local area, main = findAreas(steps, exits, pause)
	return { steps = steps, cell = cell, x = x, z = z, room = room, exits = exits, area = area, main = main }
end

local function cellAt(grid: Grid, x: number, z: number): (number, number)
	return (x - grid.x) // grid.cell, (z - grid.z) // grid.cell
end

local function roomAt(grid: Grid, column: number, row: number): number
	if column < 0 or column >= grid.steps or row < 0 or row >= grid.steps then
		return 0
	end
	return grid.room[row * grid.steps + column + 1]
end

local function areaAt(grid: Grid, column: number, row: number): number
	return if roomAt(grid, column, row) > 0 then grid.area[row * grid.steps + column + 1] else 0
end

function WayGrid.isInside(grid: Grid, x: number, z: number): boolean
	local column, row = cellAt(grid, x, z)
	return column >= 0 and column < grid.steps and row >= 0 and row < grid.steps
end

-- How many cells of room a mech needs that reaches `half` studs to each side.
function WayGrid.roomFor(grid: Grid, half: number): number
	return math.ceil(half / grid.cell + 0.5)
end

-- Whether a mech can go from one cell to another one beside it.
local function hasExit(grid: Grid, from: number, to: number): boolean
	for number, way in AROUND do
		if from + way[2] * grid.steps + way[1] == to then
			return bit32.btest(grid.exits[from], BITS[number])
		end
	end
	return false
end

-- Whether a mech that needs so many cells of `room` can go straight from one place to another. Where it starts and where
-- it goes can be closer to a wreck than that, so there it only has to get away from it.
function WayGrid.isStraight(grid: Grid, fromX: number, fromZ: number, toX: number, toZ: number, room: number): boolean
	local alongX, alongZ = toX - fromX, toZ - fromZ
	local long = math.sqrt(alongX * alongX + alongZ * alongZ) / grid.cell
	local count = math.ceil(long * 2)
	local first = roomAt(grid, cellAt(grid, fromX, fromZ))
	local last = roomAt(grid, cellAt(grid, toX, toZ))
	local before: number? = nil
	for index = 0, count do
		local share = if count == 0 then 0 else index / count
		local column, row = cellAt(grid, fromX + alongX * share, fromZ + alongZ * share)
		local least = math.min(room, first + long * share, last + long * (1 - share))
		if roomAt(grid, column, row) < math.floor(least) then
			return false
		end
		local here = row * grid.steps + column + 1
		local isOpen = before and grid.room[before] > 0 and grid.room[here] > 0
		if before and before ~= here and isOpen and not hasExit(grid, before, here) then
			return false
		end
		before = here
	end
	return true
end

-- It asks for a rest after this many cells, which takes well under a millisecond.
local REST_AFTER = 100

-- The closest cell in an area, up to this many studs away.
local FARTHEST = 640
local function closest(grid: Grid, x: number, z: number, area: number): number?
	local column, row = cellAt(grid, x, z)
	local best: number?, least = nil, math.huge
	for ring = 0, FARTHEST // grid.cell do
		if ring * ring > least then
			break
		end
		for a = -ring, ring do
			-- Only the cells on the rim of this ring.
			for b = -ring, ring, if math.abs(a) == ring then 1 else math.max(ring * 2, 1) do
				local far = a * a + b * b
				if far < least and areaAt(grid, column + a, row + b) == area then
					best, least = (row + b) * grid.steps + column + a + 1, far
				end
			end
		end
	end
	return best
end

-- A heap that gives back the cell with the lowest number first.
local function push(cells: { number }, keys: { number }, cell: number, key: number)
	local at = #cells + 1
	while at > 1 do
		local above = at // 2
		if keys[above] <= key then
			break
		end
		cells[at], keys[at] = cells[above], keys[above]
		at = above
	end
	cells[at], keys[at] = cell, key
end

local function pop(cells: { number }, keys: { number }): number
	local first, last = cells[1], #cells
	local cell, key = table.remove(cells) :: number, table.remove(keys) :: number
	last -= 1
	if last > 0 then
		local at = 1
		while at * 2 <= last do
			local below = at * 2
			if below < last and keys[below + 1] < keys[below] then
				below += 1
			end
			if keys[below] >= key then
				break
			end
			cells[at], keys[at] = cells[below], keys[below]
			at = below
		end
		cells[at], keys[at] = cell, key
	end
	return first
end

-- The spots a mech passes on its way, the last one closest to where it wants to go. `room` is how many cells it needs
-- around it. Where no way is that wide, it takes the widest one. Returns nothing if there is no ground close by. A long
-- way takes a while to find, so it calls `rest` again and again.
function WayGrid.find(
	grid: Grid,
	fromX: number,
	fromZ: number,
	toX: number,
	toZ: number,
	room: number,
	rest: (() -> ())?
): { Spot }?
	-- A mech on a ledge jumps down from it, unless what it is after stands on the same one.
	local here, there = areaAt(grid, cellAt(grid, fromX, fromZ)), areaAt(grid, cellAt(grid, toX, toZ))
	local area = if here ~= 0 and here == there then here else grid.main
	local start, goal = closest(grid, fromX, fromZ, area), closest(grid, toX, toZ, area)
	if not start or not goal then
		return nil
	end
	local steps, rooms, exits = grid.steps, grid.room, grid.exits
	local goalColumn, goalRow = (goal - 1) % steps, (goal - 1) // steps
	-- What a cell costs, by its room.
	local prices: { number } = {}
	for free = 1, room do
		prices[free] = JUST_FITS + TIGHT * (room - free)
	end
	local cost: { number } = table.create(steps * steps, math.huge)
	local before: { number } = table.create(steps * steps, 0)
	local done: { boolean } = table.create(steps * steps, false)
	local offsets: { number } = {}
	for number, way in AROUND do
		offsets[number] = way[2] * steps + way[1]
	end
	local cells: { number }, keys: { number } = {}, {}
	local count = 0
	cost[start] = 0
	push(cells, keys, start, 0)
	while #cells > 0 do
		count += 1
		if rest and count % REST_AFTER == 0 then
			rest()
		end
		local index = pop(cells, keys)
		if index == goal then
			break
		end
		if done[index] then
			continue
		end
		done[index] = true
		local open = exits[index]
		local column, row = (index - 1) % steps, (index - 1) // steps
		local soFar = cost[index]
		for number = 1, 8 do
			if bit32.btest(open, BITS[number]) then
				local other = index + offsets[number]
				local way = AROUND[number]
				local total = soFar + way[3] * (prices[rooms[other]] or 1)
				if total < cost[other] then
					cost[other], before[other] = total, index
					-- How far it still is at least, in straight and diagonal steps.
					local a, b = math.abs(column + way[1] - goalColumn), math.abs(row + way[2] - goalRow)
					push(cells, keys, other, total + (if a > b then a + SLANT * b else b + SLANT * a))
				end
			end
		end
	end
	if cost[goal] == math.huge then
		return nil
	end
	local spots: { Spot } = {}
	local at = goal
	while at ~= 0 do
		local column, row = (at - 1) % steps, (at - 1) // steps
		table.insert(spots, {
			x = grid.x + (column + 0.5) * grid.cell,
			z = grid.z + (row + 0.5) * grid.cell,
			room = rooms[at],
		})
		at = before[at]
	end
	-- They were found from the goal back.
	for index = 1, #spots // 2 do
		local other = #spots + 1 - index
		spots[index], spots[other] = spots[other], spots[index]
	end
	return spots
end

return WayGrid
