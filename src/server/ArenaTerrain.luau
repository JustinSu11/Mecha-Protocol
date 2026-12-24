--!strict
--!native
--!optimize 2
-- Writes an arena's ground into terrain while the game runs, a few milliseconds at a time. The ground is the height map
-- that models/map/arena_export.py packs into the modules `Map`, `Data1`, `Data2` and so on. The shape and the materials
-- are the ones of the Studio script (models/map/arena_ground.luau), whose look is approved, so change both together.
-- The map's place must still be empty: nothing above or below the ground gets cleared. Colors and textures are not set
-- here, because they are the same for the whole world.
local EncodingService = game:GetService("EncodingService")

local ArenaTerrain = {}

local CELL = 4
-- The ground is a crust, and solid down to FLOOR only around the lifts, or the map would hold over a billion filled cells.
local FLOOR = -824
-- Cells along one side of the squares that are written at once.
local SQUARE = 32
local CRUST = 32
local PAD_SIZE = 360
-- Under this many cells of sand comes rock, or a cliff shows a stripe of sand all the way down.
local SKIN = 3
-- Roblox draws the ground this many studs over the cells that are filled.
local OVER = 2
-- A cell of the map is Map.step studs wide, so what is smaller than that is made here: rock breaks into blocks of these
-- widths, each slid out or in by up to so many studs, and into ledges this many studs high.
local BLOCKS = { { wide = 170, push = 48 }, { wide = 68, push = 18 } }
local LEDGE = 110
-- Rock that is thinner than twice this many cells is taken off, or it stands up as a needle.
local THIN = 5
-- The cells around a square that are looked at with it: the thin rock is found with the ground around it, and rock has
-- to reach down to the ground of the square beside this one.
local MORE = 2 + 2 * THIN
local WIDE = SQUARE + 2 * MORE
-- Water is this many cells deep over solid ground.
local DEEP = 3
-- The rock and its two layers, as numbers in the list of kinds.
local ROCK, DARK, LIGHT = 5, 6, 7
-- Rock lies in layers that wave a little: from the bottom up, how thick each is in studs.
local LAYERS = {
	{ thick = 110, kind = ROCK },
	{ thick = 36, kind = DARK },
	{ thick = 84, kind = ROCK },
	{ thick = 32, kind = LIGHT },
	{ thick = 60, kind = ROCK },
	{ thick = 20, kind = DARK },
}
local STACK = 342
local AIR = Enum.Material.Air
-- The results of the last columns of cells are kept, so the squares around one don't work them out again. It has to be
-- more than WIDE.
local KEPT = 64
-- How many numbers of the height map are unpacked between two looks at the clock.
local BATCH = 4096

export type Role = "ground" | "road" | "rock" | "liquid"
type Kind = { material: Enum.Material, role: Role }

local TODAY: { { material: string, role: Role } } = {
	{ material = "Sand", role = "ground" },
	{ material = "Ground", role = "ground" },
	{ material = "Mud", role = "road" },
	{ material = "Salt", role = "road" },
	{ material = "Rock", role = "rock" },
	{ material = "Slate", role = "rock" },
	{ material = "Basalt", role = "rock" },
}

type Block = { u: number, v: number, lift: number }

export type Writer = {
	land: Instance,
	-- The corner of the arena in the world.
	from: Vector3,
	side: number,
	step: number,
	unit: number,
	parts: number,
	radius: number,
	-- Squares along one side.
	squares: number,
	lifts: { Vector3 },
	kinds: { Kind },
	-- The rock at each stud of the layers.
	strata: { Enum.Material },
	stage: "parts" | "decode" | "decompress" | "heights" | "squares" | "done",
	text: { string },
	packed: buffer,
	raw: buffer,
	-- The height and the kind (counted from 0) of every cell of the map, row by row from the south.
	heights: buffer,
	ground: buffer,
	unpacked: number,
	height: number,
	square: number,
	-- For each terrain cell along one axis: the cell of the map, and how much it and its two neighbors count.
	near: buffer,
	weights: buffer,
	-- The last columns: for each cell the column it holds (plus 1,000), its height and its kind.
	tags: buffer,
	tall: buffer,
	looks: buffer,
	blocks: { { [number]: Block } },
	-- Room for the square that is being written.
	all: buffer,
	least: buffer,
	spareA: buffer,
	spareB: buffer,
	materials: { { { Enum.Material } } },
	fill: { { { number } } },
	spareMaterials: { { Enum.Material } },
	spareFill: { { number } },
}

