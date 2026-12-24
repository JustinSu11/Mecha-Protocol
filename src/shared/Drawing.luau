--!strict
-- The drawing on a mech with the Blueprint look: a line along every edge of its body, thin ones between its cubes, and on
-- each side the true width and height in studs. src/client/MechLooks.luau puts it on the mech, and `models/looks/Blueprint.py`
-- makes the pieces. The edges on guns, legs and other parts come from PartEdgesLegs.luau,
-- PartEdgesGuns.luau and PartEdgesOther.luau.
local Looks = require("./Looks")
local MechLayout = require("./MechLayout")
local PartEdgesGuns = require("./PartEdgesGuns")
local PartEdgesLegs = require("./PartEdgesLegs")
local PartEdgesOther = require("./PartEdgesOther")

local Drawing = {}

type Vec = MechLayout.Vec
type Cell = MechLayout.Cell
-- `cell` is a cube it lies on. Both ends are counted from the middle of the mech. A Rule belongs to a measurement.
export type Line = { piece: "Line" | "Thin" | "Rule", cell: Cell, from: Vec, to: Vec }
-- One sign of a measurement on a flat side. `right` and `up` are the ways it is written, seen from outside.
export type Mark = { piece: string, cell: Cell, at: Vec, right: Vec, up: Vec }
-- A flat piece of the body that the climbing light passes. `low` and `high` are the middles of its lower and upper end,
-- and `wide` is how long both are, to the left and right seen from outside.
export type Wall = { cell: Cell, face: number, low: Vec, high: Vec, right: Vec, wide: number }
-- An edge on one mesh of a part, counted from the middle of that mesh.
export type PartLine = { mesh: string, from: Vec, to: Vec }

-- The most lines on one mech: close by, and on phones or further away.
Drawing.MOST, Drawing.MOST_LIGHT = 160, 60
-- The same for the edges on its parts, all of them together. They are shared out evenly.
Drawing.MOST_PARTS, Drawing.MOST_PARTS_LIGHT = 300, 40
-- The most walls that the climbing light shows on. Small ones are left out.
Drawing.MOST_WALLS = 24
-- How the numbers in those files are written. models/looks/edges.py has the same.
local STEP, LETTERS, FIRST = 0.05, 90, 35
-- A side has to be this many cubes wide to get its width, and this many high to get its height and the ring too, or they
-- would cover it.
local WIDE, HIGH = 3, 2
local CELL = MechLayout.CELL
-- How far the measurements are from the edges of their side, in studs, and the room each digit takes.
local INSET, MARGIN, DIGIT = 3, 1.2, 2.6
-- How far the ring is from the left and the top of its side, as a share of that side.
local RING_X, RING_Y = 0.3, 0.4

local function vec(x: number, y: number, z: number): Vec
	return { x = x, y = y, z = z }
end

local function add(a: Vec, b: Vec, scale: number): Vec
	return vec(a.x + b.x * scale, a.y + b.y * scale, a.z + b.z * scale)
end

local function dot(a: Vec, b: Vec): number
	return a.x * b.x + a.y * b.y + a.z * b.z
end

local function cross(a: Vec, b: Vec): Vec
	return vec(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x)
end

local function length(v: Vec): number
	return math.sqrt(dot(v, v))
end

-- An edge of one cube or slope. Corners are counted in cells. `side` is the way its surface looks, and `isFlat` stays true
-- while every surface at this edge looks the same way.
type Edge = { cell: Cell, from: Vec, way: Vec, side: string, isFlat: boolean, count: number }

-- Joins edges that go on in one line, so a long edge is one piece.
local function join(edges: { [string]: Edge }, piece: "Line" | "Thin", lines: { Line })
	local function keyOf(from: Vec, way: Vec): string
		return `{MechLayout.cellKey(from)} {MechLayout.cellKey(way)}`
	end
	local starts: { [string]: Edge } = {}
	for _, edge in edges do
		starts[keyOf(edge.from, edge.way)] = edge
	end
	for _, edge in edges do
		if starts[keyOf(add(edge.from, edge.way, -1), edge.way)] then
			continue
		end
		local count = 1
		while starts[keyOf(add(edge.from, edge.way, count), edge.way)] do
			count += 1
		end
		local origin = vec(0, 0, 0)
		table.insert(lines, {
			piece = piece,
			cell = edge.cell,
			from = add(origin, edge.from, CELL),
			to = add(origin, add(edge.from, edge.way, count), CELL),
		})
	end
