--!strict
-- The drawing on a mech with the Blueprint look: every outer edge of the body has one line, nothing is drawn inside the
-- body, and the measurements say how big the sides really are.
local fs = require("@lune/fs")
local serde = require("@lune/serde")

local Drawing = require("../src/shared/Drawing")
local Looks = require("../src/shared/Looks")
local MechLayout = require("../src/shared/MechLayout")

type Cell = MechLayout.Cell

local function box(wide: number, high: number, deep: number): ({ Cell }, { [string]: boolean })
	local cubes: { Cell }, taken: { [string]: boolean } = {}, {}
	for x = 0, wide - 1 do
		for y = 0, high - 1 do
			for z = 0, deep - 1 do
				local cell = { x = x, y = y, z = z }
				table.insert(cubes, cell)
				taken[MechLayout.cellKey(cell)] = true
			end
		end
	end
	return cubes, taken
end
local function count(lines: { Drawing.Line }, piece: string): number
	local found = 0
	for _, line in lines do
		found += if line.piece == piece then 1 else 0
	end
	return found
end

-- A box of 4 x 2 x 6 cubes has 12 edges. Between its cubes run 3, 1 and 5 lines along each pair of sides.
local cubes, taken = box(4, 2, 6)
local lines = Drawing.lines(cubes, {}, 1000)
assert(count(lines, "Line") == 12, `{count(lines, "Line")} edges on a box`)
assert(count(lines, "Thin") == 4 * (3 + 1 + 5), `{count(lines, "Thin")} thin lines on a box`)
for _, line in lines do
	for _, point in { line.from, line.to } do
		local onSide = point.x == 0 or point.x == 40 or point.y == 0 or point.y == 20 or point.z == 0 or point.z == 60
		assert(onSide, "a line inside the body")
	end
