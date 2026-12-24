--!strict
-- A running server writes an arena's ground into terrain in small steps. It has to follow the height map, put rock on
-- cliffs, keep roads, stay inside the arena's circle and come out the same however the work is split.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local Vector3 = roblox.Vector3

-- A small map: 40 by 40 cells of 10 studs, so the arena is 200 studs in radius.
local SIDE, STEP, UNIT = 40, 10, 8
local RADIUS = SIDE * STEP / 2
local ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
-- Numbers of the kinds of ground in a map, counted from 0.
local SAND, ROAD = 0, 2

local function encode(text: string): string
	local out = {}
	for i = 1, #text, 3 do
		local a, b, c = string.byte(text, i, i + 2)
		local value = a * 65536 + (b or 0) * 256 + (c or 0)
		for k = 0, 3 do
			local at = value // 64 ^ (3 - k) % 64 + 1
			local used = k < 2 or (k == 2 and b ~= nil) or c ~= nil
			table.insert(out, if used then string.sub(ALPHABET, at, at) else "=")
		end
	end
	return table.concat(out)
end

local function decode(text: string): string
	local out = {}
	local value, bits = 0, 0
	for letter in string.gmatch(text, "[%w+/]") do
		value = value * 64 + (string.find(ALPHABET, letter, 1, true) :: number) - 1
		bits += 6
		if bits >= 8 then
			bits -= 8
			table.insert(out, string.char(value // 2 ^ bits % 256))
			value %= 2 ^ bits
		end
	end
	return table.concat(out)
end

type Cell = { material: any, share: number }
local world: { [number]: Cell } = {}

local function key(x: number, y: number, z: number): number
	return ((x + 20000) * 40000 + z + 20000) * 4096 + y + 2048
end

-- Calls `visit` for every cell of a region, with its place in the arrays.
local function each(region: any, visit: (number, number, number, number) -> ())
	local low, high = region.min / 4, region.max / 4
	for x = low.X, high.X - 1 do
		for y = low.Y, high.Y - 1 do
			for z = low.Z, high.Z - 1 do
				visit(x - low.X + 1, y - low.Y + 1, z - low.Z + 1, key(x, y, z))
			end
		end
	end
end

local air = roblox.Enum.Material.Air
local terrain = {
	FillRegion = function(_: any, region: any, _resolution: number, material: any)
		each(region, function(_, _, _, at)
			world[at] = { material = material, share = if material == air then 0 else 1 }
		end)
	end,
	ReadVoxels = function(_: any, region: any)
		local materials: any, shares: any = {}, {}
		each(region, function(x, y, z, at)
			materials[x] = materials[x] or {}
			materials[x][y] = materials[x][y] or {}
			shares[x] = shares[x] or {}
			shares[x][y] = shares[x][y] or {}
			local cell = world[at]
			materials[x][y][z] = if cell then cell.material else air
			shares[x][y][z] = if cell then cell.share else 0
		end)
		return materials, shares
	end,
	WriteVoxels = function(_: any, region: any, _resolution: number, materials: any, shares: any)
		local size = (region.max - region.min) / 4
		assert(
			#materials == size.X and #materials[1] == size.Y and #materials[1][1] == size.Z,
			"Arrays of the wrong size"
		)
		each(region, function(x, y, z, at)
			world[at] = { material = materials[x][y][z], share = shares[x][y][z] }
		end)
	end,
}

local services = {
	EncodingService = {
		Base64Decode = function(_: any, data: buffer): buffer
			return buffer.fromstring(decode(buffer.tostring(data)))
		end,
		DecompressBuffer = function(_: any, data: buffer): buffer
			return buffer.fromstring(serde.decompress("zstd", buffer.tostring(data)))
		end,
	},
}
local ArenaTerrain = luau.load(fs.readFile("src/server/ArenaTerrain.luau"), {
	debugName = "ArenaTerrain",
	environment = {
		Vector3 = Vector3,
		typeof = roblox.typeof,
		Enum = { Material = roblox.Enum.Material, CompressionAlgorithm = { Zstd = 1 } },
		Region3 = {
			new = function(low: any, high: any)
				return { min = low, max = high }
			end,
		},
		workspace = { Terrain = terrain },
		game = {
			GetService = function(_: any, name: string)
				return (services :: any)[name]
			end,
		},
		require = function(item: any)
			return item.value
		end,
	},
})()

-- Packs a map as models/map/arena_export.py does. `at` gets the place of a cell of the map in studs from the middle, with
-- Z growing to the south, and gives its height and kind.
local function land(at: (number, number) -> (number, number), lifts: { any }, kinds: { any }?): any
	local steps, ground = {}, {}
	local before = 0
	for row = 0, SIDE - 1 do
		for column = 0, SIDE - 1 do
			-- The first row of the map is the southern one.
			local height, kind = at((column + 0.5) * STEP - RADIUS, RADIUS - (row + 0.5) * STEP)
			local now = math.round(height * UNIT)
			local step = now - before
			before = now
			table.insert(steps, if step >= 0 then step * 2 else -step * 2 - 1)
			table.insert(ground, string.char(kind))
		end
	end
	local low, high = {}, {}
	for _, step in steps do
		table.insert(low, string.char(step % 256))
		table.insert(high, string.char(step // 256))
	end
	local raw = table.concat(low) .. table.concat(high) .. table.concat(ground)
	local text = encode(serde.compress("zstd", raw))
	local half = #text // 8 * 4
	local values: { [string]: any } = {
		Map = { side = SIDE, step = STEP, unit = UNIT, parts = 2, lifts = lifts, kinds = kinds },
		Data1 = string.sub(text, 1, half),
		Data2 = string.sub(text, half + 1),
	}
	local children = {}
	for name, value in values do
		children[name] = {
			value = value,
			IsA = function()
				return true
			end,
		}
	end
	return {
		Name = "Land",
		FindFirstChild = function(_: any, name: string)
			return children[name]
		end,
	}
end

-- Writes the whole map, `seconds` at a time, and gives back the cells and how often it took a step.
local function write(folder: any, middle: any, seconds: number): ({ [number]: Cell }, number)
	world = {}
	local writer = ArenaTerrain.new(folder, middle)
	assert(ArenaTerrain.progress(writer) == 0, "Progress starts at 0")
	local steps, last = 0, 0
	repeat
		local done = ArenaTerrain.step(writer, seconds)
		local progress = ArenaTerrain.progress(writer)
		assert(progress >= last and progress <= 1, `Progress went from {last} to {progress}`)
		assert(done == (progress == 1), "Progress is 1 exactly when the map is written")
		last = progress
		steps += 1
	until done
	assert(ArenaTerrain.step(writer, seconds), "A written map stays written")
	return world, steps
end

local function same(one: { [number]: Cell }, other: { [number]: Cell })
	for at, cell in one do
		local twin = other[at]
		assert(twin and twin.material == cell.material and twin.share == cell.share, "The cells differ")
	end
	for at in other do
		assert(one[at], "The cells differ in number")
	end
end

-- The column of cells at a place in studs from the middle: how high it is filled, and the material of its top cell.
local function column(cells: { [number]: Cell }, middle: any, x: number, z: number): (number?, any)
	local cx, cz = (middle.X + x) // 4, (middle.Z + z) // 4
	for y = (middle.Y + 800) // 4, (middle.Y - 200) // 4, -1 do
		local cell = cells[key(cx, y, cz)]
		if cell and cell.share > 0 then
			return (y + cell.share) * 4 - middle.Y, cell.material
		end
	end
	return nil, nil
end

local middle = Vector3.new(16200, 400, -800)
local Material = roblox.Enum.Material

-- Flat ground with a road along the east-west axis, 80 studs south of the middle, and a lift in the middle.
-- The map keeps heights in eighths of a stud.
local HEIGHT = 101.25
local flat = land(function(_, z)
	return HEIGHT, if z > 60 and z < 100 then ROAD else SAND
end, { Vector3.new(0, HEIGHT, 0) })
local cells = write(flat, middle, 100)
for x = -130, 130, 12 do
	for z = -130, 130, 12 do
		local top = column(cells, middle, x + 2, z + 2)
		assert(top and math.abs(top - HEIGHT) <= 2 + 1e-6, `Flat ground at {HEIGHT} is at {top} at {x}, {z}`)
	end
end
for x = -150, 150, 8 do
	local _, road = column(cells, middle, x, 82)
	assert(road == Material.Mud, `The road is {road} at {x}`)
	local _, sand = column(cells, middle, x, -82)
	assert(sand == Material.Sand, `The ground beside the road is {sand} at {x}`)
end

-- Nothing is written outside the arena's circle, and under the lift the ground is solid far down.
for at, cell in cells do
	if cell.share > 0 then
		local x = (at // 4096 // 40000 - 20000 + 0.5) * 4 - middle.X
		local z = (at // 4096 % 40000 - 20000 + 0.5) * 4 - middle.Z
		assert(x * x + z * z < RADIUS * RADIUS, `A cell outside the circle at {x}, {z}`)
	end
end
local deep = cells[key(middle.X // 4, (middle.Y - 800) // 4, middle.Z // 4)]
assert(deep and deep.share == 1 and deep.material == Material.Rock, "The ground under a lift isn't solid")

-- Splitting the work changes nothing.
local split, steps = write(flat, middle, 0)
assert(steps > 16, `A tiny budget took only {steps} steps`)
same(cells, split)

-- A cliff of 200 studs, west low and east high, becomes rock. Away from it the ground stays sand.
local cliff = land(function(x)
	return if x < 0 then 20 else 220, SAND
end, {})
local rocky = write(cliff, middle, 100)
local rock: { [any]: boolean } = { [Material.Rock] = true, [Material.Slate] = true, [Material.Basalt] = true }
local steep = 0
for x = -40, 40, 4 do
	local top, material = column(rocky, middle, x + 2, 2)
	assert(top, `The cliff has a hole at {x}`)
	if top > 50 and top < 190 then
		steep += 1
		assert(rock[material], `The cliff is {material} at {x}`)
	end
end
assert(steep > 0, "No cell stands on the cliff's face")
local _, far = column(rocky, middle, -150, 2)
assert(far == Material.Sand, `The ground away from the cliff is {far}`)

-- Water fills up to the height of the map, with solid ground 12 studs below.
local kinds = {}
for index, item in { "Sand", "Ground", "Mud", "Salt", "Rock", "Slate", "Basalt", "Water" } do
	local role = if index == 8 then "liquid" elseif index >= 5 then "rock" elseif index >= 3 then "road" else "ground"
	kinds[index] = { material = item, role = role }
end
local lake = write(
	land(function()
		return 40, 7
	end, {}, kinds),
	middle,
	100
)
local level, surface = column(lake, middle, 2, 2)
assert(level and math.abs(level - 40) < 1e-6 and surface == Material.Water, `Water is at {level}`)
for y = 29, 39, 4 do
	local cell = lake[key(middle.X // 4, (middle.Y + y) // 4, middle.Z // 4)]
	assert(cell.material == Material.Water, `No water {40 - y} studs down`)
end
local bed = lake[key(middle.X // 4, (middle.Y + 26) // 4, middle.Z // 4)]
assert(bed.material == Material.Sand and bed.share == 1, "No solid ground 12 studs under the water")

-- Two writers at work at the same time don't disturb each other.
local other = Vector3.new(-16200, 400, -800)
local alone = write(cliff, other, 100)
world = {}
local first, second = ArenaTerrain.new(flat, middle), ArenaTerrain.new(cliff, other)
repeat
	local a, b = ArenaTerrain.step(first, 0), ArenaTerrain.step(second, 0)
until a and b
local together = table.clone(cells)
for at, cell in alone do
	together[at] = cell
end
same(together, world)

-- Terrain is a grid of 4 studs, so a middle off it is a mistake.
for _, off in { Vector3.new(1, 0, 0), Vector3.new(0, 2, 0), Vector3.new(0, 0, 3) } do
	assert(not pcall(ArenaTerrain.new, flat, middle + off), `A middle off the grid by {off} was accepted`)
end

print("arenaTerrain: all checks passed")
