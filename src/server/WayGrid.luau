--!strict
-- Finds a way across uneven ground for a mech. The ground is a square grid of heights. A mech can't climb steep ground,
-- and has to keep some room from it. No Roblox objects, so Lune can test it.
local WayGrid = {}

-- `steps` is how many cells a side has, and `cell` how wide one is. The grid starts at `x` and `z`. `room` says for each
-- cell how many cells away the closest one is that a mech can't stand on.
export type Grid = { steps: number, cell: number, x: number, z: number, room: { number } }
export type Spot = { x: number, z: number }

-- The steepest ground that a mech still walks up, as rise over run. That is 33 degrees.
local STEEPEST = 0.65
-- Ground right beside a cliff costs this much more, so a mech keeps away from it if it can.
local BESIDE_CLIFF = 1.5

local SIDES = { { 1, 0, 1 }, { -1, 0, 1 }, { 0, 1, 1 }, { 0, -1, 1 } }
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

-- `heights` has a row of cells along X for each step along Z. A cell without ground is `false`. `roofs` says how many
-- studs are free under what hangs over a cell, or is huge under the open sky, and `tall` is how high the mech is.
function WayGrid.new(
	steps: number,
	cell: number,
	x: number,
	z: number,
	heights: { number | false },
	roofs: { number },
	tall: number
): Grid
	assert(#heights == steps * steps and #roofs == #heights, "A way grid needs a height and a roof for each cell")
	-- What a mech can stand on: ground with enough room over it.
	local function groundAt(index: number): number | false
		return if roofs[index] >= tall then heights[index] else false
	end
	local room: { number } = table.create(steps * steps, math.huge)
	local edge: { number } = {}
	for row = 0, steps - 1 do
		for column = 0, steps - 1 do
			local index = row * steps + column + 1
			local height = groundAt(index)
			local isOpen = true
			for _, side in SIDES do
				local a, b = column + side[1], row + side[2]
				local other = if a >= 0
						and a < steps
						and b >= 0
						and b < steps
					then groundAt(b * steps + a + 1)
					else false
				local isLevel = typeof(height) == "number"
					and typeof(other) == "number"
					and math.abs(other - height) <= STEEPEST * cell
				if not isLevel then
					isOpen = false
					break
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
		for _, index in edge do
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
	return { steps = steps, cell = cell, x = x, z = z, room = room }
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

function WayGrid.isInside(grid: Grid, x: number, z: number): boolean
	local column, row = cellAt(grid, x, z)
	return column >= 0 and column < grid.steps and row >= 0 and row < grid.steps
end

-- Whether a mech can go straight from one place to another. `half` is how far it reaches to each side, in studs, so its
-- shoulder doesn't catch on a corner beside the line either.
function WayGrid.isStraight(grid: Grid, fromX: number, fromZ: number, toX: number, toZ: number, half: number): boolean
	local alongX, alongZ = toX - fromX, toZ - fromZ
	local long = math.sqrt(alongX * alongX + alongZ * alongZ)
	local count = math.ceil(long / (grid.cell / 2))
	local aside = math.ceil(half / (grid.cell / 2))
	for index = 0, count do
		local share = if count == 0 then 0 else index / count
		local x, z = fromX + alongX * share, fromZ + alongZ * share
		for side = -aside, aside do
			local off = if side == 0 or long == 0 then 0 else side / aside * half / long
			local column, row = cellAt(grid, x - alongZ * off, z + alongX * off)
			if roomAt(grid, column, row) < 1 then
				return false
			end
		end
	end
	return true
end

-- The closest cell with enough room, up to a few cells away.
local FARTHEST = 8
local function closest(grid: Grid, x: number, z: number, room: number): number?
	local column, row = cellAt(grid, x, z)
	local best: number?, least = nil, math.huge
	for a = -FARTHEST, FARTHEST do
		for b = -FARTHEST, FARTHEST do
			local far = a * a + b * b
			if far < least and roomAt(grid, column + a, row + b) >= room then
				best, least = (row + b) * grid.steps + column + a + 1, far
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

-- The spots a mech passes on its way, the last one closest to where it wants to go. `room` is how many cells it wants
-- around it. Returns nothing if there is no way.
function WayGrid.find(grid: Grid, fromX: number, fromZ: number, toX: number, toZ: number, room: number): { Spot }?
	local start, goal = closest(grid, fromX, fromZ, room), closest(grid, toX, toZ, room)
	if not start or not goal then
		return nil
	end
	local steps = grid.steps
	local goalColumn, goalRow = (goal - 1) % steps, (goal - 1) // steps
	local cost: { [number]: number } = { [start] = 0 }
	local before: { [number]: number } = {}
	local done: { [number]: boolean } = {}
	local cells: { number }, keys: { number } = {}, {}
	push(cells, keys, start, 0)
	while #cells > 0 do
		local index = pop(cells, keys)
		if index == goal then
			break
		end
		if done[index] then
			continue
		end
		done[index] = true
		local column, row = (index - 1) % steps, (index - 1) // steps
		for _, way in AROUND do
			local a, b = column + way[1], row + way[2]
			local free = roomAt(grid, a, b)
			-- It doesn't go diagonally past a closed corner.
			local isWide = roomAt(grid, a, row) >= room and roomAt(grid, column, b) >= room
			if free >= room and isWide then
				local other = b * steps + a + 1
				local total = cost[index] + way[3] * (if free <= room then BESIDE_CLIFF else 1)
				if total < (cost[other] or math.huge) then
					cost[other], before[other] = total, index
					-- How far it still is at least, in straight and diagonal steps.
					local far, near = math.abs(a - goalColumn), math.abs(b - goalRow)
					push(cells, keys, other, total + math.max(far, near) + (math.sqrt(2) - 1) * math.min(far, near))
				end
			end
		end
	end
	if not cost[goal] then
		return nil
	end
	local spots: { Spot } = {}
	local at: number? = goal
	while at do
		local column, row = (at - 1) % steps, (at - 1) // steps
		table.insert(spots, 1, { x = grid.x + (column + 0.5) * grid.cell, z = grid.z + (row + 0.5) * grid.cell })
		at = before[at]
	end
	return spots
end

return WayGrid
