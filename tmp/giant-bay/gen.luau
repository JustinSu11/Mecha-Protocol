-- Writes builds.luau, the test mechs. Run it from the repo's root: lune run tmp/giant-bay/gen.luau
local fs = require("@lune/fs")
local serde = require("@lune/serde")
local BuildRules = require("../../src/shared/BuildRules")
local MechLayout = require("../../src/shared/MechLayout")

-- A list of parts where no cell is used twice.
local function maker()
	local list = {}
	local function add(id, x, y, z, face, turn)
		table.insert(list, { id = id, cell = { x = x, y = y, z = z }, face = face or 1, turn = turn })
	end
	-- A hollow box of big blocks, which fill two cells each way.
	local function box(x0, x1, y0, y1, z0, z1)
		for x = x0, x1, 2 do
			for y = y0, y1, 2 do
				for z = z0, z1, 2 do
					local inner = x > x0 and x < x1 and y > y0 and y < y1 and z > z0 and z < z1
					if not inner then
						add("JunkFrame", x, y, z)
					end
				end
			end
		end
	end
	return list, add, box
end

local builds = {}
do
	-- About as tall as today's mechs.
	local list, add, box = maker()
	box(-3, 1, 0, 2, 0, 0)
	box(-1, -1, 4, 4, 0, 0)
	add("JunkFrame", -1, 0, 2)
	add("RiotReverseLeg", 1, -1, 0, 2)
	add("RiotReverseLeg", -3, -1, 0, 2)
	add("RiotCannon", 3, 2, 0, 4)
	add("RiotMachineGun", -4, 2, 0, 3)
	builds.small = list
end
do
	-- A walker, 33 cubes high.
	local list, add, box = maker()
	box(-10, 8, 8, 10, -4, 2)
	for _, s in { -10, 6 } do
		box(s, s + 2, 2, 6, -2, 0)
		box(s - 2, s + 4, 0, 0, -4, 2)
		for _, z in { -4, 2 } do
			for _, x in { s - 2, s + 4 } do
				add("SiegeReverseLeg", x, -1, z, 2)
			end
		end
	end
	box(-6, 4, 12, 14, -2, 0)
	box(-10, 8, 16, 22, -4, 2)
	box(-4, 2, 24, 26, -2, 0)
	for _, s in { -14, 10 } do
		box(s, s + 2, 18, 22, -2, 0)
		box(s, s + 2, 24, 24, -2, 0)
	end
	for _, s in { -14, 12 } do
		box(s, s, 10, 16, -2, 0)
	end
	for _, y in { 12, 15 } do
		add("SiegeCannon", 14, y, -1, 4)
		add("SiegeCannon", -15, y, -1, 3)
	end
	add("SiegeMachineGun", 4, 25, -1, 4)
	add("SiegeMachineGun", -5, 25, -1, 3)
	add("RiotCannon", 11, 26, -1, 1)
	add("RiotCannon", -13, 26, -1, 1)
	builds.giant = list
end
do
	-- 33 cubes wide and long, and the first block, which it turns around, is at a corner: the worst one to get out.
	local list, add, box = maker()
	box(0, 30, 0, 0, 0, 0)
	box(0, 30, 0, 0, 30, 30)
	box(0, 0, 0, 0, 2, 28)
	box(30, 30, 0, 0, 2, 28)
	box(14, 14, 0, 0, 2, 28)
	box(14, 14, 2, 12, 14, 14)
	for _, x in { 0, 14, 30 } do
		for _, z in { 0, 14, 30 } do
			if x ~= 14 or z ~= 14 then
				add("SiegeReverseLeg", x, -1, z, 2)
			end
		end
	end
	add("SiegeCannon", 14, 14, 14, 1)
	builds.lopsided = list
end

local text = { "-- Written by gen.luau.", "return {" }
for name, list in builds do
	list[1].grid = BuildRules.GRID
	local spots = MechLayout.place(list)
	local low, high = MechLayout.bounds(list, spots)
	print(
		name,
		#list,
		"size",
		high.x - low.x,
		high.y - low.y,
		high.z - low.z,
		serde.encode("json", MechLayout.problems(list))
	)
	local kept = {}
	for _, p in MechLayout.tidy(list) do
		kept[`{p.id} {p.cell.x} {p.cell.y} {p.cell.z}`] = true
	end
	table.insert(text, `\t{name} = \{`)
	for i, p in list do
		if not kept[`{p.id} {p.cell.x} {p.cell.y} {p.cell.z}`] then
			print("  not held:", p.id, p.cell.x, p.cell.y, p.cell.z, p.face)
		end
		local cell = `\{ x = {p.cell.x}, y = {p.cell.y}, z = {p.cell.z} \}`
		local grid = if i == 1 then `, grid = {p.grid}` else ""
		table.insert(text, `\t\t\{ id = "{p.id}", cell = {cell}, face = {p.face}{grid} \},`)
	end
	table.insert(text, "\t},")
end
table.insert(text, "}")
fs.writeFile("tmp/giant-bay/builds.luau", table.concat(text, "\n") .. "\n")
