--!strict
local ChassisBoxes = require("../src/shared/ChassisBoxes")
local LoadTestBuild = require("../src/shared/LoadTestBuild")

-- Every cube is in exactly one box, each box holds only its own cubes, and all of them look the same.
local function check(cubes: { ChassisBoxes.Cube }): number
	local boxes = ChassisBoxes.of(cubes)
	local seen: { [number]: boolean } = {}
	for _, box in boxes do
		local low, high = box.low, box.high
		local room = (high.x - low.x + 1) * (high.y - low.y + 1) * (high.z - low.z + 1)
		assert(room == #box.members, "A box covers a cell without a cube")
		for _, index in box.members do
			local c = cubes[index].cell
			assert(not seen[index], "A cube is in two boxes")
			seen[index] = true
			assert(c.x >= low.x and c.y >= low.y and c.z >= low.z, "A cube is outside its box")
			assert(c.x <= high.x and c.y <= high.y and c.z <= high.z, "A cube is outside its box")
			assert(cubes[index].look == cubes[box.members[1]].look, "A box mixes two looks")
		end
	end
	for index in cubes do
		assert(seen[index], "A cube is in no box")
	end
	return #boxes
end

local function block(wide: number, high: number, deep: number, look: (number) -> string): { ChassisBoxes.Cube }
	local cubes: { ChassisBoxes.Cube } = {}
	for x = 1, wide do
		for y = 1, high do
			for z = 1, deep do
				table.insert(cubes, { cell = { x = x, y = y, z = z }, look = look(x) })
			end
		end
	end
	return cubes
end
local function plain(): string
	return "plain"
end
assert(#ChassisBoxes.of({}) == 0)
assert(check(block(1, 1, 1, plain)) == 1)
assert(check(block(6, 4, 3, plain)) == 1, "A solid block is one box")
-- Two colors side by side stay two boxes.
assert(check(block(6, 4, 3, function(x)
	return if x > 3 then "red" else "plain"
end)) == 2)
-- Shooting one cube out of a solid block leaves the hole open.
local holed = block(5, 5, 5, plain)
table.remove(holed, 63)
assert(check(holed) > 1)

-- A shot hits a box of cubes on its outside. The cube that gets the damage is the one right behind that spot.
do
	local cells: { ChassisBoxes.Cell } = {}
	for _, cube in block(6, 4, 3, plain) do
		table.insert(cells, cube.cell)
	end
	for index, cell in cells do
		local x, y, z = cell.x + 0.3, cell.y + 0.8, cell.z + 0.4
		assert(ChassisBoxes.nearest(cells, x, y, z) == index, "A spot inside a cube belongs to it")
		if cell.x == 6 then
			assert(ChassisBoxes.nearest(cells, 7.01, y, z) == index, "A hit on the side belongs to the cube behind it")
		end
	end
end

-- The full mech of the load test moves as at most a fifth as many blocks as it has cubes.
local full: { ChassisBoxes.Cube } = {}
for _, placed in LoadTestBuild() do
	if placed.id == "JunkCube" and placed.cell then
		table.insert(full, { cell = placed.cell, look = "plain" })
	end
end
local count = check(full)
assert(count <= #full / 5, `{#full} cubes became {count} boxes`)

for _ = 1, 200 do
	local cubes: { ChassisBoxes.Cube } = {}
	for _, cube in block(6, 6, 6, plain) do
		if math.random() < 0.7 then
			cube.look = if math.random() < 0.8 then "plain" else "red"
			table.insert(cubes, cube)
		end
	end
	check(cubes)
end
print(`ok: {#full} cubes of a full mech joined into {count} boxes, holes, colors and 200 random bodies`)
