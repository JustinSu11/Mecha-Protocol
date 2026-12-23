--!strict
-- Mech looks: colors and effects for a whole mech, worn over any build. A look never changes the shape or the numbers of
-- a part. Justin chose that on 2026-12-22, and liked both Blueprint and Overgrown. See "Mech looks" in docs/DESIGN.md.
-- This file has the looks and their colors, and says where the plants of Overgrown go. `models/looks/Overgrown.py` makes
-- them, and src/client/MechLooks.luau shows them. The lines of Blueprint are in Drawing.luau.
local BuildRules = require("./BuildRules")
local MechLayout = require("./MechLayout")
local Paint = require("./Paint")
local Parts = require("./Parts")

local Looks = {}

-- `number` is stored in the save to say which look is worn, so it never changes. `coat` has the names of the palette's
-- colors for the areas of a part, in the order of Paint.CHANNELS. `body` is the main color of the body blocks.
export type Look = { id: string, name: string, number: number, coat: { string }, body: string }

local list: { Look } = {
	{
		id = "Overgrown",
		name = "Overgrown",
		number = 1,
		coat = { "Bone", "Swamp Gas", "Dry Clay", "Forge" },
		body = "Ration Tin",
	},
	{
		id = "Blueprint",
		name = "Blueprint",
		number = 2,
		coat = { "Tide", "Tarp", "Arc White", "Weld Glow" },
		body = "Tarp",
	},
}
Looks.list = list
-- The extras entry that holds the number of the worn look. 0 or missing wears none.
Looks.WORN = "LookWorn"
-- The attribute of a mech with the ID of its look.
Looks.ATTRIBUTE = "Look"

local byId: { [string]: Look } = {}
for _, look in list do
	byId[look.id] = look
end
Looks.byId = byId

-- What a save calls a look the player has, as Products.key does.
function Looks.key(id: string): string
	return `Look{id}`
end

-- The look a player wears, if they still have it.
function Looks.worn(extras: { [string]: number }): Look?
	for _, look in list do
		if look.number == extras[Looks.WORN] and extras[Looks.key(look.id)] then
			return look
		end
	end
	return nil
end

-- Picks a look to wear, or none with `id` "". Returns false if the player doesn't have it.
function Looks.wear(extras: { [string]: number }, id: string): boolean
	local look = byId[id]
	if id ~= "" and not (look and extras[Looks.key(id)]) then
		return false
	end
	extras[Looks.WORN] = if look then look.number else 0
	return true
end

local function colorNumber(name: string): number
	for number, color in Paint.palette do
		if color.name == name then
			return number
		end
	end
	error(`The palette has no {name}`)
end

-- A copy of a build in the colors of a look. The player's own colors stay in their save, for when they take it off.
function Looks.painted(build: BuildRules.Build, look: Look): BuildRules.Build
	local coat: Paint.Coat = {}
	for channel, name in look.coat do
		coat[channel] = colorNumber(name)
	end
	local body = table.clone(coat)
	body[1] = colorNumber(look.body)
	local copy: BuildRules.Build = {}
	for index, placed in build do
		local part = table.clone(placed)
		part.paint = if Parts.block[placed.id] then body else coat
		-- A finish such as foil would hide the look.
		part.finish = nil
		copy[index] = part
	end
	return copy
end

type Cell = MechLayout.Cell
type Piece = "Top1" | "Top2" | "Edge" | "Spray" | "Vine"
-- One piece on a cube: the cell of the cube, the number of the side it sits on, and how many quarter turns it has. One on a
-- slope lies on the slanted side, and `face` is the side the slope falls to.
export type Plant = { piece: Piece, cell: Cell, face: number, turns: number, onSlope: boolean }
type Found = { plant: Plant, order: number }
export type Slope = { cell: Cell, face: number }

-- The most pieces on one mech: close by, and on phones or further away.
Looks.MOST, Looks.MOST_LIGHT = 48, 16
-- Plants grow in one drift, not evenly: Danny's agent asked for a heavy corner, a loose diagonal up to the guns, and open
-- steel beside it. The drift runs along a line through the mech's middle, this many cells sideways for each one forward.
-- It never depends on what is left of a mech, so plants stay where they are when a block breaks off.
local LEAN = -0.6
-- How many cells from that line the drift is thick, and where it has thinned out.
local THICK, THIN = 0.7, 2.2
-- The share of the free tops, of the edges around them, and of the sides below those edges that get a plant: in the
-- drift, and away from it.
local TOPS, EDGES, VINES = { 1, 0.3 }, { 1, 0.3 }, { 0.85, 0 }
-- Side numbers, as in BuildRules.FACES.
local TOP, FRONT = 1, 5

-- A number from 0 to 1 that is always the same for the same cell, so a mech looks the same to everyone.
local function chance(cell: Cell, salt: number): number
	local mixed = math.sin(cell.x * 127.1 + cell.y * 311.7 + cell.z * 74.7 + salt * 53.3) * 43758.5453
	return mixed - math.floor(mixed)
end

