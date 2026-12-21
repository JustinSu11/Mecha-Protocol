--!strict
-- Works out where every part of a build sits, using only the part list. Models are just a skin on top,
-- so a wrong model can't change a mech's shape. The mech faces -Z and the CPU's middle is at 0, 0, 0.
local BuildRules = require("./BuildRules")
local Parts = require("./Parts")

local MechLayout = {}

export type Vec = { x: number, y: number, z: number }
-- Where the part's middle is and which way its own right, up and back point.
export type Spot = { position: Vec, right: Vec, up: Vec, back: Vec }

-- The widest a mech can be in any direction, in studs, so it fits through the airlocks.
MechLayout.MAX_SIZE = 120

local function vec(x: number, y: number, z: number): Vec
	return { x = x, y = y, z = z }
end

local FACES: { [Parts.Face]: Vec } = {
	Top = vec(0, 1, 0),
	Bottom = vec(0, -1, 0),
	Left = vec(-1, 0, 0),
	Right = vec(1, 0, 0),
	Front = vec(0, 0, -1),
	Back = vec(0, 0, 1),
}

local function add(a: Vec, b: Vec, scale: number): Vec
	return vec(a.x + b.x * scale, a.y + b.y * scale, a.z + b.z * scale)
end

local function dot(a: Vec, b: Vec): number
	return a.x * b.x + a.y * b.y + a.z * b.z
end

local function cross(a: Vec, b: Vec): Vec
	return vec(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x)
end

-- Turns a direction from a part's own space into the mech's space.
local function outward(spot: Spot, v: Vec): Vec
	return add(add(add(vec(0, 0, 0), spot.right, v.x), spot.up, v.y), spot.back, v.z)
end

-- Turns `v` by the smallest turn that takes `from` to `to`. Both are face directions.
local function turn(v: Vec, from: Vec, to: Vec): Vec
	local facing = dot(from, to)
	if facing == 1 then
		return v
	end
	if facing == -1 then
		-- Half a turn. Spin around the up axis when possible, so the part stays upright.
		local axis = if from.y == 0 then vec(0, 1, 0) else vec(1, 0, 0)
		return add(vec(-v.x, -v.y, -v.z), axis, 2 * dot(v, axis))
	end
	local axis = cross(from, to)
	return add(cross(axis, v), axis, dot(axis, v))
end

-- A point on one of the part's faces, in the part's own space. `height` moves it up a side, from -1 to 1.
local function pointOn(part: Parts.Part, face: Parts.Face, shift: number, height: number?): Vec
	local out = FACES[face]
	local half = vec(part.size[1] / 2, part.size[2] / 2, part.size[3] / 2)
	local point = vec(out.x * half.x, out.y * half.y, out.z * half.z)
	if out.x == 0 then
		point.x = shift * half.x
	else
		point.z = shift * half.z
	end
	if out.y == 0 then
		point.y = (height or 0) * half.y
	end
	return point
end

-- Where one of a placed part's snaps is, in the mech's space.
function MechLayout.snapPoint(build: BuildRules.Build, spots: { Spot }, index: number, snap: number): Vec
	local part, spot = Parts.list[build[index].id], spots[index]
	local at = part.snaps[snap]
	return add(spot.position, outward(spot, pointOn(part, at.face, at.shift)), 1)
end

-- Which way one of a placed part's snaps points, in the mech's space.
function MechLayout.snapOut(build: BuildRules.Build, spots: { Spot }, index: number, snap: number): Vec
	return outward(spots[index], FACES[Parts.list[build[index].id].snaps[snap].face])
end

-- Where a part would sit on a snap of a placed part, spun `turns` quarter turns around that snap.
-- The builder uses it to show a part before it is added.
function MechLayout.spotFor(
	build: BuildRules.Build,
	spots: { Spot },
	id: string,
	parent: number,
	snap: number,
	turns: number?
): Spot
	local part = Parts.list[id]
	assert(part.mount, "Can't lay out a part without a mount")
	local parentSpot = spots[parent]
	local out = FACES[Parts.list[build[parent].id].snaps[snap].face]

	-- The mount has to face straight into the snap.
	local from = FACES[part.mount]
	local to = vec(-out.x, -out.y, -out.z)
	local right, up, back = turn(FACES.Right, from, to), turn(FACES.Top, from, to), turn(FACES.Back, from, to)
	for _ = 1, turns or 0 do
		right = add(cross(out, right), out, dot(out, right))
		up = add(cross(out, up), out, dot(out, up))
		back = add(cross(out, back), out, dot(out, back))
	end
	local spot: Spot = {
		position = vec(0, 0, 0),
		right = outward(parentSpot, right),
		up = outward(parentSpot, up),
		back = outward(parentSpot, back),
	}
	-- A drone floats off its snap.
	local joint = add(MechLayout.snapPoint(build, spots, parent, snap), outward(parentSpot, out), part.gap or 0)
	spot.position = add(joint, outward(spot, pointOn(part, part.mount, 0, part.mountHeight)), -1)
	return spot
