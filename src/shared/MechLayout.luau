--!strict
-- Works out where every part of a build sits, using only the part list. Models are just a skin on top,
-- so a wrong model can't change a mech's shape. The mech faces -Z and is built around 0, 0, 0.
local BuildRules = require("./BuildRules")
local OldParts = require("./OldParts")
local OldPlates = require("./OldPlates")
local Parts = require("./Parts")

local MechLayout = {}

-- A part by its ID, with those of older builds that left the game. `read` turns them into cubes once it knows where
-- they are.
local function partOf(id: string): Parts.Part
	return Parts.list[id] or OldParts.list[id]
end

export type Vec = { x: number, y: number, z: number }
-- Where the part's middle is and which way its own right, up and back point.
export type Spot = { position: Vec, right: Vec, up: Vec, back: Vec }

-- The widest a mech can be in any direction, in studs, so it fits through the airlocks.
MechLayout.MAX_SIZE = 330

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
	local part, spot = partOf(build[index].id), spots[index]
	local at = part.snaps[snap]
	return add(spot.position, outward(spot, pointOn(part, at.face, at.shift)), 1)
end

-- Which way one of a placed part's snaps points, in the mech's space.
function MechLayout.snapOut(build: BuildRules.Build, spots: { Spot }, index: number, snap: number): Vec
	return outward(spots[index], FACES[partOf(build[index].id).snaps[snap].face])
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
	local part = partOf(id)
	assert(part.mount, "Can't lay out a part without a mount")
	local parentSpot = spots[parent]
	local out = FACES[partOf(build[parent].id).snaps[snap].face]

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
-- Builds on the grid are made from cubes, like Robocraft's. Justin chose this on 2026-12-21, first with 20-stud cells,
-- then with 10-stud cells later that day, so bodies can be shaped more finely.

-- How wide a grid cell is, in studs. A frame is two cells each way, a cube one.
MechLayout.CELL = BuildRules.GRID
-- Cells from before, which builds that came before 10-stud cells still use.
local COARSE = 20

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

-- The cell a point is in. The middle of the mech is a corner where eight cells meet: -1 and 0 each way.
function MechLayout.cellAt(point: Vec): Cell
	local size = MechLayout.CELL
	return { x = math.floor(point.x / size), y = math.floor(point.y / size), z = math.floor(point.z / size) }
end

-- The middle of a cell.
function MechLayout.cellMiddle(c: Cell): Vec
	local size = MechLayout.CELL
	return vec((c.x + 0.5) * size, (c.y + 0.5) * size, (c.z + 0.5) * size)
end

local function component(v: Vec, axis: string): number
	return if axis == "x" then v.x elseif axis == "y" then v.y else v.z
end
MechLayout.component = component

-- `v` with another number along this axis.
function MechLayout.with(v: Vec, axis: string, value: number): Vec
	return vec(
		if axis == "x" then value else v.x,
		if axis == "y" then value else v.y,
		if axis == "z" then value else v.z
	)
end

-- Whether a part is an arm that punches. It always hangs down and faces forward, however it is turned.
local function isArm(part: Parts.Part): boolean
	return part.gun ~= nil and part.gun.punch == true
end

-- Whether `half` moves a part half a cell along this axis, see `Placed.half`.
local function isHalf(half: number?, axis: string): boolean
	return half ~= nil and bit32.btest(half, BuildRules.HALVES[axis])
end

-- The cells of the grid that a cell reaches into: only itself, or two or four of them for one that sits half a cell over.
local function reached(c: Cell): { Cell }
	if c.x % 1 == 0 and c.y % 1 == 0 and c.z % 1 == 0 then
		return { c }
	end
	local cells: { Cell } = {}
	for x = math.floor(c.x), math.ceil(c.x) do
		for y = math.floor(c.y), math.ceil(c.y) do
			for z = math.floor(c.z), math.ceil(c.z) do
				table.insert(cells, { x = x, y = y, z = z })
			end
		end
	end
	return cells
end
MechLayout.reached = reached

-- What already fills the cells of a mech. Two parts that sit half a cell over can share a cell, each with its own half.
export type Room = { [string]: { Cell } }

-- Whether nothing fills any part of these cells yet.
local function isFree(room: Room, cells: { Cell }): boolean
	for _, c in cells do
		for _, whole in reached(c) do
			for _, other in room[cellKey(whole)] or {} do
				if math.abs(c.x - other.x) < 1 and math.abs(c.y - other.y) < 1 and math.abs(c.z - other.z) < 1 then
					return false
				end
			end
		end
	end
	return true
end
MechLayout.isFree = isFree

local function fill(room: Room, cells: { Cell })
	for _, c in cells do
		for _, whole in reached(c) do
			local key = cellKey(whole)
			local there = room[key]
			if there then
				table.insert(there, c)
			else
				room[key] = { c }
			end
		end
	end
end

MechLayout.fill = fill

-- What these cells, one list for each part, fill.
function MechLayout.roomOf(each: { { Cell } }): Room
	local room: Room = {}
	for _, cells in each do
		fill(room, cells)
	end
	return room
end

-- Whether a part can sit on side number `face` of another. Arms only go on the left and the right, like shoulders.
-- Movement parts only go where they can stand on the ground, as in Robocraft (Justin, 2026-12-24): those that join with
-- their top go underneath, and those that join with their side go around the mech. Hover pads go anywhere. Rotors only
-- go on top, and wings only on the left and the right.
local function sits(part: Parts.Part, face: number): boolean
	local side = BuildRules.FACES[face]
	if isArm(part) then
		return side == "Left" or side == "Right"
	elseif part.lifts then
		return if part.mount == "Bottom" then side == "Top" else side == "Left" or side == "Right"
	elseif part.kind == "Movement" and not part.hover then
		return if part.mount == "Top" then side == "Bottom" else side ~= "Top" and side ~= "Bottom"
	end
	return true
end

function MechLayout.goesOn(id: string, face: number): boolean
	return sits(partOf(id), face)
end

-- The same with `old` for mechs from before 2026-12-24, when movement parts went on any side. There were no rotors or
-- wings then.
local function allows(part: Parts.Part, face: number, old: boolean?): boolean
	return sits(part, face) or (old == true and part.kind == "Movement" and not part.lifts)
end

-- How many quarter turns a part gets when the player turned it `turns` times. A leg on the side of a mech stands upright,
-- so it only goes up from its cell, or down from it after half a turn. The two turns between tilt it, and only mechs
-- saved before 2026-12-24 can have those, see `stand`.
function MechLayout.turned(id: string, face: number, turns: number): number
	local part = partOf(id)
	local isTilted = part.kind == "Movement" and part.mount == "Left" and not part.hover and turns % 2 == 1
	return if isTilted and sits(part, face) then 0 else turns
end