end

-- The lines on a body: first the edges it is recognized by, the longest first, then the thin ones between its cubes.
function Drawing.lines(cubes: { Cell }, slopes: { Looks.Slope }, most: number): { Line }
	local isCube: { [string]: boolean } = {}
	for _, cell in cubes do
		isCube[MechLayout.cellKey(cell)] = true
	end
	local falls: { [string]: number } = {}
	for _, slope in slopes do
		falls[MechLayout.cellKey(slope.cell)] = slope.face
	end
	-- Whether the cell on this side of another one covers it. A slope covers with its foot and its back.
	local function covers(cell: Cell, out: Vec): boolean
		local key = MechLayout.cellKey(add(cell, out, 1))
		local way = falls[key]
		return isCube[key] or (way ~= nil and (out.y == 1 or dot(out, MechLayout.faceOut(way)) == 1))
	end
	local edges: { [string]: Edge } = {}
	local function surface(cell: Cell, side: Vec, corners: { Vec })
		for at, corner in corners do
			local from, to = add(cell, corner, 1), add(cell, corners[at % #corners + 1], 1)
			-- Always the same way around, so both surfaces at an edge find the same one.
			if from.y > to.y or (from.y == to.y and (from.x > to.x or (from.x == to.x and from.z > to.z))) then
				from, to = to, from
			end
			local key = `{MechLayout.cellKey(from)} {MechLayout.cellKey(to)}`
			local edge, looks = edges[key], MechLayout.cellKey(side)
			if edge then
				edge.isFlat = edge.isFlat and edge.side == looks
				edge.count += 1
			else
				edges[key] =
					{ cell = cell, from = from, way = add(to, from, -1), side = looks, isFlat = true, count = 1 }
			end
		end
	end
	local half = vec(0.5, 0.5, 0.5)
	for _, cell in cubes do
		for face = 1, 6 do
			local out = MechLayout.faceOut(face)
			if covers(cell, out) then
				continue
			end
			local a = if out.y == 0 then vec(0, 1, 0) else vec(1, 0, 0)
			local b = cross(out, a)
			local middle = add(half, out, 0.5)
			local corners: { Vec } = {}
			for at, turn in { { 1, 1 }, { 1, -1 }, { -1, -1 }, { -1, 1 } } do
				corners[at] = add(add(middle, a, turn[1] / 2), b, turn[2] / 2)
			end
			surface(cell, out, corners)
		end
	end
	for _, slope in slopes do
		local cell, out = slope.cell, MechLayout.faceOut(slope.face)
		local across = cross(out, vec(0, 1, 0))
		local function corner(forward: number, up: number, aside: number): Vec
			return add(add(add(half, out, forward / 2), vec(0, 1, 0), up / 2), across, aside / 2)
		end
		surface(cell, add(out, vec(0, 1, 0), 1), {
			corner(-1, 1, 1),
			corner(-1, 1, -1),
			corner(1, -1, -1),
			corner(1, -1, 1),
		})
		local back, down = add(vec(0, 0, 0), out, -1), vec(0, -1, 0)
		if not covers(cell, back) then
			surface(cell, back, { corner(-1, 1, 1), corner(-1, 1, -1), corner(-1, -1, -1), corner(-1, -1, 1) })
		end
		if not covers(cell, down) then
			surface(cell, down, { corner(-1, -1, 1), corner(-1, -1, -1), corner(1, -1, -1), corner(1, -1, 1) })
		end
		for _, aside in { 1, -1 } do
			local beside = add(cell, across, aside)
			if not isCube[MechLayout.cellKey(beside)] and falls[MechLayout.cellKey(beside)] ~= slope.face then
				local side = add(vec(0, 0, 0), across, aside)
				surface(cell, side, { corner(-1, 1, aside), corner(-1, -1, aside), corner(1, -1, aside) })
			end
		end
	end
	local bold: { [string]: Edge }, thin: { [string]: Edge } = {}, {}
	for key, edge in edges do
		if edge.isFlat and edge.count > 1 then
			thin[key] = edge
		else
			bold[key] = edge
		end
	end
	local lines: { Line } = {}
	join(bold, "Line", lines)
	join(thin, "Thin", lines)
	table.sort(lines, function(a: Line, b: Line): boolean
		if a.piece ~= b.piece then
			return a.piece == "Line"
		end
		local long, other = length(add(a.to, a.from, -1)), length(add(b.to, b.from, -1))
		if math.abs(long - other) > 0.01 then
			return long > other
		end
		return `{MechLayout.cellKey(a.from)} {MechLayout.cellKey(a.to)}`
			< `{MechLayout.cellKey(b.from)} {MechLayout.cellKey(b.to)}`
	end)
	return table.move(lines, 1, math.min(most, #lines), 1, {})
end

-- The biggest flat rectangle on one side of the body: its lower left cell seen from outside, and its size in cells.
local function biggest(cubes: { Cell }, taken: { [string]: boolean }, out: Vec, right: Vec): (Cell?, number, number)
	local up = vec(0, 1, 0)
	local isOpen: { [string]: boolean } = {}
	for _, cell in cubes do
		if not taken[MechLayout.cellKey(add(cell, out, 1))] then
			isOpen[MechLayout.cellKey(cell)] = true
		end
	end
	local best: Cell?, bestWide, bestHigh = nil, 0, 0
	for _, cell in cubes do
		local wide, high = math.huge, 0
		while isOpen[MechLayout.cellKey(add(cell, up, high))] do
			local reach = 0
			while reach < wide and isOpen[MechLayout.cellKey(add(add(cell, up, high), right, reach))] do
				reach += 1
			end
			wide = reach
			high += 1
			if wide >= WIDE and wide * high > bestWide * bestHigh then
				best, bestWide, bestHigh = cell, wide, high
			end
		end
	end
	return best, bestWide, bestHigh
end

-- The measurements on the four sides of a body, and the lines that go with them. `taken` has the key of every cell with
-- any part in it, so nothing is written behind a leg.
function Drawing.measures(cubes: { Cell }, taken: { [string]: boolean }): ({ Mark }, { Line })
	local marks: { Mark }, lines: { Line } = {}, {}
	local up = vec(0, 1, 0)
	for face = 3, 6 do
		local out = MechLayout.faceOut(face)
		local right = cross(up, out)
		local cell, wide, high = biggest(cubes, taken, out, right)
		if not cell then
			continue
		end
		-- The lower left corner of the rectangle.
		local corner = add(add(MechLayout.cellMiddle(cell), out, CELL / 2), add(right, up, 1), -CELL / 2)
		local function spot(x: number, y: number): Vec
			return add(add(corner, right, x), up, y)
		end
		local function mark(piece: string, at: Vec, along: Vec)
			-- `along` turned a quarter to the left, seen from outside.
			table.insert(marks, { piece = piece, cell = cell, at = at, right = along, up = cross(out, along) })
		end
		-- A line with an arrow at each end and its length in studs in it, from `a` to `b`.
		local function measure(a: Vec, b: Vec, along: Vec, studs: number, share: number)
			local long = length(add(b, a, -1))
			local text = tostring(studs)
			local room = #text * DIGIT / 2 + 0.6
			local middle = long * share
			local before: Line = { piece = "Rule", cell = cell, from = a, to = add(a, along, middle - room) }
			local after: Line = { piece = "Rule", cell = cell, from = add(a, along, middle + room), to = b }
			table.insert(lines, before)
			table.insert(lines, after)
			mark("Arrow", b, along)
			mark("Arrow", a, add(vec(0, 0, 0), along, -1))
			for at = 1, #text do
				local shift = (at - (#text + 1) / 2) * DIGIT
				mark(`Digit{string.sub(text, at, at)}`, add(a, along, middle + shift), along)
			end
		end
		local w, h = wide * CELL, high * CELL
		measure(spot(MARGIN, INSET), spot(w - MARGIN, INSET), right, w, 0.42)
		if high >= HIGH then
			measure(spot(w - INSET, INSET * 2), spot(w - INSET, h - MARGIN), up, h, 0.6)
			mark("Ring", spot(w * RING_X, h * (1 - RING_Y)), right)
		end
	end
	return marks, lines
end

-- The longest edges of a part, at most this many. `model` is the name of its model in PartModels.
function Drawing.partLines(model: string, most: number): { PartLine }
	local lines: { PartLine } = {}
	for mesh, text in PartEdgesLegs[model] or PartEdgesGuns[model] or PartEdgesOther[model] or {} do
		local function number(at: number): number
			local high, low = string.byte(text, at, at + 1)
			return ((high - FIRST) * LETTERS + low - FIRST - LETTERS * LETTERS / 2) * STEP
		end
		local function point(at: number): Vec
			return vec(number(at), number(at + 2), number(at + 4))
		end
		for at = 1, #text, 12 do
			table.insert(lines, { mesh = mesh, from = point(at), to = point(at + 6) })
		end
	end
	local function long(line: PartLine): number
		return length(add(line.to, line.from, -1))
	end
	table.sort(lines, function(a: PartLine, b: PartLine): boolean
		local one, other = long(a), long(b)
		if one ~= other then
			return one > other
		end
		return `{a.mesh} {MechLayout.cellKey(a.from)}` < `{b.mesh} {MechLayout.cellKey(b.from)}`
	end)
	return table.move(lines, 1, math.min(most, #lines), 1, {})
end

-- The upright and slanted sides of a body in as few pieces as possible, the biggest first. `taken` is as above.
function Drawing.walls(cubes: { Cell }, slopes: { Looks.Slope }, taken: { [string]: boolean }): { Wall }
	-- The sides by the way they look, with a slanted one apart from an upright one.
	local open: { [string]: { cell: Cell, face: number, isSlope: boolean } } = {}
	local function keyOf(cell: Cell, face: number, isSlope: boolean): string
		return `{face} {isSlope} {MechLayout.cellKey(cell)}`
	end
	for _, cell in cubes do
		for face = 3, 6 do
			if not taken[MechLayout.cellKey(add(cell, MechLayout.faceOut(face), 1))] then
				open[keyOf(cell, face, false)] = { cell = cell, face = face, isSlope = false }
			end
		end
	end
	for _, slope in slopes do
		open[keyOf(slope.cell, slope.face, true)] = { cell = slope.cell, face = slope.face, isSlope = true }
	end
	local up = vec(0, 1, 0)
	-- How many sides go on to the right of this one, if it is the first of its row.
	local function rowFrom(cell: Cell, face: number, isSlope: boolean, right: Vec): number
		if not open[keyOf(cell, face, isSlope)] or open[keyOf(add(cell, right, -1), face, isSlope)] then
			return 0
		end
		local wide = 1
		while open[keyOf(add(cell, right, wide), face, isSlope)] do
			wide += 1
		end
		return wide
	end
	local walls: { Wall } = {}
	for _, side in open do
		local cell, face, isSlope = side.cell, side.face, side.isSlope
		local out = MechLayout.faceOut(face)
		local right = cross(up, out)
		local wide = rowFrom(cell, face, isSlope, right)
		-- Rows of the same length on top of each other are one wall.
		if wide == 0 or (not isSlope and rowFrom(add(cell, up, -1), face, isSlope, right) == wide) then
			continue
		end
		local high = 1
		while not isSlope and rowFrom(add(cell, up, high), face, isSlope, right) == wide do
			high += 1
		end
		local middle = add(MechLayout.cellMiddle(cell), right, (wide - 1) * CELL / 2)
		local foot = add(add(middle, up, -CELL / 2), out, CELL / 2)
		table.insert(walls, {
			cell = cell,
			face = face,
			low = foot,
			high = add(add(foot, up, high * CELL), out, if isSlope then -CELL else 0),
			right = right,
			wide = wide * CELL,
		})
	end
	local function size(wall: Wall): number
		return wall.wide * length(add(wall.high, wall.low, -1))
	end
	table.sort(walls, function(a: Wall, b: Wall): boolean
		if math.abs(size(a) - size(b)) > 0.01 then
			return size(a) > size(b)
		end
		return `{a.face} {MechLayout.cellKey(a.cell)}` < `{b.face} {MechLayout.cellKey(b.cell)}`
	end)
	return table.move(walls, 1, math.min(Drawing.MOST_WALLS, #walls), 1, {})
end

-- How brightly a line is lit, from 0 to 1, while the light that climbs over the drawing is at this height. `low` and
-- `high` are the heights of the line's ends.
function Drawing.lit(low: number, high: number, light: number): number
	return math.exp(-0.22 * math.max(low - light, light - high, 0))
end

return Drawing