end

-- The grid --------------------------------------------------------------------------------------------------------
-- Builds on the grid are made from cubes the size of the CPU, like Robocraft's. Justin chose this on 2026-12-21.

-- How wide a grid cell is, in studs: the size of the CPU and of a frame.
MechLayout.CELL = 20

export type Cell = BuildRules.Cell
-- Where a part would go: the cell it starts in and the side of it that sits on the part below, as in `Placed`.
export type Target = { cell: Cell, face: number }

local function cellKey(c: Cell): string
	return `{c.x},{c.y},{c.z}`
end
MechLayout.cellKey = cellKey

-- Which way side number `face` points.
function MechLayout.faceOut(face: number): Vec
	return FACES[BuildRules.FACES[face] :: Parts.Face]
end

-- The side number that points along `v`, the axis it is mostly along.
function MechLayout.faceAlong(v: Vec): number
	local ax, ay, az = math.abs(v.x), math.abs(v.y), math.abs(v.z)
	if ay >= ax and ay >= az then
		return if v.y >= 0 then 1 else 2
	elseif ax >= az then
		return if v.x >= 0 then 4 else 3
	end
	return if v.z >= 0 then 6 else 5
end

-- The cell a point is in. The CPU's cell is 0, 0, 0 and its middle is the middle of the mech.
function MechLayout.cellAt(point: Vec): Cell
	local size = MechLayout.CELL
	return {
		x = math.floor(point.x / size + 0.5),
		y = math.floor(point.y / size + 0.5),
		z = math.floor(point.z / size + 0.5),
	}
end

local function component(v: Vec, axis: string): number
	return if axis == "x" then v.x elseif axis == "y" then v.y else v.z
end

-- Where a part goes on the grid and which cells it takes. It sits on the side of the cell below `cell`, the way `face`
-- points, turned `turns` quarter turns. Every cell it reaches by more than half is its own, at least one each way.
-- Across that side, a part wider than one cell grows toward its own right, top or front, so turning it moves it.
function MechLayout.gridSpot(id: string, cell: Cell, face: number, turns: number?): (Spot, { Cell })
	local part = Parts.list[id]
	assert(part.mount, "Can't lay out a part without a mount")
	local out = MechLayout.faceOut(face)
	local from = FACES[part.mount]
	local to = vec(-out.x, -out.y, -out.z)
	local right, up, back = turn(FACES.Right, from, to), turn(FACES.Top, from, to), turn(FACES.Back, from, to)
	for _ = 1, turns or 0 do
		right = add(cross(out, right), out, dot(out, right))
		up = add(cross(out, up), out, dot(out, up))
		back = add(cross(out, back), out, dot(out, back))
	end
	local size = MechLayout.CELL
	local center = vec(cell.x * size, cell.y * size, cell.z * size)
	local position = vec(0, 0, 0)
	local spans: { [string]: { number } } = {}
	for _, axis in { "x", "y", "z" } do
		local extent = math.abs(component(right, axis)) * part.size[1]
			+ math.abs(component(up, axis)) * part.size[2]
			+ math.abs(component(back, axis)) * part.size[3]
		local middle = component(center, axis)
		local along = component(out, axis)
		local count: number
		local first: number
		local step: number
		if along ~= 0 then
			-- From the side it sits on, outward. A drone floats its gap away.
			local gap = part.gap or 0
			count = math.max(1, math.floor((extent + gap) / size + 0.5))
			middle = middle - along * size / 2 + along * (extent / 2 + gap)
			first, step = component(cell, axis), along
		else
			count = math.max(1, math.floor(extent / size + 0.5))
			-- Grows toward whichever of the part's own right, top or front lies along this axis, so a long gun reaches
			-- forward past the cube it sits on.
			local grow = component(right, axis) + component(up, axis) - component(back, axis)
			step = if grow < 0 then -1 else 1
			middle += step * (count - 1) * size / 2
			first = component(cell, axis)
		end
		spans[axis] = { first, step, count }
		if axis == "x" then
			position.x = middle
		elseif axis == "y" then
			position.y = middle
		else
			position.z = middle
		end
	end
	local cells: { Cell } = {}
	local sx, sy, sz = spans.x, spans.y, spans.z
	for i = 0, sx[3] - 1 do
		for j = 0, sy[3] - 1 do
			for k = 0, sz[3] - 1 do
				table.insert(cells, { x = sx[1] + i * sx[2], y = sy[1] + j * sy[2], z = sz[1] + k * sz[2] })
			end
		end
	end
	return { position = position, right = right, up = up, back = back }, cells