-- Where a part goes on the grid and which cells it takes. It sits on the side of the cell below `cell`, the way `face`
-- points, turned `turns` quarter turns. Every cell it reaches by more than half is its own, at least one each way.
-- Across that side, a part wider than one cell grows toward its own right, top or front, so turning it moves it.
-- A movement part stands upright, so a hover pad blows at the ground from every side of a mech. Turning one spins it about
-- its up line, except on a side that it joins with its own side, which has to stay against the mech. With `old`, it sits
-- the way it did before 2026-12-24, when it pointed away from the block like any other part. So does a leg that a mech
-- from then can't do without, see `stand`. `half` moves it and its cells by half a cell, as `Placed.half` says.
local function spotOn(
	part: Parts.Part,
	cell: Cell,
	face: number,
	turns: number?,
	size: number,
	offset: number,
	old: boolean?,
	half: number?
): (Spot, { Cell })
	assert(part.mount, "Can't lay out a part without a mount")
	local out = MechLayout.faceOut(face)
	local from = FACES[part.mount]
	local to = vec(-out.x, -out.y, -out.z)
	local around, spins = out, turns or 0
	local hangs = isArm(part) and out.y == 0 and out.z == 0
	local sinks = false
	if hangs then
		-- On the left, half a turn makes its front the front of the mech. Its model stands upright there, see
		-- `Barrel.roll`.
		spins = if out.x < 0 then 2 else 0
	elseif part.kind == "Movement" and (part.lifts or not old) and sits(part, face) then
		if from.y ~= 0 or out.y ~= 0 then
			to, around = from, FACES.Bottom
		elseif part.hover or part.lifts or spins % 2 == 0 then
			-- Half a turn used to hang it upside down from its cell. It stands up in those same cells instead, so a mech
			-- that stood on such legs still does.
			sinks = spins % 4 == 2
			-- A wing on the left gets the half turn that a gun does there: its front stays ahead, and `Barrel.roll` stands
			-- its mirror image upright.
			spins = if part.lifts and out.x < 0 then 2 else 0
		end
	end
	local right, up, back = turn(FACES.Right, from, to), turn(FACES.Top, from, to), turn(FACES.Back, from, to)
	for _ = 1, spins do
		right = add(cross(around, right), around, dot(around, right))
		up = add(cross(around, up), around, dot(around, up))
		back = add(cross(around, back), around, dot(around, back))
	end
	local center = vec((cell.x + offset) * size, (cell.y + offset) * size, (cell.z + offset) * size)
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
			step = if (grow < 0) ~= sinks then -1 else 1
			first = component(cell, axis)
			if hangs then
				-- Its shoulder is at the cell it was put on, one below its top and one in front of its back.
				step = -1
				first += 1
				middle += size
			end
			middle += step * (count - 1) * size / 2
			if isHalf(half, axis) then
				first += 0.5
				middle += size / 2
			end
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

function MechLayout.gridSpot(
	id: string,
	cell: Cell,
	face: number,
	turns: number?,
	old: boolean?,
	half: number?
): (Spot, { Cell })
	return spotOn(partOf(id), cell, face, turns, MechLayout.CELL, 0.5, old, half)
end

-- The same for a part of a build on the grid.
local function spotOfPlaced(placed: BuildRules.Placed, old: boolean?): (Spot, { Cell })
	return MechLayout.gridSpot(placed.id, placed.cell :: Cell, placed.face :: number, placed.turn, old, placed.half)
end

-- Whether a part holds whatever is put on it: blocks and anything else built to carry parts. Guns, legs and
-- ram plates don't, like Robocraft's weapons and wheels.
function MechLayout.holds(id: string): boolean
	local part = partOf(id)
	return #part.snaps > 0 or part.shape ~= nil
end

-- Where a part on this side of `cell` has to start, so that its middle comes as near to `goal` as half a cell allows. Only
-- across the side, because what it sits on says how far out it is. Body blocks stay on whole cells.
function MechLayout.startAt(id: string, cell: Cell, face: number, turns: number, goal: Vec): (Cell, number?)
	local spot = MechLayout.gridSpot(id, cell, face, turns)
	local out = MechLayout.faceOut(face)
	local start, half = cell, 0
	for axis, bit in BuildRules.HALVES do
		if component(out, axis) ~= 0 then
			continue
		end
		local cells = (component(goal, axis) - component(spot.position, axis)) / MechLayout.CELL
		local steps = if MechLayout.holds(id) then 2 * math.floor(cells + 0.5) else math.floor(2 * cells + 0.5)
		if steps % 2 == 1 then
			half += bit
		end
		start = MechLayout.with(start, axis, component(start, axis) + math.floor(steps / 2))
	end
	return start, if half ~= 0 then half else nil
end

-- Where the middle of a part's mount is while it starts in `cell`: the middle of the part, across the side it sits on. An arm
-- hangs from its shoulder instead, which is at `cell`.
function MechLayout.mountOf(id: string, cell: Cell, face: number, turns: number): Vec
	return if isArm(partOf(id))
		then MechLayout.cellMiddle(cell)
		else (MechLayout.gridSpot(id, cell, face, turns)).position
end

-- Whether part `index` holds what is on its side that points `toward`. A shaped cube holds on every side
-- but its slanted ones, as in Robocraft, and a rod at its ends: its mount and its snaps. Every other part that holds things holds on every side.
function MechLayout.holdsToward(build: BuildRules.Build, index: number, toward: Vec): boolean
	local placed = build[index]
	local part = partOf(placed.id)
	if not part.shape then
		return #part.snaps > 0
	end
	local cell, face = placed.cell, placed.face
	if not cell or not face or not part.mount then
		return false
	end
	local spot = MechLayout.gridSpot(placed.id, cell, face, placed.turn)
	local sides: { [Parts.Face]: Vec } = {
		Top = spot.up,
		Bottom = vec(-spot.up.x, -spot.up.y, -spot.up.z),
		Right = spot.right,
		Left = vec(-spot.right.x, -spot.right.y, -spot.right.z),
		Back = spot.back,
		Front = vec(-spot.back.x, -spot.back.y, -spot.back.z),
	}
	local function along(side: Parts.Face): boolean
		local v = sides[side]
		return math.abs(v.x - toward.x) + math.abs(v.y - toward.y) + math.abs(v.z - toward.z) < 1e-6
	end
	if along(part.mount) then
		return true
	end
	for _, snap in part.snaps do
		if along(snap.face) then
			return true
		end
	end
	return false
end

-- The cells of every part of a grid build, and which part is in each cell, the first one if two share it. The cells of a
-- part that sits half a cell over have halves in their numbers, too. Here and below, `old` is for a mech that is laid
-- out the way it was before 2026-12-24, see `spotOn`.
function MechLayout.cells(build: BuildRules.Build, old: boolean?): ({ { Cell } }, { [string]: number })
	local each: { { Cell } } = {}
	local taken: { [string]: number } = {}
	for index, placed in build do
		local _, cells = spotOfPlaced(placed, old)
		each[index] = cells
		for _, c in cells do
			for _, whole in reached(c) do
				local key = cellKey(whole)
				taken[key] = taken[key] or index
			end
		end
	end
	return each, taken
