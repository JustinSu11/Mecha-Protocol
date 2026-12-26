--!strict
-- What a mech is made of when Roblox doesn't draw it any more. At its lowest graphics levels it draws nothing whose box is more than
-- 500 to 1,600 studs from the camera (docs/DESIGN.md), so a weak phone showed no rival beyond that, and the pilot of a giant
-- looked at bare ground, because the camera hangs 760 studs behind it. Roblox measures to the box around a mesh. So a few boxes
-- with a mesh of their own stand inside of a mech: a cube with a speck in two far corners (models/fx/far_box.py). The camera is
-- always inside the box around that mesh, so it is always drawn.
local ChassisBoxes = require("./ChassisBoxes")
local MechLayout = require("./MechLayout")
local Parts = require("./Parts")

local FarShape = {}

-- The cube of the mesh is this wide, and its specks are this far from its middle along each side, in studs.
FarShape.CUBE, FarShape.SPECK = 1, 1020
-- The boxes are there once some of the mech is this far from the camera, in studs. That is before Roblox stops drawing it. They go
-- once all of it is this much closer.
local FROM, BACK = 450, 60
-- So many boxes at most for the body of a mech, and for its guns and legs. A usual mech needs about fifteen in all. With fewer, a
-- giant lost an arm and its legs, and a round one its top (Studio, 2026-12-26). Roblox draws them in one go, because they share a
-- mesh: 48 of them cost one draw call.
local MOST_BODY, MOST_GEAR = 64, 36
-- A box ends this far under the sides of the blocks around it, in studs, so nobody sees it where the blocks are drawn. The model of
-- a gun or a leg isn't a full box, so there it is this share of its size.
local UNDER, SHARE = 1, 0.4
-- The mesh stretches with its box, so in a thinner one the specks wouldn't be far enough away.
local THINNEST = 3.2
-- A block may be this far off its cells, in studs, and still counts as on the grid.
local OFF_GRID = 0.5
-- The body blocks that fill their cells from edge to edge.
local FULL = { JunkCube = true, JunkFrame = true }

-- `middle` and `size` are in studs, measured from the root of the mech, and `look` is the one that most of the box has.
export type Box = { middle: Vector3, size: Vector3, look: string }
type Cell = ChassisBoxes.Cell

-- Whether a mech needs its boxes. `size` is the mech's longest side, and `now` is whether it has them.
function FarShape.isFar(distance: number, size: number, now: boolean): boolean
	return distance + size / 2 > (if now then FROM - BACK else FROM)
end

-- Whether a part fills its cells, and whether it is a gun, a leg or anything else that isn't a body block.
function FarShape.isFull(id: string): boolean
	return FULL[Parts.shape[id]] == true
end
function FarShape.isGear(id: string): boolean
	local part = Parts.list[id]
	return part ~= nil and part.kind ~= "Structure"
end

-- The cells that a block fills, or nothing if it doesn't sit on the grid, as in a mech from before there was one. `middle` and
-- `size` are in studs, measured from the root of the mech along its sides.
function FarShape.cells(middle: Vector3, size: Vector3): { Cell }?
	local low, count = (middle - size / 2) / MechLayout.CELL, size / MechLayout.CELL
	local from = Vector3.new(math.round(low.X), math.round(low.Y), math.round(low.Z))
	if (low - from).Magnitude * MechLayout.CELL > OFF_GRID then
		return nil
	end
	local cells: { Cell } = {}
	for x = 0, math.round(count.X) - 1 do
		for y = 0, math.round(count.Y) - 1 do
			for z = 0, math.round(count.Z) - 1 do
				table.insert(cells, { x = from.X + x, y = from.Y + y, z = from.Z + z })
			end
		end
	end
	return cells
end

-- The boxes that stand in for the body, the biggest first. `cells` are all cells that full blocks fill, each with the look of its
-- block. Neighbors share a box even if they look different: from this far, the outline tells more than a stripe.
function FarShape.body(cells: { ChassisBoxes.Cube }): { Box }
	local plain: { ChassisBoxes.Cube } = {}
	for place, cube in cells do
		plain[place] = { cell = cube.cell, look = "" }
	end
	local joined = ChassisBoxes.of(plain)
	table.sort(joined, function(a: ChassisBoxes.Box, b: ChassisBoxes.Box): boolean
		return #a.members > #b.members
	end)
	local boxes: { Box } = {}
	for place = 1, math.min(MOST_BODY, #joined) do
		local box = joined[place]
		local counts: { [string]: number } = {}
		local look = cells[box.members[1]].look
		for _, member in box.members do
			local its = cells[member].look
			counts[its] = (counts[its] or 0) + 1
			if counts[its] > counts[look] then
				look = its
			end
		end
		local low, high = box.low, box.high
		local from = Vector3.new(low.x, low.y, low.z) * MechLayout.CELL
		local to = Vector3.new(high.x + 1, high.y + 1, high.z + 1) * MechLayout.CELL
		boxes[place] = { middle = (from + to) / 2, size = to - from - Vector3.one * 2 * UNDER, look = look }
	end
	return boxes
end

-- How big the box in a gun or in the thigh, shin or foot of a leg is. `size` is the biggest piece of its model there.
function FarShape.inside(size: Vector3): Vector3
	return size * SHARE
end

-- Which pieces of guns and legs get a box, as places in the list: the biggest ones.
function FarShape.gear(sizes: { Vector3 }): { number }
	local order: { number } = {}
	for index, size in sizes do
		local box = FarShape.inside(size)
		if math.min(box.X, box.Y, box.Z) >= THINNEST then
			table.insert(order, index)
		end
	end
	table.sort(order, function(a: number, b: number): boolean
		local first, second = sizes[a], sizes[b]
		return first.X * first.Y * first.Z > second.X * second.Y * second.Z
	end)
	return table.move(order, 1, math.min(MOST_GEAR, #order), 1, {})
end

return FarShape