end

-- Whether a part holds whatever is put on it: the CPU, frames and anything else built to carry parts. Guns, legs and
-- plates don't, like Robocraft's weapons and wheels.
function MechLayout.holds(id: string): boolean
	return #Parts.list[id].snaps > 0
end

-- The cells of every part of a grid build, and which part is in each cell.
function MechLayout.cells(build: BuildRules.Build): ({ { Cell } }, { [string]: number })
	local each: { { Cell } } = { { { x = 0, y = 0, z = 0 } } }
	local taken: { [string]: number } = { [cellKey({ x = 0, y = 0, z = 0 })] = 1 }
	for index = 2, #build do
		local placed = build[index]
		local _, cells = MechLayout.gridSpot(placed.id, placed.cell :: Cell, placed.face :: number, placed.turn)
		each[index] = cells
		for _, c in cells do
			local key = cellKey(c)
			taken[key] = taken[key] or index
		end
	end
	return each, taken
end

local NEIGHBORS = { vec(1, 0, 0), vec(-1, 0, 0), vec(0, 1, 0), vec(0, -1, 0), vec(0, 0, 1), vec(0, 0, -1) }

local function shifted(c: Cell, by: Vec): Cell
	return { x = c.x + by.x, y = c.y + by.y, z = c.z + by.z }
end

-- Which parts hold each other. A part is held by what is under the side it sits on, if that part holds things.
-- Two parts that both hold things are joined wherever they touch, like Robocraft's cubes. An older build is joined
-- the way it hangs from its snaps.
function MechLayout.links(build: BuildRules.Build): { { number } }
	local links: { { number } } = {}
	for index in build do
		links[index] = {}
	end
	local function join(a: number, b: number)
		if a ~= b and not table.find(links[a], b) then
			table.insert(links[a], b)
			table.insert(links[b], a)
		end
	end
	if not BuildRules.onGrid(build) then
		for index, placed in build do
			if placed.parent and build[placed.parent] then
				join(index, placed.parent)
			end
		end
		return links
	end
	local each, taken = MechLayout.cells(build)
	for index, placed in build do
		local holds = MechLayout.holds(placed.id)
		if index > 1 then
			local inward = MechLayout.faceOut(placed.face :: number)
			for _, c in each[index] do
				local below = taken[cellKey(shifted(c, vec(-inward.x, -inward.y, -inward.z)))]
				if below and MechLayout.holds(build[below].id) then
					join(index, below)
				end
			end
		end
		if holds then
			for _, c in each[index] do
				for _, by in NEIGHBORS do
					local other = taken[cellKey(shifted(c, by))]
					if other and MechLayout.holds(build[other].id) then
						join(index, other)
					end
				end
			end
		end
	end
	return links
end