end

local NEIGHBORS = { vec(1, 0, 0), vec(-1, 0, 0), vec(0, 1, 0), vec(0, -1, 0), vec(0, 0, 1), vec(0, 0, -1) }

local function shifted(c: Cell, by: Vec): Cell
	return { x = c.x + by.x, y = c.y + by.y, z = c.z + by.z }
end

-- The six cells that share a side with this one.
function MechLayout.beside(c: Cell): { Cell }
	local cells: { Cell } = {}
	for place, by in NEIGHBORS do
		cells[place] = shifted(c, by)
	end
	return cells
end

-- The cells that can hold a part: those under the side it sits on. The foot of a rotor is small and in the middle of its
-- bottom, so only what is under that holds it. Its blades reach over the mech without sitting on it.
function MechLayout.under(id: string, spot: Spot, cells: { Cell }, face: number): { Cell }
	local part, inward = partOf(id), MechLayout.faceOut(face)
	local isRotor = part.lifts == true and part.mount == "Bottom"
	local middle = spot.position
	-- A cell counts if it touches the middle. That is four of them where the middle is on a corner.
	local reach = MechLayout.CELL / 2 + 1e-3
	local found: { Cell } = {}
	for _, c in cells do
		for _, whole in reached(c) do
			local at = MechLayout.cellMiddle(whole)
			if not isRotor or (math.abs(at.x - middle.x) < reach and math.abs(at.z - middle.z) < reach) then
				table.insert(found, shifted(whole, vec(-inward.x, -inward.y, -inward.z)))
			end
		end
	end
	return found
end

-- Which parts hold each other. A part is held by what is under the side it sits on, if that part holds things.
-- Two parts that both hold things are joined wherever they touch, like Robocraft's cubes. An older build is joined
-- the way it hangs from its snaps.
function MechLayout.links(build: BuildRules.Build, old: boolean?): { { number } }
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
	local each, taken = MechLayout.cells(build, old)
	for index, placed in build do
		local holds = MechLayout.holds(placed.id)
		local inward = MechLayout.faceOut(placed.face :: number)
		local spot = spotOfPlaced(placed, old)
		for _, c in MechLayout.under(placed.id, spot, each[index], placed.face :: number) do
			local below = taken[cellKey(c)]
			if below and below ~= index and MechLayout.holdsToward(build, below, inward) then
				join(index, below)
			end
		end
		if holds then
			for _, c in each[index] do
				for _, by in NEIGHBORS do
					local other = taken[cellKey(shifted(c, by))]
					if
						other
						and other ~= index
						and MechLayout.holdsToward(build, index, by)
						and MechLayout.holdsToward(build, other, vec(-by.x, -by.y, -by.z))
					then
						join(index, other)
					end
				end
			end
		end
	end
	return links
end

-- The part a grid build is put in order from. A build in several pieces is about the one with the most Power, as in a
-- fight, and a piece needs something that holds parts to count. In it, the earliest block or beam comes first.
local function rootOf(build: BuildRules.Build, links: { { number } }): number
	local seen: { [number]: boolean } = {}
	local best, bestPower = 1, -1
	for start in build do
		if seen[start] then
			continue
		end
		local piece, power = { start }, 0
		seen[start] = true
		local at = 1
		while piece[at] do
			power += partOf(build[piece[at]].id).power
			for _, other in links[piece[at]] do
				if not seen[other] then
					seen[other] = true
					table.insert(piece, other)
				end
			end
			at += 1
		end
		if power <= bestPower then
			continue
		end
		table.sort(piece)
		local first: number? = nil
		for _, index in piece do
			if MechLayout.holds(build[index].id) then
				if partOf(build[index].id).kind == "Structure" then
					first = index
					break
				end
				first = first or index
			end
		end
		if first then
			best, bestPower = first, power
		end
	end
	return best
end

-- Puts a grid build in order from its first block outward and sets each part's `parent` to a part it hangs from, closer
-- to that block. Parts that aren't joined to it are left out, and so is a part in a cell another part already takes.
-- Returns the tidy build and how many parts were left out.
function MechLayout.tidy(build: BuildRules.Build, old: boolean?): (BuildRules.Build, number)
	if not BuildRules.onGrid(build) then
		return build, 0
	end
	-- A part in a taken cell goes, earlier parts first, and so does an arm that isn't on a side. `stand` is what takes off
	-- legs that aren't where they can stand.
	local kept: BuildRules.Build = {}
	local room: Room = {}
	for _, placed in build do
		local part = partOf(placed.id)
		if placed.cell and placed.face and part and part.mount then
			local _, cells = spotOfPlaced(placed, old)
			if isFree(room, cells) and allows(part, placed.face, true) then
				fill(room, cells)
				table.insert(kept, placed)
			end
		end
	end
	if #kept == 0 then
		return kept, #build
	end
	local links = MechLayout.links(kept, old)
	local root = rootOf(kept, links)
	local order: { number }, parentOf: { [number]: number } = { root }, { [root] = 0 }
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
		placed.snap, placed.grid = nil, nil
		placed.parent = if position == 1 then nil else newIndex[parentOf[index]]
		tidy[position] = placed
	end
	tidy[1].grid = BuildRules.GRID
	return tidy, #build - #tidy
end

-- A build whose middle is empty, moved by whole cells until it sits around the middle again. A mech turns around the
-- middle, so one that grew away from its first blocks would otherwise swing around a point next to it.
function MechLayout.center(build: BuildRules.Build): BuildRules.Build
	local _, taken = MechLayout.cells(build)
	for x = -1, 0 do
		for y = -1, 0 do
			for z = -1, 0 do
				if taken[cellKey(vec(x, y, z))] then
					return build
				end
			end
		end
	end
	local low, high = MechLayout.bounds(build, MechLayout.place(build))
	local function cells(from: number, to: number): number
		local middle = (from + to) / 2 / MechLayout.CELL
		-- Half a cell off is as close as whole cells get. Moving it then would only move it back the next time.
		return if math.abs(middle) < 0.5 + 1e-6 then 0 else -math.round(middle)
	end
	local by = vec(cells(low.x, high.x), cells(low.y, high.y), cells(low.z, high.z))
	if by.x == 0 and by.y == 0 and by.z == 0 then
		return build
	end
	local moved: BuildRules.Build = {}
	for index, placed in build do
		local part = table.clone(placed)
		part.cell = shifted(placed.cell :: Cell, by)
		moved[index] = part
	end
	return moved
end

