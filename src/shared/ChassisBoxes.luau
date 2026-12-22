--!strict
-- Joins plain cubes that look the same into as few big boxes as it easily can. Moving blocks are what slows a big fight
-- down, so a body of hundreds of cubes moves as a few dozen blocks. Every cube still gets hit and breaks off on its own.
local ChassisBoxes = {}

export type Cell = { x: number, y: number, z: number }
-- Only cubes with the same `look` are joined.
export type Cube = { cell: Cell, look: string }
-- From the `low` cell to the `high` one, both included. `members` are the places of its cubes in the list.
export type Box = { low: Cell, high: Cell, members: { number } }

local X, Y, Z = { x = 1, y = 0, z = 0 }, { x = 0, y = 1, z = 0 }, { x = 0, y = 0, z = 1 }

local function key(x: number, y: number, z: number): string
	return `{x},{y},{z}`
end

function ChassisBoxes.of(cubes: { Cube }): { Box }
	local at: { [string]: number } = {}
	local order: { number } = {}
	for index, cube in cubes do
		at[key(cube.cell.x, cube.cell.y, cube.cell.z)] = index
		order[index] = index
	end
	table.sort(order, function(a: number, b: number): boolean
		local first, second = cubes[a].cell, cubes[b].cell
		if first.y ~= second.y then
			return first.y < second.y
		elseif first.z ~= second.z then
			return first.z < second.z
		end
		return first.x < second.x
	end)
	local used: { [number]: boolean } = {}
	local boxes: { Box } = {}
	for _, start in order do
		if used[start] then
			continue
		end
		local look, low = cubes[start].look, cubes[start].cell
		-- The free cubes of this look between two cells, or nothing if any is missing.
		local function filled(from: Cell, to: Cell): { number }?
			local found: { number } = {}
			for x = from.x, to.x do
				for y = from.y, to.y do
					for z = from.z, to.z do
						local index = at[key(x, y, z)]
						if not index or used[index] or cubes[index].look ~= look then
							return nil
						end
						table.insert(found, index)
					end
				end
			end
			return found
		end
		-- Grows along a row, then the row into a layer, then the layer upward.
		local members, high = { start }, low
		for _, by in { X, Z, Y } do
			while true do
				local to = { x = high.x + by.x, y = high.y + by.y, z = high.z + by.z }
				local more = filled({
					x = if by.x == 1 then to.x else low.x,
					y = if by.y == 1 then to.y else low.y,
					z = if by.z == 1 then to.z else low.z,
				}, to)
				if not more then
					break
				end
				table.move(more, 1, #more, #members + 1, members)
				high = to
			end
		end
		for _, index in members do
			used[index] = true
		end
		table.insert(boxes, { low = low, high = high, members = members })
	end
	return boxes
end

-- Which of these cells is closest to a point, both in cells: the first cell reaches from 0 to 1. A point on the side of
-- a box belongs to the cube behind it. Returns the cell's place in the list.
function ChassisBoxes.nearest(cells: { Cell }, x: number, y: number, z: number): number
	local best, closest = 1, math.huge
	for index, cell in cells do
		local away = (x - cell.x - 0.5) ^ 2 + (y - cell.y - 0.5) ^ 2 + (z - cell.z - 0.5) ^ 2
		if away < closest then
			best, closest = index, away
		end
	end
	return best
end

return ChassisBoxes