-- Puts a grid build in order from the CPU outward and sets each part's `parent` to a part it hangs from, closer to
-- the CPU. Parts nothing holds are left out, and so is a part in a cell another part already takes.
-- Returns the tidy build and how many parts were left out.
function MechLayout.tidy(build: BuildRules.Build): (BuildRules.Build, number)
	if not BuildRules.onGrid(build) then
		return build, 0
	end
	-- A part in a taken cell goes, earlier parts first.
	local kept: BuildRules.Build = { build[1] }
	local taken: { [string]: boolean } = { [cellKey({ x = 0, y = 0, z = 0 })] = true }
	for index = 2, #build do
		local placed = build[index]
		if placed.cell and placed.face and Parts.list[placed.id] and Parts.list[placed.id].mount then
			local _, cells = MechLayout.gridSpot(placed.id, placed.cell, placed.face, placed.turn)
			local free = true
			for _, c in cells do
				free = free and not taken[cellKey(c)]
			end
			if free then
				for _, c in cells do
					taken[cellKey(c)] = true
				end
				table.insert(kept, placed)
			end
		end
	end
	local links = MechLayout.links(kept)
	local order, parentOf = { 1 }, { [1] = 0 }
	local at = 1
	while order[at] do
		local index = order[at]
		local next = table.clone(links[index])
		table.sort(next)
		for _, other in next do
			if parentOf[other] == nil then
				parentOf[other] = index
				table.insert(order, other)
			end
		end
		at += 1
	end
	local newIndex: { [number]: number } = {}
	for position, index in order do
		newIndex[index] = position
	end
	local tidy: BuildRules.Build = {}
	for position, index in order do
		local placed = table.clone(kept[index])
		placed.snap = nil
		placed.parent = if position == 1 then nil else newIndex[parentOf[index]]
		tidy[position] = placed
	end
	return tidy, #build - #tidy
end

-- Moves an older build, which hangs from snaps, onto the grid: every part goes in the cell its snap is in, turned as
-- close as it can to how it was. Parts that end up in a taken cell or held by nothing are left out.
-- Returns the build on the grid and how many parts were left out.
function MechLayout.toGrid(build: BuildRules.Build): (BuildRules.Build, number)
	if #build < 2 or BuildRules.onGrid(build) then
		return build, 0
	end
	local spots = MechLayout.place(build)
	local moved: BuildRules.Build = { table.clone(build[1]) }
	moved[1].parent, moved[1].snap = nil, nil
	for index = 2, #build do
		local placed = build[index]
		local out = MechLayout.snapOut(build, spots, placed.parent :: number, placed.snap :: number)
		local face = MechLayout.faceAlong(out)
		local point = MechLayout.snapPoint(build, spots, placed.parent :: number, placed.snap :: number)
		local size = MechLayout.CELL / 2
		local cell = MechLayout.cellAt(add(point, MechLayout.faceOut(face), size))
		local old = spots[index]
		local best, bestScore = 0, -math.huge
		for turns = 0, 3 do
			local spot = MechLayout.gridSpot(placed.id, cell, face, turns)
			local score = dot(spot.right, old.right) + dot(spot.up, old.up) + dot(spot.back, old.back)
			if score > bestScore then
				best, bestScore = turns, score
			end
		end
		local copy = table.clone(placed)
		copy.parent, copy.snap = nil, nil
		copy.cell, copy.face, copy.turn = cell, face, if best ~= 0 then best else nil
		table.insert(moved, copy)
	end
	local tidy = MechLayout.tidy(moved)
	return tidy, #build - #tidy
end

-- Reads a build like BuildRules.read, and moves an older one onto the grid.
function MechLayout.read(raw: unknown): BuildRules.Build?
	local build = BuildRules.read(raw)
	if not build then
		return nil
	end
	if BuildRules.onGrid(build) then
		return (MechLayout.tidy(build))
	end
	-- An older build that isn't attached properly can't be laid out, so it stays as it is and fails its checks.
	for index = 2, #build do
		local placed = build[index]
		local parent = placed.parent and build[placed.parent]
		if not parent or (placed.parent :: number) >= index or not placed.snap or not Parts.list[parent.id] then
			return build
		end
		if not Parts.list[parent.id].snaps[placed.snap] or not Parts.list[placed.id] then
			return build
		end
	end
	return (MechLayout.toGrid(build))
end

-- Only call this with a build that BuildRules accepts.
function MechLayout.place(build: BuildRules.Build): { Spot }
	local spots: { Spot } = { { position = vec(0, 0, 0), right = FACES.Right, up = FACES.Top, back = FACES.Back } }
	if BuildRules.onGrid(build) then
		for index = 2, #build do
			local placed = build[index]
			spots[index] = (MechLayout.gridSpot(placed.id, placed.cell :: Cell, placed.face :: number, placed.turn))
		end
		return spots
	end
	for index = 2, #build do
		local placed = build[index]
		assert(placed.parent and placed.snap, "Can't lay out an invalid build")
		spots[index] = MechLayout.spotFor(build, spots, placed.id, placed.parent, placed.snap, placed.turn)
	end
	return spots
end