end
-- A shorter list keeps the edges.
local short = Drawing.lines(cubes, {}, 12)
assert(#short == 12 and count(short, "Line") == 12, "the thin lines push out an edge")

-- A slope on one cube: the shape has 5 outer sides and 9 edges, and the cube under it 4 more down to the ground and 4
-- around its foot. The edge between the back of the slope and the back of the cube is flat, so it is thin, and so are
-- the ones between the triangles and the cube.
local slope: { Looks.Slope } = { { cell = { x = 0, y = 1, z = 0 }, face = 6 } }
local shape = Drawing.lines((box(1, 1, 1)), slope, 1000)
assert(count(shape, "Thin") == 3, `{count(shape, "Thin")} thin lines on a slope`)
local slanted = 0
for _, line in shape do
	if line.from.y ~= line.to.y and line.from.z ~= line.to.z then
		slanted += 1
		assert(line.piece == "Line", "the slanted edge is thin")
	end
end
assert(slanted == 2, `{slanted} slanted edges on a slope`)

-- The numbers on a side, by the way the side looks.
local function numbers(marks: { Drawing.Mark }, x: number, z: number): { [string]: number }
	local found: { [string]: number } = {}
	for _, mark in marks do
		local out = {
			x = mark.right.y * mark.up.z - mark.right.z * mark.up.y,
			z = mark.right.x * mark.up.y - mark.right.y * mark.up.x,
		}
		if out.x == x and out.z == z then
			found[mark.piece] = (found[mark.piece] or 0) + 1
		end
	end
	return found
end
-- 40 and 20 at the front, 60 and 20 at the sides, and one ring on each.
local marks = Drawing.measures(cubes, taken)
local front, side = numbers(marks, 0, -1), numbers(marks, 1, 0)
assert(front.Digit4 == 1 and front.Digit2 == 1 and front.Digit0 == 2 and front.Ring == 1, "the front isn't 40 x 20")
assert(side.Digit6 == 1 and side.Digit2 == 1 and side.Digit0 == 2 and side.Ring == 1, "the side isn't 60 x 20")
assert(front.Arrow == 4, "a measurement without its arrows")
for _, mark in marks do
	local p = mark.at
	assert(p.x >= 0 and p.x <= 40 and p.y >= 0 and p.y <= 20 and p.z >= 0 and p.z <= 60, "a sign beside the body")
end

-- A leg over the upper half of the front leaves room for the width only.
for x = 0, 3 do
	taken[MechLayout.cellKey({ x = x, y = 1, z = -1 })] = true
end
local covered = numbers((Drawing.measures(cubes, taken)), 0, -1)
assert(covered.Digit4 == 1 and not covered.Digit2 and not covered.Ring, "signs behind a leg")

-- The climbing light is brightest at its own height.
assert(Drawing.lit(10, 10, 10) == 1 and Drawing.lit(0, 20, 10) == 1, "the light passes a line and it stays dark")
assert(Drawing.lit(10, 10, 40) < 0.01, "a line is lit from 30 studs away")

-- The walls it shows on: the four sides of the box, each in one piece, and nothing behind the leg.
local plain, plainTaken = box(4, 2, 6)
local walls = Drawing.walls(plain, {}, plainTaken)
assert(#walls == 4, `{#walls} walls on a box`)
local area = 0
for _, wall in walls do
	assert(wall.low.y == 0 and wall.high.y == 20, "a wall of 2 cubes isn't 20 studs high")
	area += wall.wide * 20
end
assert(area == 2 * (40 + 60) * 20, `the walls cover {area} square studs`)
area = 0
for _, wall in Drawing.walls(cubes, {}, taken) do
	area += wall.wide * (wall.high.y - wall.low.y)
end
assert(area == 2 * (40 + 60) * 20 - 40 * 10, "light on a wall behind a leg")
-- A slope leans back by one cube, and its wall with it.
local leaning = Drawing.walls({}, slope, { ["0,1,0"] = true })
assert(#leaning == 1 and leaning[1].high.y - leaning[1].low.y == 10, "no light on a slope")
assert(math.abs(leaning[1].high.z - leaning[1].low.z) == 10, "the light on a slope doesn't lean")

-- Every gun and leg in the game has edges to draw, inside its own block, with the longest first.
local Parts = require("../src/shared/Parts")
local GUNS = { "Cannon", "Flak", "Launcher", "MachineGun", "Mortar", "Railgun", "Scattergun" }
local function isDrawn(job: string): boolean
	return string.match(job, "Leg$") ~= nil or table.find(GUNS, job) ~= nil
end
local checked = 0
for id, part in Parts.list do
	if isDrawn(Parts.jobs[id]) then
		checked += 1
		local edges = Drawing.partLines(id, 1000)
		assert(#edges >= 8, `{#edges} edges on {id}. Run models/looks/edges.py`)
		local before = math.huge
		for _, edge in edges do
			local x, y, z = edge.to.x - edge.from.x, edge.to.y - edge.from.y, edge.to.z - edge.from.z
			local long = math.sqrt(x * x + y * y + z * z)
			assert(long <= before + 0.001 and long > 1, `the edges of {id} aren't sorted`)
			before = long
			for axis, size in { x = part.size[1], y = part.size[2], z = part.size[3] } do
				local reach = math.max(math.abs((edge.from :: any)[axis]), math.abs((edge.to :: any)[axis]))
				-- The black hole gun has a ring that is wider than its block. Justin approved it that way.
				local most = if id == "ForbiddenRailgun" then math.max(size, 23) else size
				assert(reach <= most / 2 + 0.5, `an edge outside of {id}`)
			end
		end
		assert(#Drawing.partLines(id, 5) == 5, "more edges than asked for")
	end
end
assert(checked > 250, `only {checked} parts checked`)
-- A line lies on a mesh that its part really has. One left over from an older model would be missing, or hang in the air.
local assets: { [string]: number } = serde.decode("json", fs.readFile("models/assets.json"))
for id in Parts.list do
	for _, line in Drawing.partLines(id, 1000) do
		assert(assets[`{id}.{line.mesh}`], `{id} has no mesh {line.mesh}. Run models/looks/edges.py {id}`)
	end
end
assert(#Drawing.partLines("NoSuchPart", 10) == 0, "edges on a part that doesn't exist")
print("drawing: ok")