-- The starter mech from before the grid. A player who still has it gets today's starter mech, built from the same
-- parts with a frame on each side in place of the beam, so nothing is lost and its paint stays on. Its two armor plates
-- and its CPU are frames by the time it gets here.
local OLD_STARTER = {
	{ "JunkFrame" },
	{ "JunkBeam", 1, 6 },
	{ "JunkLeg", 2, 1 },
	{ "JunkLeg", 2, 2 },
	{ "JunkFrame", 1, 1 },
	{ "JunkFrame", 1, 4 },
	{ "JunkFrame", 1, 5 },
	{ "JunkCannon", 1, 3 },
}
-- For each part of today's starter mech, the old part whose paint and finish it takes.
local OLD_STARTER_PAINT = { 1, 2, 2, 5, 6, 7, 4, 3, 8 }

local function oldStarter(build: BuildRules.Build, old: boolean?): BuildRules.Build?
	if #build ~= #OLD_STARTER then
		return nil
	end
	for index, wanted in OLD_STARTER do
		local placed = build[index]
		if placed.id ~= wanted[1] or placed.parent ~= wanted[2] or placed.snap ~= wanted[3] then
			return nil
		end
		if (placed.turn or 0) ~= 0 then
			return nil
		end
	end
	-- Today's starter mech as it was laid out on 20-stud cells, which moves onto the finer grid below.
	local starter: BuildRules.Build = {
		{ id = "JunkFrame", cell = { x = 0, y = 0, z = 0 }, face = 1 },
		{ id = "JunkFrame", parent = 1, cell = { x = 1, y = 0, z = 0 }, face = 4 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 0, z = 0 }, face = 3 },
		{ id = "JunkFrame", parent = 1, cell = { x = 0, y = 1, z = 0 }, face = 1 },
		{ id = "JunkFrame", parent = 1, cell = { x = 0, y = 0, z = -1 }, face = 5 },
		{ id = "JunkFrame", parent = 1, cell = { x = 0, y = 0, z = 1 }, face = 6 },
		{ id = "JunkLeg", parent = 2, cell = { x = 1, y = -1, z = 0 }, face = 2 },
		{ id = "JunkLeg", parent = 3, cell = { x = -1, y = -1, z = 0 }, face = 2 },
		{ id = "JunkCannon", parent = 4, cell = { x = 1, y = 1, z = 0 }, face = 4 },
	}
	for index, from in OLD_STARTER_PAINT do
		local painted = build[from]
		starter[index].paint = if painted.paint then table.clone(painted.paint) else nil
		starter[index].finish = painted.finish
	end
	return (MechLayout.fromCoarse(starter, old))
end

-- Moves a build from 20-stud cells onto today's 10-stud cells. Each part keeps its side and turn, and goes in the
-- finer cell that puts it nearest to where it was, so cubes stay where they were and narrower parts move half a fine
-- cell at most, 5 studs.
-- Returns the build and how many parts were left out.
function MechLayout.fromCoarse(build: BuildRules.Build, old: boolean?): (BuildRules.Build, number)
	local moved: BuildRules.Build = {}
	local owner: { [string]: number } = {}
	for index, placed in build do
		local cell, face = placed.cell, placed.face
		if cell and face and partOf(placed.id) and partOf(placed.id).mount and allows(partOf(placed.id), face, old) then
			local before = spotOn(partOf(placed.id), cell, face, placed.turn, COARSE, 0, old)
			local out = MechLayout.faceOut(face)
			-- The finer cells near where it was, nearest first. A finer grid shows parts that only just fitted before,
			-- so the nearest free one that something holds wins.
			type Option = { cell: Cell, away: number, wide: number, cells: { Cell } }
			local options: { Option } = {}
			for dx = -2, 1 do
				for dy = -2, 1 do
					for dz = -2, 1 do
						local fine = vec(2 * cell.x + dx, 2 * cell.y + dy, 2 * cell.z + dz)
						local spot, cells = MechLayout.gridSpot(placed.id, fine, face, placed.turn, old)
						local away = (spot.position.x - before.position.x) ^ 2
							+ (spot.position.y - before.position.y) ^ 2
							+ (spot.position.z - before.position.z) ^ 2
						local wide = spot.position.x ^ 2 + spot.position.y ^ 2 + spot.position.z ^ 2
						table.insert(options, { cell = fine, away = away, wide = wide, cells = cells })
					end
				end
			end
			-- Between two cells as near, the one further from the middle wins, so the two parts of a mirrored pair
			-- move apart the same way, as legs that stood under the middle of a frame stand wider.
			table.sort(options, function(a: Option, b: Option): boolean
				if math.abs(a.away - b.away) > 1e-6 then
					return a.away < b.away
				end
				return a.wide > b.wide
			end)
			for _, option in options do
				local free = true
				for _, c in option.cells do
					free = free and owner[cellKey(c)] == nil
				end
				local holder = owner[cellKey(shifted(option.cell, vec(-out.x, -out.y, -out.z)))]
				-- The first block needs nothing to hold it.
				if free and (index == 1 or holder and MechLayout.holds(moved[holder].id)) then
					local copy = table.clone(placed)
					copy.cell = option.cell
					table.insert(moved, copy)
					for _, c in option.cells do
						owner[cellKey(c)] = #moved
					end
					break
				end
			end
		end
	end
	local tidy = MechLayout.tidy(moved, old)
	return tidy, #build - #tidy
end

-- How far a converted part may be from where it was, in cells. Farther ones are left out.
local SEARCH = 4