-- The lowest and highest corner of one part.
local function reach(part: Parts.Part, spot: Spot): (Vec, Vec)
	local w, h, d = part.size[1] / 2, part.size[2] / 2, part.size[3] / 2
	local half = vec(
		math.abs(spot.right.x) * w + math.abs(spot.up.x) * h + math.abs(spot.back.x) * d,
		math.abs(spot.right.y) * w + math.abs(spot.up.y) * h + math.abs(spot.back.y) * d,
		math.abs(spot.right.z) * w + math.abs(spot.up.z) * h + math.abs(spot.back.z) * d
	)
	return add(spot.position, half, -1), add(spot.position, half, 1)
end

-- The lowest and highest corner of the whole mech.
function MechLayout.bounds(build: BuildRules.Build, spots: { Spot }): (Vec, Vec)
	local low, high = vec(math.huge, math.huge, math.huge), vec(-math.huge, -math.huge, -math.huge)
	for index, placed in build do
		local from, to = reach(Parts.list[placed.id], spots[index])
		low = vec(math.min(low.x, from.x), math.min(low.y, from.y), math.min(low.z, from.z))
		high = vec(math.max(high.x, to.x), math.max(high.y, to.y), math.max(high.z, to.z))
	end
	return low, high
end

-- Parts may touch, and sink into each other by less than this many studs.
local SLACK = 0.05

-- Whether a part at `spot` would sit inside a part of the build. Every part is a box turned by quarter turns,
-- so comparing corners is exact.
function MechLayout.overlaps(build: BuildRules.Build, spots: { Spot }, id: string, spot: Spot): boolean
	local low, high = reach(Parts.list[id], spot)
	for index, placed in build do
		local from, to = reach(Parts.list[placed.id], spots[index])
		if
			low.x < to.x - SLACK
			and high.x > from.x + SLACK
			and low.y < to.y - SLACK
			and high.y > from.y + SLACK
			and low.z < to.z - SLACK
			and high.z > from.z + SLACK
		then
			return true
		end
	end
	return false
end

-- Whether a movement part stands on the ground, which is as low as the lowest part. A hover pad anywhere counts.
function MechLayout.grounded(build: BuildRules.Build, spots: { Spot }): boolean
	local low = MechLayout.bounds(build, spots)
	for index, placed in build do
		local part = Parts.list[placed.id]
		-- Hover pads float on air, so like Robocraft's hovers they count wherever they sit.
		if Parts.jobs[placed.id] == "HoverPad" then
			return true
		end
		if part.kind == "Movement" and reach(part, spots[index]).y <= low.y + 0.01 then
			return true
		end
	end
	return false
end

-- Legs and wheels this much above the ground still reach it when the mech moves, in studs.
local HANGS = 2

-- How far the highest leg, wheel or track hangs above the ground, or nothing if all of them stand on it. The shorter
-- legs of a mixed set hang in the air. Hover pads never touch the ground, so they don't count.
function MechLayout.hanging(build: BuildRules.Build, spots: { Spot }): number?
	local low = MechLayout.bounds(build, spots)
	local most = 0
	for index, placed in build do
		local part = Parts.list[placed.id]
		if part.kind == "Movement" and Parts.jobs[placed.id] ~= "HoverPad" then
			most = math.max(most, reach(part, spots[index]).y - low.y)
		end
	end
	return if most > HANGS then most else nil
end

-- What is wrong with the mech's shape. Like BuildRules.problems, an empty list means it is fine.
function MechLayout.problems(build: BuildRules.Build): { string }
	local problems: { string } = {}
	if BuildRules.onGrid(build) then
		local _, dropped = MechLayout.tidy(build)
		if dropped > 0 then
			-- Every part has its own cells and leads back to the CPU, as Robocraft's cubes did.
			return {
				if dropped == 1 then "A part isn't held by anything" else `{dropped} parts aren't held by anything`,
			}
		end
	end
	local spots = MechLayout.place(build)
	local low, high = MechLayout.bounds(build, spots)
	local sizes: { [string]: number } = { width = high.x - low.x, height = high.y - low.y, length = high.z - low.z }
	for name, size in sizes do
		if size > MechLayout.MAX_SIZE then
			table.insert(problems, `Too big: the {name} is {math.ceil(size)} of {MechLayout.MAX_SIZE} studs`)
		end
	end
	if not MechLayout.grounded(build, spots) then
		table.insert(problems, "No movement part reaches the ground")
	end
	return problems
end

return MechLayout