local function positive(value: unknown, name: string): number
	assert(type(value) == "number" and value > 0 and value % 1 == 0, `Map.{name} must be a whole number above 0`)
	return value
end

local function material(name: unknown): Enum.Material
	for _, item in Enum.Material:GetEnumItems() do
		if item.Name == name then
			return item
		end
	end
	error(`{tostring(name)} is not a material`)
end

local function readKinds(list: unknown): { Kind }
	local given: unknown = if list == nil then TODAY else list
	assert(type(given) == "table", "Map.kinds must be a list")
	local kinds: { Kind } = {}
	for index, item: unknown in ipairs(given :: { unknown }) do
		assert(type(item) == "table", "Map.kinds must hold tables")
		local entry = item :: { [string]: unknown }
		local role = entry.role
		assert(role == "ground" or role == "road" or role == "rock" or role == "liquid", "Unknown role in Map.kinds")
		kinds[index] = { material = material(entry.material), role = role :: Role }
	end
	assert(#kinds >= LIGHT and #kinds <= 256, "Map.kinds needs the rock and its layers at 5, 6 and 7")
	return kinds
end

-- The rock at each whole stud of one stack of layers, counted from its bottom.
local function strata(kinds: { Kind }): { Enum.Material }
	local list: { Enum.Material } = {}
	for _, item in LAYERS do
		for _ = 1, item.thick do
			table.insert(list, kinds[item.kind].material)
		end
	end
	return list
end

local function module(land: Instance, name: string): unknown
	local found = land:FindFirstChild(name)
	assert(found and found:IsA("ModuleScript"), `{land.Name} has no ModuleScript {name}`)
	-- The type checker only follows a require of a path it knows.
	local load: (ModuleScript) -> unknown = require
	return load(found)
end

-- Where a cell of the terrain lies on the map along one axis. These weights give a soft surface that never swings over a
-- cliff's edge.
local function weigh(writer: Writer)
	local count = writer.squares * SQUARE + 2 * MORE
	writer.near, writer.weights = buffer.create(count * 4), buffer.create(count * 24)
	for index = 0, count - 1 do
		local at = (index - MORE + 0.5) * CELL / writer.step - 0.5
		local near = math.round(at)
		local off = at - near
		buffer.writei32(writer.near, index * 4, near)
		buffer.writef64(writer.weights, index * 24, 0.5 * (0.5 - off) ^ 2)
		buffer.writef64(writer.weights, index * 24 + 8, 0.75 - off * off)
		buffer.writef64(writer.weights, index * 24 + 16, 0.5 * (0.5 + off) ^ 2)
	end
end

function ArenaTerrain.new(land: Instance, middle: Vector3): Writer
	local map = module(land, "Map")
	assert(type(map) == "table", "Map must return a table")
	local data = map :: { [string]: unknown }
	local side, step = positive(data.side, "side"), data.step
	assert(type(step) == "number" and step > 0, "Map.step must be a number above 0")
	local parts = positive(data.parts, "parts")
	for index = 1, parts do
		assert(land:FindFirstChild(`Data{index}`), `{land.Name} has no Data{index}`)
	end
	local lifts: { Vector3 } = {}
	assert(type(data.lifts) == "table", "Map.lifts must be a list")
	for _, lift: unknown in ipairs(data.lifts :: { unknown }) do
		assert(typeof(lift) == "Vector3", "Map.lifts must hold places")
		table.insert(lifts, lift)
	end
	local radius = side * step / 2
	assert(radius % CELL == 0, "The arena's radius has to be a whole number of terrain cells")
	for _, value in { middle.X, middle.Y, middle.Z } do
		assert(math.abs(value / CELL - math.round(value / CELL)) < 0.01, "The arena is off the terrain grid")
	end

	local squares = math.ceil(2 * radius / CELL / SQUARE)
	local rows = squares * SQUARE + 2 * MORE
	local kinds = readKinds(data.kinds)
	local writer: Writer = {
		land = land,
		from = middle - Vector3.new(radius, 0, radius),
		side = side,
		step = step,
		unit = positive(data.unit, "unit"),
		parts = parts,
		radius = radius,
		squares = squares,
		lifts = lifts,
		kinds = kinds,
		strata = strata(kinds),
		stage = "parts",
		text = {},
		packed = buffer.create(0),
		raw = buffer.create(0),
		heights = buffer.create(0),
		ground = buffer.create(0),
		unpacked = 0,
		height = 0,
		square = 0,
		near = buffer.create(0),
		weights = buffer.create(0),
		tags = buffer.create(KEPT * rows * 4),
		tall = buffer.create(KEPT * rows * 8),
		looks = buffer.create(KEPT * rows),
		blocks = { {}, {} },
		all = buffer.create(WIDE * WIDE * 8),
		least = buffer.create(WIDE * WIDE * 8),
		spareA = buffer.create(WIDE * WIDE * 8),
		spareB = buffer.create(WIDE * WIDE * 8),
		materials = {},
		fill = {},
		spareMaterials = {},
		spareFill = {},
	}
	for a = 1, SQUARE do
		writer.materials[a], writer.fill[a] = {}, {}
	end
	weigh(writer)
	return writer
end

-- The height of the map at a place in studs from its corner.
local function sample(writer: Writer, across: number, along: number): number
	local heights, side = writer.heights, writer.side
	local last = side - 1
	local atX = (across / CELL - 0.5 + 0.5) * CELL / writer.step - 0.5
	local atZ = (along / CELL - 0.5 + 0.5) * CELL / writer.step - 0.5
	local i, j = math.round(atX), math.round(atZ)
	local x, z = atX - i, atZ - j
	local i0, i1, i2 = 0.5 * (0.5 - x) ^ 2, 0.75 - x * x, 0.5 * (0.5 + x) ^ 2
	local j0, j1, j2 = 0.5 * (0.5 - z) ^ 2, 0.75 - z * z, 0.5 * (0.5 + z) ^ 2
	i = math.clamp(i, 1, last - 1)
	j = math.clamp(j, 1, last - 1)
	local a, b, c = ((last - j + 1) * side + i) * 4, ((last - j) * side + i) * 4, ((last - j - 1) * side + i) * 4
	return (buffer.readf32(heights, a - 4) * i0 + buffer.readf32(heights, a) * i1 + buffer.readf32(heights, a + 4) * i2)
			* j0
		+ (buffer.readf32(heights, b - 4) * i0 + buffer.readf32(heights, b) * i1 + buffer.readf32(heights, b + 4) * i2) * j1
		+ (
				buffer.readf32(heights, c - 4) * i0
				+ buffer.readf32(heights, c) * i1
				+ buffer.readf32(heights, c + 4) * i2
			)
			* j2
end

-- How far one block of rock is slid and lifted. Many cells share a block, so it is worked out once.
local function block(writer: Writer, index: number, x: number, z: number): Block
	local cache = writer.blocks[index]
	local key = x * 65536 + z
	local found = cache[key]
	if not found then
		local push = BLOCKS[index].push
		found = {
			u = math.clamp(math.noise(x * 0.83, z * 0.83, index * 7.1) * 2.4, -1, 1) * push,
			v = math.clamp(math.noise(x * 0.83, z * 0.83, index * 9.7) * 2.4, -1, 1) * push,
			lift = math.noise(x * 0.83, z * 0.83, index * 12.3) * 0.9 / index ^ 2,
		}
		cache[key] = found
	end
	return found
end

-- Rock at a place: blocks that stand out or back, with ledges.
local function broken(writer: Writer, across: number, along: number): number
	local u, v, lift = across, along, 0
	local atX, atZ = across, along
	-- From the small blocks to the big ones. A small one lies in a big one as a whole, or the border of the big one cuts
	-- off thin slices, which stand up as needles.
	for index = #BLOCKS, 1, -1 do
		local wide = BLOCKS[index].wide
		-- The borders of the blocks wander, or they show the grid.
		local x = math.floor(atX / wide + math.noise(atX / wide * 0.55, atZ / wide * 0.55, index * 3.3) * 0.6)
		local z = math.floor(atZ / wide + math.noise(atX / wide * 0.55, atZ / wide * 0.55, index * 5.7) * 0.6)
		atX, atZ = (x + 0.5) * wide, (z + 0.5) * wide
		local slid = block(writer, index, x, z)
		u += slid.u
		v += slid.v
		lift += slid.lift
	end
	local height = sample(writer, u, v)
	local level = height / LEDGE + lift
	local whole = math.floor(level)
	local part = math.clamp((level - whole - 0.3) / 0.4, 0, 1)
	local stair = (whole + part - lift) * LEDGE
	return height + (stair - height) * 0.85 + math.noise(across / 60, along / 60, 11.5) * 7
end

-- The kind of ground around the cell `at` of the map that counts most, from how much each row and column counts. So the
-- edge of a road is a smooth line, though the cells of the map are bigger than those of the terrain.
local function kindAt(
	writer: Writer,
	at: number,
	r0: number,
	r1: number,
	r2: number,
	c0: number,
	c1: number,
	c2: number
): number
	local ground, side = writer.ground, writer.side
	local own = buffer.readu8(ground, at)
	-- At the first and the last row of the map there is nothing to look at around it.
	if at <= side or at >= side * side - side - 1 then
		return own + 1
	end
	-- The map counts its rows from the south and keeps the north first.
	local a, b, c =
		buffer.readu8(ground, at + side - 1), buffer.readu8(ground, at + side), buffer.readu8(ground, at + side + 1)
	local d, e = buffer.readu8(ground, at - 1), buffer.readu8(ground, at + 1)
	local f, g, h =
		buffer.readu8(ground, at - side - 1), buffer.readu8(ground, at - side), buffer.readu8(ground, at - side + 1)
	if a == own and b == own and c == own and d == own and e == own and f == own and g == own and h == own then
		return own + 1
	end
	local most, best = 0, 1
	for index, kind in writer.kinds do
		if kind.role ~= "rock" then
			local k = index - 1
			local sum = r0 * ((if a == k then c0 else 0) + (if b == k then c1 else 0) + (if c == k then c2 else 0))
			sum += r1 * ((if d == k then c0 else 0) + (if own == k then c1 else 0) + (if e == k then c2 else 0))
			sum += r2 * ((if f == k then c0 else 0) + (if g == k then c1 else 0) + (if h == k then c2 else 0))
			if sum > most then
				most, best = sum, index
			end
		end
	end
	return best
end

-- Works out the height and the kind of ground of the terrain cells z0 to z1 in the column x, unless they are still kept.
-- South is where Z grows, and the map counts its rows from the south.
local function survey(writer: Writer, x: number, z0: number, z1: number)
	local heights, ground, nears, weights = writer.heights, writer.ground, writer.near, writer.weights
	local tags, tall, looks = writer.tags, writer.tall, writer.looks
	local side = writer.side
	local last = side - 1
	local column = (x % KEPT) * (writer.squares * SQUARE + 2 * MORE)

	local at = x + MORE
	local nearX = buffer.readi32(nears, at * 4)
	local c0, c1, c2 =
		buffer.readf64(weights, at * 24), buffer.readf64(weights, at * 24 + 8), buffer.readf64(weights, at * 24 + 16)
	local west, center, east =
		math.clamp(nearX - 1, 0, last), math.clamp(nearX, 0, last), math.clamp(nearX + 1, 0, last)

	-- Each row of the map is worked out once for the cells that share it.
	local held = math.huge
	local h0, h1, h2, b0, b1, b2 = 0, 0, 0, 0, 0, 0
	for z = z0, z1 do
		local row = z + MORE
		local slot = column + row
		if buffer.readi32(tags, slot * 4) == x + 1000 then
			continue
		end
		local near = buffer.readi32(nears, row * 4)
		if near ~= held then
			held = near
			local function read(r: number): (number, number)
				local base = (last - math.clamp(r, 0, last)) * side
				local a, b, c = base + west, base + center, base + east
				local height = buffer.readf32(heights, a * 4) * c0
					+ buffer.readf32(heights, b * 4) * c1
					+ buffer.readf32(heights, c * 4) * c2
				local rock = (if buffer.readu8(ground, a) == ROCK - 1 then c0 else 0)
					+ (if buffer.readu8(ground, b) == ROCK - 1 then c1 else 0)
					+ (if buffer.readu8(ground, c) == ROCK - 1 then c2 else 0)
				return height, rock
			end
			h0, b0 = read(near - 1)
			h1, b1 = read(near)
			h2, b2 = read(near + 1)
		end
		local back, here, ahead =
			buffer.readf64(weights, row * 24),
			buffer.readf64(weights, row * 24 + 8),
			buffer.readf64(weights, row * 24 + 16)
		local height = h0 * back + h1 * here + h2 * ahead
		local rock = b0 * back + b1 * here + b2 * ahead
		if rock > 0.02 then
			height += (broken(writer, (x + 0.5) * CELL, (z + 0.5) * CELL) - height) * math.min(rock * 1.5, 1)
		end
		local kind = ROCK
		if rock <= 0.3 then
			local cell = (last - math.clamp(near, 0, last)) * side + center
			kind = kindAt(writer, cell, back, here, ahead, c0, c1, c2)
		end
		buffer.writei32(tags, slot * 4, x + 1000)
		buffer.writef64(tall, slot * 8, height)
		buffer.writeu8(looks, slot, kind)
	end
end

-- For the cells `from` to `to` of the lines `first` to `last`, the least (or with `most`, the greatest) value within THIN
-- cells of each along one axis. `step` leads along that axis and `across` from line to line.
local function spread(
	values: buffer,
	result: buffer,
	first: number,
	last: number,
	from: number,
	to: number,
	step: number,
	across: number,
	most: boolean
)
	for line = first, last do
		for i = from, to do
			local at = line * across + i * step
			local best = buffer.readf64(values, at * 8)
			if most then
				for k = -THIN, THIN do
					local value = buffer.readf64(values, (at + k * step) * 8)
					best = if value > best then value else best
				end
			else
				for k = -THIN, THIN do
					local value = buffer.readf64(values, (at + k * step) * 8)
					best = if value < best then value else best
				end
			end
			buffer.writef64(result, at * 8, best)
		end
	end
end

-- Takes the thin rock off the square: the least height around each cell, and then the greatest of those. Only the cells
-- that are used afterwards are worked out.
local function thin(writer: Writer): buffer
	local all, one, two, least = writer.all, writer.spareA, writer.spareB, writer.least
	local inner, outer = MORE - 2, WIDE - MORE + 1
	-- Along the second axis, then along the first, where the lines are the cells and `step` is a whole line.
	spread(all, one, 0, WIDE - 1, inner - THIN, outer + THIN, 1, WIDE, false)
	spread(one, two, inner - THIN, outer + THIN, inner - THIN, outer + THIN, WIDE, 1, false)
	spread(two, one, inner - THIN, outer + THIN, inner, outer, 1, WIDE, true)
	spread(one, least, inner, outer, inner, outer, WIDE, 1, true)
	return least
end

-- Whether a square is so near to a lift that its shaft needs solid ground.
local function isLift(writer: Writer, x: number, z: number): boolean
	local half = SQUARE * CELL / 2
	local across, along = x * CELL + half - writer.radius, z * CELL + half - writer.radius
	for _, at in writer.lifts do
		if math.max(math.abs(at.X - across), math.abs(at.Z - along)) < PAD_SIZE / 2 + half + CELL * 4 then
			return true
		end
	end
	return false
end

local function region(writer: Writer, x: number, z: number, low: number, high: number): Region3
	local start = writer.from + Vector3.new(x * CELL, low, z * CELL)
	return Region3.new(start, start + Vector3.new(SQUARE * CELL, high - low, SQUARE * CELL))
end

-- The tables for a whole square that is `layers` cells high. They are used again for the next one.
local function voxels(writer: Writer, layers: number): ({ { { Enum.Material } } }, { { { number } } })
	for a = 1, SQUARE do
		local materials, fill = writer.materials[a], writer.fill[a]
		while #materials > layers do
			table.insert(writer.spareMaterials, table.remove(materials) :: { Enum.Material })
			table.insert(writer.spareFill, table.remove(fill) :: { number })
		end
		while #materials < layers do
			table.insert(materials, table.remove(writer.spareMaterials) or table.create(SQUARE, Enum.Material.Air))
			table.insert(fill, table.remove(writer.spareFill) or table.create(SQUARE, 0))
		end
	end
	return writer.materials, writer.fill
end

-- Writes the square whose first cell is x, z.
local function write(writer: Writer, x: number, z: number)
	local radius, kinds, rocks = writer.radius, writer.kinds, writer.strata
	local function isInside(cx: number, cz: number): boolean
		local across, along = (cx + 0.5) * CELL - radius, (cz + 0.5) * CELL - radius
		return across * across + along * along < radius * radius
	end
	local inside = 0
	for a = 0, SQUARE - 1 do
		for b = 0, SQUARE - 1 do
			if isInside(x + a, z + b) then
				inside += 1
			end
		end
	end
	if inside == 0 then
		return
	end
	local whole = inside == SQUARE * SQUARE

	local all, tall, looks = writer.all, writer.tall, writer.looks
	local rows = writer.squares * SQUARE + 2 * MORE
	local isRock = false
	for i = 0, WIDE - 1 do
		local cx = x - MORE + i
		survey(writer, cx, z - MORE, z - MORE + WIDE - 1)
		local slot = (cx % KEPT) * rows + z
		buffer.copy(all, i * WIDE * 8, tall, slot * 8, WIDE * 8)
		for k = 0, WIDE - 1 do
			isRock = isRock or buffer.readu8(looks, slot + k) == ROCK
		end
	end
	if isRock then
		all = thin(writer)
	end

	local low, high = math.huge, -math.huge
	for i = MORE - 2, MORE + SQUARE + 1 do
		for k = MORE - 2, MORE + SQUARE + 1 do
			local height = buffer.readf64(all, (i * WIDE + k) * 8)
			low = math.min(low, height)
			high = math.max(high, height)
		end
	end
	local bottom = math.floor(low / CELL) * CELL - CRUST
	local top = math.ceil(high / CELL) * CELL + CELL
	local terrain = workspace.Terrain
	if whole and bottom > FLOOR and isLift(writer, x, z) then
		terrain:FillRegion(region(writer, x, z, FLOOR, bottom), CELL, kinds[ROCK].material)
	end
	local place = region(writer, x, z, bottom, top)
	local layers = (top - bottom) / CELL
	local materials, fill
	if whole then
		materials, fill = voxels(writer, layers)
	else
		-- A square on the edge keeps what is outside the arena.
		materials, fill = terrain:ReadVoxels(place, CELL)
	end

	for a = 1, SQUARE do
		local column = ((x + a - 1) % KEPT) * rows + z + MORE
		for b = 1, SQUARE do
			if not (whole or isInside(x + a - 1, z + b - 1)) then
				continue
			end
			local here = (a - 1 + MORE) * WIDE + b - 1 + MORE
			local height = buffer.readf64(all, here * 8)
			local look = buffer.readu8(looks, column + b - 1)
			local role = kinds[look].role

			local columnMaterials, columnFill = materials[a], fill[a]
			if role == "liquid" then
				local surface = (height - bottom) / CELL
				local full = math.floor(surface)
				local water, bed = kinds[look].material, kinds[1].material
				for y = 1, layers do
					local share = if y <= full then 1 elseif y == full + 1 then surface - full else 0
					columnFill[y][b] = share
					columnMaterials[y][b] = if share == 0 then AIR elseif y <= full - DEEP then bed else water
				end
				continue
			end

			-- What is steeper than a mech can climb is rock, whatever the map says. The edge of a wheel track is a step
			-- too, but only a cliff turns a road into rock.
			local most = CELL * (if role == "road" then 3 else 1.2)
			if
				math.abs(buffer.readf64(all, (here + 1) * 8) - height) > most
				or math.abs(buffer.readf64(all, (here - 1) * 8) - height) > most
				or math.abs(buffer.readf64(all, (here + WIDE) * 8) - height) > most
				or math.abs(buffer.readf64(all, (here - WIDE) * 8) - height) > most
			then
				look = ROCK
			end
			local cells = (height - bottom - OVER) / CELL
			local full = math.floor(cells)
			local rest = cells - full
			local skin = if look == ROCK then math.huge else full + 1 - SKIN
			local across, along = (x + a) * CELL, (z + b) * CELL
			local wave = math.noise(across / 1000, along / 1000, 0.5) * 140
			local own = kinds[look].material
			-- The full cells, then the one that is partly full, then air.
			for y = 1, math.min(full, layers) do
				columnFill[y][b] = 1
				columnMaterials[y][b] = if y > skin then own else rocks[(bottom + y * CELL + wave) % STACK // 1 + 1]
			end
			local part = full + 1
			if part >= 1 and part <= layers then
				columnFill[part][b] = rest
				columnMaterials[part][b] = if rest == 0
					then AIR
					elseif part > skin then own
					else rocks[(bottom + part * CELL + wave) % STACK // 1 + 1]
			end
			for y = math.max(full + 2, 1), layers do
				columnFill[y][b] = 0
				columnMaterials[y][b] = AIR
			end
		end
	end
	terrain:WriteVoxels(place, CELL, materials, fill)
end

local function release(writer: Writer)
	local empty = buffer.create(0)
	writer.heights, writer.ground, writer.near, writer.weights = empty, empty, empty, empty
	writer.tags, writer.tall, writer.looks = empty, empty, empty
	writer.all, writer.least, writer.spareA, writer.spareB = empty, empty, empty, empty
	writer.blocks, writer.materials, writer.fill = {}, {}, {}
	writer.spareMaterials, writer.spareFill = {}, {}
end

-- Does the next small piece of the work.
local function advance(writer: Writer)
	local count = writer.side * writer.side
	if writer.stage == "parts" then
		local index = #writer.text + 1
		local part = module(writer.land, `Data{index}`)
		assert(type(part) == "string", `Data{index} must return text`)
		writer.text[index] = part
		if index == writer.parts then
			writer.stage = "decode"
		end
	elseif writer.stage == "decode" then
		writer.packed = EncodingService:Base64Decode(buffer.fromstring(table.concat(writer.text)))
		writer.text = {}
		writer.stage = "decompress"
	elseif writer.stage == "decompress" then
		writer.raw = EncodingService:DecompressBuffer(writer.packed, Enum.CompressionAlgorithm.Zstd)
		writer.packed = buffer.create(0)
		assert(buffer.len(writer.raw) == count * 3, "The height map has the wrong size")
		writer.heights, writer.ground = buffer.create(count * 4), buffer.create(count)
		writer.stage = "heights"
	elseif writer.stage == "heights" then
		local raw, heights, ground = writer.raw, writer.heights, writer.ground
		local height, unit, known = writer.height, writer.unit, #writer.kinds
		local last: number = math.min(writer.unpacked + BATCH, count) - 1
		for i = writer.unpacked, last do
			local step = buffer.readu8(raw, i) + buffer.readu8(raw, count + i) * 256
			height += if step % 2 == 0 then step / 2 else -(step + 1) / 2
			buffer.writef32(heights, i * 4, height / unit)
			local kind = buffer.readu8(raw, count * 2 + i)
			assert(kind < known, "The height map has a kind of ground that Map.kinds lacks")
			buffer.writeu8(ground, i, kind)
		end
		writer.height = height
		writer.unpacked = last + 1
		if writer.unpacked == count then
			writer.raw = buffer.create(0)
			writer.stage = "squares"
		end
	elseif writer.stage == "squares" then
		local index = writer.square
		write(writer, index // writer.squares * SQUARE, index % writer.squares * SQUARE)
		writer.square = index + 1
		if writer.square == writer.squares * writer.squares then
			release(writer)
			writer.stage = "done"
		end
	end
end

-- Works until `seconds` are used up, and always does at least one piece. True once the whole map is written.
function ArenaTerrain.step(writer: Writer, seconds: number): boolean
	local began = os.clock()
	while writer.stage ~= "done" do
		advance(writer)
		if os.clock() - began >= seconds then
			break
		end
	end
	return writer.stage == "done"
end

-- From 0 to 1. Unpacking the map is the first twentieth.
function ArenaTerrain.progress(writer: Writer): number
	if writer.stage == "done" then
		return 1
	elseif writer.stage == "squares" then
		return 0.05 + 0.95 * writer.square / (writer.squares * writer.squares)
	end
	return 0.05 * writer.unpacked / (writer.side * writer.side)
end

return ArenaTerrain