-- How many cells a cube is from the line of the drift.
local function fromDrift(cell: Cell): number
	return math.abs((cell.x + 0.5) + (cell.z + 0.5) * LEAN) / math.sqrt(1 + LEAN * LEAN)
end

-- Whether something grows at a cube, from its shares in the drift and away from it.
local function grows(cell: Cell, salt: number, shares: { number }): boolean
	local out = math.clamp((fromDrift(cell) - THICK) / (THIN - THICK), 0, 1)
	return chance(cell, salt) < shares[1] + (shares[2] - shares[1]) * out
end

local function beside(cell: Cell, way: MechLayout.Vec): Cell
	return { x = cell.x + way.x, y = cell.y + way.y, z = cell.z + way.z }
end

-- Where plants grow. `cubes` are the cells of the body cubes, `slopes` the upright slopes, and `taken` has the key of
-- every cell with any part in it, so nothing grows into a gun or a leg. The flowers over the edge farthest forward come
-- first, so a mech's nose is never bare from far away. Then those in the drift, so a shorter list is still the same drift.
function Looks.plants(cubes: { Cell }, slopes: { Slope }, taken: { [string]: boolean }, most: number): { Plant }
	local isCube: { [string]: boolean } = {}
	for _, cell in cubes do
		isCube[MechLayout.cellKey(cell)] = true
	end
	-- Which way the slope in a cell falls.
	local falls: { [string]: number } = {}
	for _, slope in slopes do
		falls[MechLayout.cellKey(slope.cell)] = slope.face
	end
	local function isFree(cell: Cell): boolean
		return not taken[MechLayout.cellKey(cell)]
	end
	local found: { Found } = {}
	local function add(piece: Piece, cell: Cell, face: number, turns: number, order: number, onSlope: boolean?)
		local plant = { piece = piece, cell = cell, face = face, turns = turns, onSlope = onSlope == true }
		table.insert(found, { plant = plant, order = order })
	end
	local function orderOf(cell: Cell, salt: number): number
		return fromDrift(cell) + chance(cell, salt)
	end
	local function moss(cell: Cell): Piece
		return if chance(cell, 2) < 0.5 then "Top1" else "Top2"
	end
	local up, down = MechLayout.faceOut(TOP), { x = 0, y = -1, z = 0 }
	for _, slope in slopes do
		if grows(slope.cell, 1, TOPS) and isFree(beside(slope.cell, up)) then
			add(moss(slope.cell), slope.cell, slope.face, 0, orderOf(slope.cell, 4), true)
		end
	end
	for _, cell in cubes do
		local above = beside(cell, up)
		local isOpen = isFree(above)
		if isOpen and grows(cell, 1, TOPS) then
			add(moss(cell), cell, TOP, math.floor(chance(cell, 3) * 4), orderOf(cell, 4))
		end
		for face = 3, 6 do
			-- Plants hang over the edge of a free top, and from the foot of a slope.
			local out = MechLayout.faceOut(face)
			local hasEdge = isOpen or falls[MechLayout.cellKey(above)] == face
			if not hasEdge or not isFree(beside(cell, out)) or not grows(cell, 10 + face, EDGES) then
				continue
			end
			local order = orderOf(cell, 20 + face)
			-- Away from the drift only a few leaves reach over the edge, and nothing hangs below them.
			if fromDrift(cell) > (THICK + THIN) / 2 then
				add("Spray", cell, face, 0, order)
				continue
			end
			add("Edge", cell, face, 0, order)
			local below = beside(cell, down)
			while isCube[MechLayout.cellKey(below)] and isFree(beside(below, out)) and grows(below, 30 + face, VINES) do
				-- Right after what it hangs from.
				order += 0.0001
				add("Vine", below, face, 0, order)
				below = beside(below, down)
			end
		end
	end
	table.sort(found, function(a: Found, b: Found)
		return a.order < b.order
	end)
	local foremost: number? = nil
	for at, one in found do
		local plant = one.plant
		if plant.piece == "Edge" and plant.face == FRONT then
			if not foremost or plant.cell.z < found[foremost].plant.cell.z then
				foremost = at
			end
		end
	end
	if foremost then
		table.insert(found, 1, table.remove(found, foremost) :: Found)
	end
	local plants: { Plant } = {}
	for at = 1, math.min(most, #found) do
		plants[at] = found[at].plant
	end
	return plants
end

-- Every cell that a box reaches into, from its middle and half its size along each axis, in studs from the mech's middle.
function Looks.cellsIn(middle: MechLayout.Vec, half: MechLayout.Vec): { Cell }
	-- Boxes that only touch a cell aren't in it.
	local low = MechLayout.cellAt({
		x = middle.x - half.x + 1,
		y = middle.y - half.y + 1,
		z = middle.z - half.z + 1,
	})
	local high = MechLayout.cellAt({
		x = middle.x + half.x - 1,
		y = middle.y + half.y - 1,
		z = middle.z + half.z - 1,
	})
	local cells: { Cell } = {}
	for x = low.x, high.x do
		for y = low.y, high.y do
			for z = low.z, high.z do
				table.insert(cells, { x = x, y = y, z = z })
			end
		end
	end
	return cells
end

return Looks