-- Moves an older build, which hangs from snaps, onto the grid. Each part, in order, goes on the free side of a part
-- already on the grid that puts it nearest to where it was, preferring the part it hung from and the way it faced.
-- Parts with no such side within reach are left out.
-- Returns the build on the grid and how many parts were left out.
function MechLayout.toGrid(build: BuildRules.Build, old: boolean?): (BuildRules.Build, number)
	if BuildRules.onGrid(build) then
		return build, 0
	end
	local starter = oldStarter(build, old)
	if starter then
		return starter, 0
	end
	local spots = MechLayout.place(build)
	local moved: BuildRules.Build = { table.clone(build[1]) }
	moved[1].parent, moved[1].snap = nil, nil
	moved[1].cell, moved[1].face = { x = -1, y = -1, z = 0 }, 1
	local movedFrom: { [number]: number } = { [1] = 1 }
	local cellsOf = MechLayout.cells(moved, old)
	local taken: { [string]: boolean } = {}
	for _, c in cellsOf[1] do
		taken[cellKey(c)] = true
	end
	local size = MechLayout.CELL
	for index = 2, #build do
		local placed, before = build[index], spots[index]
		local best: { cell: Cell, face: number, turn: number }? = nil
		local bestScore = -math.huge
		local bestCells: { Cell } = {}
		for holder, cells in cellsOf do
			if MechLayout.holds(moved[holder].id) then
				-- The part it hung from wins over a nearer one.
				local own = if movedFrom[holder] == placed.parent then COARSE else 0
				for _, under in cells do
					local middle = MechLayout.cellMiddle(under)
					local away = math.max(
						math.abs(middle.x - before.position.x),
						math.abs(middle.y - before.position.y),
						math.abs(middle.z - before.position.z)
					)
					if away <= (SEARCH + 1) * size then
						for face = 1, 6 do
							local out = MechLayout.faceOut(face)
							local cell = shifted(under, out)
							if not taken[cellKey(cell)] and allows(partOf(placed.id), face, old) then
								for turns = 0, 3 do
									local spot, need = MechLayout.gridSpot(placed.id, cell, face, turns, old)
									local free = true
									for _, c in need do
										free = free and not taken[cellKey(c)]
									end
									local moves = math.sqrt(
										(spot.position.x - before.position.x) ^ 2
											+ (spot.position.y - before.position.y) ^ 2
											+ (spot.position.z - before.position.z) ^ 2
									)
									local looks = dot(spot.right, before.right)
										+ dot(spot.up, before.up)
										+ dot(spot.back, before.back)
									local score = own - moves + looks * COARSE / 4
									if free and moves <= SEARCH * size and score > bestScore then
										best, bestScore, bestCells =
											{ cell = cell, face = face, turn = turns }, score, need
									end
								end
							end
						end
					end
				end
			end
		end
		if best then
			local copy = table.clone(placed)
			copy.parent, copy.snap = nil, nil
			copy.cell, copy.face, copy.turn = best.cell, best.face, if best.turn ~= 0 then best.turn else nil
			table.insert(moved, copy)
			movedFrom[#moved] = index
			cellsOf[#moved] = bestCells
			for _, c in bestCells do
				taken[cellKey(c)] = true
			end
		end
	end
	local tidy = MechLayout.tidy(moved, old)
	return tidy, #build - #tidy
end

-- Only call this with a build that BuildRules accepts.
function MechLayout.place(build: BuildRules.Build, old: boolean?): { Spot }
	local spots: { Spot } = { { position = vec(0, 0, 0), right = FACES.Right, up = FACES.Top, back = FACES.Back } }
	if BuildRules.onGrid(build) then
		for index, placed in build do
			spots[index] = (spotOfPlaced(placed, old))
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
		local from, to = reach(partOf(placed.id), spots[index])
		low = vec(math.min(low.x, from.x), math.min(low.y, from.y), math.min(low.z, from.z))
		high = vec(math.max(high.x, to.x), math.max(high.y, to.y), math.max(high.z, to.z))
	end
	return low, high
end

-- A frame that fills the cells of a plate at this place and stands out from the same side, or nothing.
local function frameOver(id: string, cells: { Cell }, face: number): (Cell?, number?)
	for _, cell in cells do
		for turns = 0, 3 do
			local filled: { [string]: boolean } = {}
			local _, need = MechLayout.gridSpot(id, cell, face, turns)
			for _, c in need do
				filled[cellKey(c)] = true
			end
			local covers = true
			for _, c in cells do
				covers = covers and filled[cellKey(c)]
			end
			if covers then
				return cell, turns
			end
		end
	end
	return nil, nil
end

-- Takes the plates out of a build on the 10-stud grid. A frame goes where each one was. Where it
-- doesn't fit, because another part is in the way or the mech would get too big or lose its footing, four cubes
-- fill the plate's own cells. If those don't fit either, the plate only goes. Nothing ever hung on one.
local function gridWithoutPlates(build: BuildRules.Build, old: boolean): BuildRules.Build
	local kept: BuildRules.Build, plates: BuildRules.Build = {}, {}
	for _, placed in build do
		-- A damaged part with no place on the grid can't go anywhere. `tidy` would drop it later anyway.
		if placed.cell and placed.face then
			table.insert(if OldPlates.frame(placed.id) then plates else kept, placed)
		end
	end
	for _, placed in kept do
		if not partOf(placed.id) then
			return kept
		end
	end
	local _, taken = MechLayout.cells(kept, old)
	local low, high = MechLayout.bounds(kept, MechLayout.place(kept, old))
	-- Adds the parts if there is room for all of them.
	local function put(parts: BuildRules.Build): boolean
		local from, to, need = low, high, {} :: { Cell }
		for _, placed in parts do
			local spot, cells = MechLayout.gridSpot(placed.id, placed.cell :: Cell, placed.face :: number, placed.turn)
			local partLow, partHigh = reach(partOf(placed.id), spot)
			from = vec(math.min(from.x, partLow.x), math.min(from.y, partLow.y), math.min(from.z, partLow.z))
			to = vec(math.max(to.x, partHigh.x), math.max(to.y, partHigh.y), math.max(to.z, partHigh.z))
			for _, c in cells do
				if taken[cellKey(c)] then
					return false
				end
				table.insert(need, c)
			end
		end
		local most = MechLayout.MAX_SIZE
		local fits = to.x - from.x <= most and to.y - from.y <= most and to.z - from.z <= most
		if not fits or from.y < low.y or #kept + #parts > BuildRules.MAX_PARTS then
			return false
		end
		for _, placed in parts do
			table.insert(kept, placed)
		end
		for _, c in need do
			taken[cellKey(c)] = #kept
		end
		low, high = from, to
		return true
	end
	for _, plate in plates do
		local cell, face = plate.cell, plate.face
		if not cell or not face then
			continue
		end
		local function like(id: string, at: Cell, turns: number?): BuildRules.Placed
			local part = table.clone(plate)
			part.id, part.cell, part.turn = id, at, if turns ~= 0 then turns else nil
			return part
		end
		local _, cells = spotOn(OldPlates.PART, cell, face, plate.turn, MechLayout.CELL, 0.5)
		local id = OldPlates.frame(plate.id) :: string
		local at, turns = frameOver(id, cells, face)
		if not (at and put({ like(id, at, turns) })) then
			local cubes: BuildRules.Build = {}
			for _, c in cells do
				table.insert(cubes, like("JunkCube", c, nil))
			end
			put(cubes)
		end
	end
	return kept
end

-- The build without the parts `isOut` picks. The parts after them move up. Only for parts that nothing ever hung on.
local function without(build: BuildRules.Build, isOut: (BuildRules.Placed) -> boolean): BuildRules.Build
	local kept: BuildRules.Build = {}
	local newIndex: { [number]: number } = {}
	for index, placed in build do
		if not isOut(placed) then
			local part = table.clone(placed)
			part.parent = if placed.parent then newIndex[placed.parent] else nil
			table.insert(kept, part)
			newIndex[index] = #kept
		end
	end
	return kept
end

-- An older build with its plates left out.
local function snapsWithoutPlates(build: BuildRules.Build): BuildRules.Build
	return without(build, function(placed)
		return OldPlates.frame(placed.id) ~= nil
	end)
end

-- The build with a frame in place of each plate, for builds where a plate had a frame's whole place to itself.
local function platesToFrames(build: BuildRules.Build): BuildRules.Build
	local changed: BuildRules.Build = {}
	for index, placed in build do
		local part = table.clone(placed)
		part.id = OldPlates.frame(placed.id) or placed.id
		changed[index] = part
	end
	return changed
end

-- The build with cubes in every cell of its beams, hinges, arms and tails, in the same paint. Cubes hold on every side, as those did,
-- so everything on them stays. Past the part limit there are no more cubes.
local function cubesForOld(build: BuildRules.Build): BuildRules.Build
	local changed: BuildRules.Build = {}
	local count = BuildRules.partCount(build)
	for _, placed in build do
		if not OldParts.list[placed.id] then
			table.insert(changed, placed)
			continue
		end
		local _, cells = MechLayout.gridSpot(placed.id, placed.cell :: Cell, placed.face :: number, placed.turn)
		count -= 1
		for _, c in cells do
			if count < BuildRules.MAX_PARTS then
				local cube = table.clone(placed)
				cube.id, cube.cell, cube.turn = "JunkCube", c, nil
				table.insert(changed, cube)
				count += 1
			end
		end
	end
	return changed
end

-- The build with the plain big cube in place of each of its old looks, see OldPlates.
local function withoutLooks(build: BuildRules.Build): BuildRules.Build
	local changed = table.clone(build)
	for index, placed in build do
		local id = OldPlates.bigBlock(placed.id)
		if id then
			local part = table.clone(placed)
			part.id = id
			changed[index] = part
		end
	end
	return changed
end

-- The build with blocks on whole cells, and parts that left the game too, because blocks go in their place.
local function onWholeCells(build: BuildRules.Build): BuildRules.Build
	local changed = table.clone(build)
	for index, placed in build do
		if placed.half and (not Parts.list[placed.id] or MechLayout.holds(placed.id)) then
			changed[index] = table.clone(placed)
			changed[index].half = nil
		end
	end
	return changed
end

-- Parts may touch, and sink into each other by less than this many studs.
local SLACK = 0.05

-- Whether a part at `spot` would sit inside a part of the build. Every part is a box turned by quarter turns,
-- so comparing corners is exact.
function MechLayout.overlaps(build: BuildRules.Build, spots: { Spot }, id: string, spot: Spot): boolean
	local low, high = reach(partOf(id), spot)
	for index, placed in build do
		local from, to = reach(partOf(placed.id), spots[index])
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

-- Whether a movement part holds the mech up without standing on the ground: a hover pad, a rotor or a wing.
local function floats(part: Parts.Part): boolean
	return part.hover == true or part.lifts == true
end

-- Whether a movement part stands on the ground, which is as low as the lowest part. A hover pad, a rotor or a wing
-- anywhere counts.
function MechLayout.grounded(build: BuildRules.Build, spots: { Spot }): boolean
	local low = MechLayout.bounds(build, spots)
	for index, placed in build do
		local part = partOf(placed.id)
		-- Like Robocraft's hovers and fliers, they count wherever they sit.
		if floats(part) then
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
-- legs of a mixed set hang in the air. Hover pads, rotors and wings never touch the ground, so they don't count.
function MechLayout.hanging(build: BuildRules.Build, spots: { Spot }): number?
	local low = MechLayout.bounds(build, spots)
	local most = 0
	for index, placed in build do
		local part = partOf(placed.id)
		if part.kind == "Movement" and not floats(part) then
			most = math.max(most, reach(part, spots[index]).y - low.y)
		end
	end
	return if most > HANGS then most else nil
end

-- What is wrong with the mech's shape. Like BuildRules.problems, an empty list means it is fine.
function MechLayout.problems(build: BuildRules.Build, old: boolean?): { string }
	local problems: { string } = {}
	if BuildRules.onGrid(build) then
		local _, dropped = MechLayout.tidy(build, old)
		if dropped > 0 then
			-- Every part has its own cells and is joined to the rest, as Robocraft's cubes were.
			return {
				if dropped == 1 then "A part isn't held by anything" else `{dropped} parts aren't held by anything`,
			}
		end
	end
	local spots = MechLayout.place(build, old)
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

-- Puts one movement part of a mech from before 2026-12-24 where it can stand. `options` has the ways it could go, best
-- first.
type Option = { cell: Cell, face: number, turn: number, half: number?, away: number }

local function byAway(a: Option, b: Option): boolean
	if a.away ~= b.away then
		return a.away < b.away
	end
	return a.turn < b.turn
end

-- Stands up the movement parts of a mech from before 2026-12-24, when they went on any side and could be tilted. With
-- `old`, its hover pads still have the cells they took on their edge. Justin wants a mech that could fight before the
-- update to be able to fight after it. How is Claude's choice:
-- - Nothing else moves or goes. A leg stands up from its cell or down from it, whichever keeps its foot nearer to where it
--   was. A pad lies flat on the block it was on. One without room, or on a side where it can't go, goes back to the player.
-- - If the mech can't fight like that, its pads go to the nearest side of the mech with room for them. If that isn't enough
--   either, its legs stay exactly as they were.
local function stand(build: BuildRules.Build, old: boolean): BuildRules.Build
	local was, wasEach = MechLayout.place(build, old), MechLayout.cells(build, old)
	local isPad: { [number]: boolean }, moves = {}, false
	for index, placed in build do
		local part, face, turns = partOf(placed.id), placed.face :: number, placed.turn or 0
		if part.kind == "Movement" then
			local settled = sits(part, face) and MechLayout.turned(placed.id, face, turns) == turns
			if part.hover and old then
				local _, cells = spotOfPlaced(placed)
				local before: { [string]: boolean } = {}
				for _, c in wasEach[index] do
					before[cellKey(c)] = true
				end
				for _, c in cells do
					settled = settled and before[cellKey(c)] == true
				end
			end
			if not settled then
				isPad[index], moves = part.hover == true, true
			end
		end
	end
	if not moves then
		return build
	end

	local function try(padsAnywhere: boolean, legsStay: boolean): BuildRules.Build
		local taken: { [string]: number } = {}
		local room: Room = {}
		local stays: BuildRules.Build, staySpots: { Spot } = {}, {}
		for index, placed in build do
			if isPad[index] == nil or (legsStay and not isPad[index]) then
				local spot, cells = spotOfPlaced(placed)
				table.insert(stays, placed)
				table.insert(staySpots, spot)
				fill(room, cells)
				for _, c in cells do
					for _, whole in reached(c) do
						taken[cellKey(whole)] = index
					end
				end
			end
		end
		local low, high = MechLayout.bounds(stays, staySpots)
		local function isHeld(cell: Cell, face: number): boolean
			local out = MechLayout.faceOut(face)
			local below = taken[cellKey(shifted(cell, vec(-out.x, -out.y, -out.z)))]
			return below ~= nil and MechLayout.holdsToward(build, below, out)
		end
		local kept: BuildRules.Build = {}
		for index, placed in build do
			if isPad[index] == nil or (legsStay and not isPad[index]) then
				table.insert(kept, placed)
				continue
			end
			local part, face = partOf(placed.id), placed.face :: number
			local options: { Option } = {}
			local function offer(cell: Cell, side: number, turns: number, away: number, half: number?)
				table.insert(options, { cell = cell, face = side, turn = turns, half = half, away = away })
			end
			if not isPad[index] then
				local foot = reach(part, was[index]).y
				for _, turns in if sits(part, face) then { 0, 2 } else {} do
					local spot = MechLayout.gridSpot(placed.id, placed.cell :: Cell, face, turns, false, placed.half)
					offer(placed.cell :: Cell, face, turns, math.abs(reach(part, spot).y - foot), placed.half)
				end
			else
				local function offerPad(cell: Cell, side: number)
					if taken[cellKey(cell)] or not isHeld(cell, side) then
						return
					end
					for turns = 0, 3 do
						local at = MechLayout.gridSpot(placed.id, cell, side, turns).position
						local from = was[index].position
						offer(cell, side, turns, (at.x - from.x) ^ 2 + (at.y - from.y) ^ 2 + (at.z - from.z) ^ 2)
					end
				end
				for _, c in wasEach[index] do
					for _, whole in reached(c) do
						offerPad(whole, face)
					end
				end
				if padsAnywhere then
					for other, cells in wasEach do
						for _, c in if MechLayout.holds(build[other].id) then cells else {} do
							for side = 1, 6 do
								offerPad(shifted(c, MechLayout.faceOut(side)), side)
							end
						end
					end
				end
			end
			table.sort(options, byAway)
			for _, option in options do
				local spot, cells =
					MechLayout.gridSpot(placed.id, option.cell, option.face, option.turn, false, option.half)
				local partLow, partHigh = reach(part, spot)
				local from = vec(math.min(low.x, partLow.x), math.min(low.y, partLow.y), math.min(low.z, partLow.z))
				local to = vec(math.max(high.x, partHigh.x), math.max(high.y, partHigh.y), math.max(high.z, partHigh.z))
				local inSize = math.max(to.x - from.x, to.y - from.y, to.z - from.z) <= MechLayout.MAX_SIZE
				local cell = option.cell
				inSize = inSize
					and math.max(math.abs(cell.x), math.abs(cell.y), math.abs(cell.z)) <= BuildRules.MAX_CELL
				if inSize and isFree(room, cells) then
					local moved = table.clone(placed)
					moved.cell, moved.face = cell, option.face
					moved.turn = if option.turn ~= 0 then option.turn else nil
					moved.half = option.half
					table.insert(kept, moved)
					fill(room, cells)
					for _, c in cells do
						for _, whole in reached(c) do
							taken[cellKey(whole)] = index
						end
					end
					low, high = from, to
					break
				end
			end
		end
		return (MechLayout.tidy(kept))
	end

	local stood = try(false, false)
	if #MechLayout.problems(build, old) == 0 then
		for _, way in { { true, false }, { false, true }, { true, true } } do
			if #MechLayout.problems(stood) == 0 then
				break
			end
			stood = try(way[1], way[2])
		end
	end
	return stood
end

-- An older build without the parts that don't hang properly from its first one, because a damaged save or a cheater
-- can hold any parent and snap. Only what is left can be laid out.
local function hung(build: BuildRules.Build): BuildRules.Build
	local ok: { [BuildRules.Placed]: boolean } = {}
	for index, placed in build do
		local parent = placed.parent and placed.parent < index and build[placed.parent]
		-- A plate holds nothing.
		ok[placed] = index == 1
			or (parent and ok[parent] and placed.snap and not OldPlates.frame(parent.id)) and partOf(parent.id).snaps[placed.snap] ~= nil
			or false
	end
	return without(build, function(placed)
		return not ok[placed]
	end)
end

-- Moves an older build onto today's grid, with its movement parts where they can stand. With `old`, its parts first go
-- where they were before 2026-12-24.
local function moved(stored: BuildRules.Build, old: boolean): BuildRules.Build
	local build = if BuildRules.onGrid(stored) then stored else hung(stored)
	local hasPlates = false
	for _, placed in build do
		hasPlates = hasPlates or OldPlates.frame(placed.id) ~= nil
	end
	local onGrid: BuildRules.Build, dropped: number
	if not BuildRules.onGrid(build) then
		local bare = if hasPlates then snapsWithoutPlates(build) else build
		onGrid, dropped = MechLayout.toGrid(platesToFrames(build), old)
		if hasPlates and (dropped > 0 or #MechLayout.problems(onGrid, old) > #MechLayout.problems(bare)) then
			onGrid = MechLayout.toGrid(bare, old)
		end
	elseif build[1].grid ~= BuildRules.GRID then
		-- A plate had a whole 20-stud cell to itself, exactly as big as a frame.
		onGrid = MechLayout.fromCoarse(platesToFrames(build), old)
		if hasPlates and #MechLayout.problems(onGrid, old) > 0 then
			onGrid = MechLayout.fromCoarse(snapsWithoutPlates(build), old)
		end
	else
		onGrid = MechLayout.tidy(if hasPlates then gridWithoutPlates(build, old) else build, old)
	end
	onGrid = MechLayout.tidy(cubesForOld(onGrid), old)
	return if #onGrid > 0 then stand(onGrid, old) else onGrid
end

-- Whether `build` misses a block, a gun or anything else that doesn't move a mech, and that `other` has.
local function misses(build: BuildRules.Build, other: BuildRules.Build): boolean
	local counts: { [string]: number } = {}
	for _, placed in build do
		counts[placed.id] = (counts[placed.id] or 0) + 1
	end
	for _, placed in other do
		counts[placed.id] = (counts[placed.id] or 0) - 1
		if counts[placed.id] < 0 and partOf(placed.id).kind ~= "Movement" then
			return true
		end
	end
	return false
end

-- Puts the punching arms of a mech on it, after all its other parts. `arms` are as they were stored. Arms were small fists
-- until 2026-12-22, so one of those may have no room where it is. Those with room stay. Each other one goes to the side of
-- the mech nearest to where it was, without lifting the legs off the ground, and back to its owner only if there is no
-- such side. How is Claude's choice.
local function rearm(bare: BuildRules.Build, arms: BuildRules.Build): BuildRules.Build
	local build = table.clone(bare)
	local spots = MechLayout.place(build)
	local each, taken = MechLayout.cells(build)
	local room = MechLayout.roomOf(each)
	local low, high = MechLayout.bounds(build, spots)
	-- The bottom of the mech's lowest leg, wheel or track, and whether an arm below it would leave the mech in the air.
	local feet, canFloat = math.huge, false
	for index, placed in build do
		local part = partOf(placed.id)
		if part.kind == "Movement" and not part.hover then
			feet = math.min(feet, reach(part, spots[index]).y)
		end
		canFloat = canFloat or Parts.jobs[placed.id] == "HoverPad"
	end
	local ground = if MechLayout.grounded(build, spots) and not canFloat then low.y else -math.huge

	local count = BuildRules.partCount(build)

	-- Puts the arm at this cell if it can go there and reaches no lower than `floor`.
	local function put(arm: BuildRules.Placed, cell: Cell, face: number, floor: number, half: number?): boolean
		local part, out = partOf(arm.id), MechLayout.faceOut(face)
		if not sits(part, face) or count >= BuildRules.MAX_PARTS then
			return false
		end
		local spot, cells = MechLayout.gridSpot(arm.id, cell, face, arm.turn, false, half)
		local partLow, partHigh = reach(part, spot)
		local from = vec(math.min(low.x, partLow.x), math.min(low.y, partLow.y), math.min(low.z, partLow.z))
		local to = vec(math.max(high.x, partHigh.x), math.max(high.y, partHigh.y), math.max(high.z, partHigh.z))
		if math.max(to.x - from.x, to.y - from.y, to.z - from.z) > MechLayout.MAX_SIZE or partLow.y < floor - 0.01 then
			return false
		end
		if not isFree(room, cells) then
			return false
		end
		local held = false
		for _, c in cells do
			if math.max(math.abs(c.x), math.abs(c.y), math.abs(c.z)) > BuildRules.MAX_CELL then
				return false
			end
			for _, whole in reached(c) do
				local below = taken[cellKey(shifted(whole, vec(-out.x, -out.y, -out.z)))]
				held = held or (below ~= nil and MechLayout.holdsToward(build, below, out))
			end
		end
		if not held then
			return false
		end
		local there = table.clone(arm)
		there.cell, there.face, there.parent, there.snap, there.grid = cell, face, nil, nil, nil
		there.half = half
		table.insert(build, there)
		fill(room, cells)
		low, high = from, to
		count += part.counts or 1
		return true
	end

	local homeless: BuildRules.Build = {}
	for _, arm in arms do
		if not (arm.cell and arm.face and put(arm, arm.cell, arm.face, ground, arm.half)) then
			table.insert(homeless, arm)
		end
	end
	local floor = if feet < math.huge then feet else ground
	-- Sizes of arm that no side had room for. Another of that size has none either, and a build can't make the server
	-- search for hundreds.
	local full: { [string]: boolean } = {}
	for _, arm in homeless do
		local size = table.concat(partOf(arm.id).size, " ")
		if full[size] then
			continue
		end
		full[size] = true
		local was = arm.cell or { x = 0, y = 0, z = 0 }
		type Side = { cell: Cell, face: number, away: number }
		local sides: { Side } = {}
		for index, cells in each do
			for _, c in if MechLayout.holds(bare[index].id) then cells else {} do
				for face = 1, 6 do
					local cell = shifted(c, MechLayout.faceOut(face))
					if sits(partOf(arm.id), face) then
						local away = (cell.x - was.x) ^ 2 + (cell.y - was.y) ^ 2 + (cell.z - was.z) ^ 2
						table.insert(sides, { cell = cell, face = face, away = away })
					end
				end
			end
		end
		-- Of two as near, the side it was on, then the higher one.
		table.sort(sides, function(a: Side, b: Side): boolean
			if a.away ~= b.away then
				return a.away < b.away
			elseif (a.face == arm.face) ~= (b.face == arm.face) then
				return a.face == arm.face
			elseif a.cell.y ~= b.cell.y then
				return a.cell.y > b.cell.y
			elseif a.cell.x ~= b.cell.x then
				return a.cell.x < b.cell.x
			end
			return a.cell.z < b.cell.z
		end)
		for _, side in sides do
			if put(arm, side.cell, side.face, floor) then
				full[size] = false
				break
			end
		end
	end
	return (MechLayout.tidy(build))
end

-- Moves an older build onto the grid, as `moved` does, and picks the way that keeps the most of it.
local function onToday(build: BuildRules.Build): BuildRules.Build
	-- A save doesn't say if it is from before 2026-12-24. Read as a new one, an old one can lose parts or the ground under
	-- its feet. So then it is also read the old way. That one counts if it has a block or gun that the first one misses, if
	-- the mech can only fight that way, or if it keeps more legs, in this order.
	local best = moved(build, false)
	local isFine = #best > 0 and #MechLayout.problems(best) == 0
	if #best < #build or not isFine then
		local other = moved(build, true)
		local fights = #other > 0 and #MechLayout.problems(other) == 0
		if misses(best, other) or (fights and not isFine) or (fights == isFine and #other > #best) then
			best = other
		end
	end
	-- A result that still can't fight, with parts left out, can read differently again. It is read until it stays, so a
	-- damaged mech doesn't change from one load to the next.
	if #best > 0 and #best < #build and #MechLayout.problems(best) > 0 then
		return onToday(best)
	end
	return best
end

-- The build without parts that this version doesn't have. A save can hold one from a newer version that was taken back,
-- and its player must still get in with the rest.
local function known(build: BuildRules.Build): BuildRules.Build
	local kept: BuildRules.Build = {}
	local newIndex: { [number]: number } = {}
	for index, placed in build do
		if partOf(placed.id) or OldPlates.frame(placed.id) then
			local part = table.clone(placed)
			part.parent = if placed.parent then newIndex[placed.parent] else nil
			table.insert(kept, part)
			newIndex[index] = #kept
		end
	end
	-- Only the first part says which grid the build is on.
	if #kept > 0 then
		kept[1].grid = build[1].grid
	end
	return kept
end

-- Reads a build like BuildRules.read, and moves an older one onto the grid. If not all of its parts fit there, the ones
-- that don't are left out, but an arm moves first, see `rearm`. CPUs, beams, hinges, arms, tails and plates turn into
-- blocks on the way, see OldParts and OldPlates.
function MechLayout.read(raw: unknown): BuildRules.Build?
	local stored = BuildRules.read(raw)
	if not stored then
		return nil
	end
	local build = onWholeCells(known(withoutLooks(OldParts.swapCpu(stored))))
	if #build == 0 then
		return nil
	end
	local best = onToday(build)

	local arms: BuildRules.Build = {}
	for _, placed in build do
		local part = partOf(placed.id)
		if part and isArm(part) then
			local arm = table.clone(placed)
			-- A cell of the 20-stud grid is two of today's.
			local cell = arm.cell
			if cell and build[1].grid ~= BuildRules.GRID then
				arm.cell = { x = 2 * cell.x, y = 2 * cell.y, z = 2 * cell.z }
			end
			table.insert(arms, arm)
		end
	end
	if #arms > 0 then
		local rest = without(build, function(placed)
			local part = partOf(placed.id)
			return part ~= nil and isArm(part)
		end)
		local bare = if #rest > 0 then onToday(rest) else rest
		if #bare > 0 then
			local armed = rearm(bare, arms)
			-- Only where that keeps more, or leaves less wrong: a mech whose arms fit stays exactly as it is.
			local helps = #armed > #best or misses(best, armed)
			if helps or #MechLayout.problems(armed) < #MechLayout.problems(best) then
				best = armed
			end
		end
	end
	return if #best > 0 then MechLayout.center(best) else nil
end

return MechLayout
