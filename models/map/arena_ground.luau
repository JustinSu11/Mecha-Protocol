--!nocheck
-- Writes an arena's ground into Studio's terrain. The ground is a height map, packed in the modules Map and Data1, Data2
-- and so on by arena_export.py. Put all of them into one folder, with this script as `Ground`, and run in a test copy first:
--
--   local ground = require(folder.Ground)
--   ground.write(yard, 20) writes 20 squares of 128 studs and prints the seconds, to time it first
--   ground.write(yard)     writes all 12,500 squares, with a pause every tenth of a second (about 15 minutes)
--   ground.marks(yard)     puts the lift pads and the wreck sites on it, and moves today's lifts there
--   ground.pools(yard)     covers the pools of a map that has some with water, acid or lava
--   ground.compare(yard, 5000) prints how far the ground is off the map, and returns each error, the smallest first
--
-- The arena stands around the attribute Middle of `yard.Arena`, or else around the middle of the yard. Everything within
-- 8,000 studs of it is cleared, so keep a copy of the place first.
local CollectionService = game:GetService("CollectionService")
local EncodingService = game:GetService("EncodingService")
local MaterialService = game:GetService("MaterialService")

local Map = require(script.Parent.Map)

local Ground = {}

local CELL = 4
local RADIUS = 8000
-- Everything from FLOOR to SKY is cleared first. The ground itself is a crust, and solid down to FLOOR only around the
-- lifts, or the map would hold over a billion filled cells.
-- The deepest place of the new arena is 450 studs down, and a lift for the biggest mech needs a shaft of 352.
local FLOOR, SKY = -824, 1800
-- Cells along one side of the squares that are written at once.
local SQUARE = 32
-- Cells along one side of the arena.
local SIDE = 2 * RADIUS / CELL
local PAD_SIZE, SITE_SIZE = 360, 8
-- How thick the ground is, in studs.
local SHELL = 32
-- How wide one tile of a pool's surface is. Roblox allows parts of up to 2,048 studs.
local POOL = 800

-- What each part of the ground is made of, in the order of arena_export.py. The pictures are nearly gray, so the color decides.
-- Roblox makes it about 1.3 times lighter (measured on 2026-12-25). From Sandstone over Sand, Ground and Salt to Mud each kind
-- was driven on more, and is only a little darker than the one before: Roblox draws a hard border between two materials, and with
-- colors that are further apart the ground looked like camouflage. All of it is 13% darker since 2026-12-26: open sand showed at 0.72
-- to 0.75 of white, brighter than the ground of any game it was compared with, and nothing on it stood out.
local KINDS = {
	{ material = Enum.Material.Sand, color = Color3.fromRGB(134, 108, 75) },
	{ material = Enum.Material.Ground, color = Color3.fromRGB(126, 100, 69) },
	{ material = Enum.Material.Mud, color = Color3.fromRGB(106, 84, 59) },
	{ material = Enum.Material.Salt, color = Color3.fromRGB(117, 92, 64) },
	{ material = Enum.Material.Rock, color = Color3.fromRGB(131, 86, 66) },
	{ material = Enum.Material.Slate, color = Color3.fromRGB(119, 77, 60) },
	-- The pale layers of the rock. Lighter ones looked like spots of paint on the cliffs.
	{ material = Enum.Material.Basalt, color = Color3.fromRGB(158, 110, 80) },
	-- The place of a second ground, which this arena doesn't have.
	{ material = Enum.Material.Sand, color = Color3.fromRGB(134, 108, 75) },
	-- Cracked red earth, the second ground of this arena (second_ground in arena_export.py). Its hue tells it from the sand more than
	-- its brightness does: it is 12% darker, and the gravel between the two 6%.
	{ material = Enum.Material.Sandstone, color = Color3.fromRGB(130, 92, 61) },
	{ material = Enum.Material.Cobblestone, color = Color3.fromRGB(134, 99, 68) },
	{ material = Enum.Material.Limestone, color = Color3.fromRGB(171, 111, 74) },
}
if Map.kinds then
	-- The other maps bring their own, with a second ground such as ice at the end.
	KINDS = Map.kinds
end
local ROAD, RUT, ROCK, DARK, LIGHT, SECOND, CRUST, GRAVEL = 3, 4, 5, 6, 7, 8, 9, 10
local SHADE, DARKEST, PRINT = 12, 13, 14
-- Rock among the pieces of cliff wall (`calm` in arena_export.py): all of it is the darker rock, so what one sees between two pieces
-- is shade. With the layers of the other cliffs, orange clouds glowed there: far away Roblox blends one material into the next. The
-- second one is pale where it's flat, because a mech can stand there.
local CALM, CALM_TOP = 15, 16
-- The shadows of large things: the loose sand 20% and 36% darker, and a little cooler, as shade under a blue sky is. From afar they are
-- the only shadows, and Roblox's own are at a third of the sand's brightness. Snow and leafy grass only lend their smooth shape:
-- Roblox draws brick, concrete, pavement and planks as cubes, which makes stairs of every slope. The other maps bring their own.
local sand = KINDS[1].color
KINDS[SHADE] = KINDS[SHADE]
	or { material = Enum.Material.Snow, color = Color3.new(sand.R * 0.79, sand.G * 0.805, sand.B * 0.86) }
KINDS[DARKEST] = KINDS[DARKEST]
	or { material = Enum.Material.LeafyGrass, color = Color3.new(sand.R * 0.625, sand.G * 0.645, sand.B * 0.71) }
-- What a foot pressed into a road is darker than the road, on every map.
KINDS[PRINT] = KINDS[PRINT] or { material = Enum.Material.Asphalt, color = KINDS[ROAD].color:Lerp(Color3.new(), 0.22) }
-- The orange layers of the rock. A map without a color for them has its plain rock there.
local WARM = if KINDS[11] then 11 else ROCK
-- Everything that doesn't break into blocks as rock does. The dark rock is a ledge that is too narrow for a mech.
local SOFT = { 1, 2, 3, 4, DARK, SECOND, CRUST, GRAVEL, SHADE, DARKEST }
local ROADS = { [ROAD] = true, [RUT] = true, [PRINT] = true }
-- Roblox draws a hard line between two materials, and nine critics on 2026-12-26 saw patches of paint in it. So each cell of loose ground
-- takes the kind of a place near it: single cells up to about MIX studs across the border, and the border itself winds by about WIND.
-- Shadows, footprints and craters keep their shape.
local LOOSE = { true, true, [DARK] = true, [SECOND] = true, [CRUST] = true, [GRAVEL] = true }
-- A map with `smooth` has clear borders instead: a place takes the kind that counts most among the cells around it, and only winds a little.
local MIX, WIND = if Map.smooth then 0 else 84, if Map.smooth then 36 else 56
-- How many studs one picture covers. The walls here are up to six mechs high, so the rock is drawn large, and each layer at
-- another size, or it repeats.
local STUDS = {
	Rock = 320,
	Slate = 272,
	Basalt = 288,
	Sand = 80,
	Ground = 100,
	Mud = 110,
	Asphalt = 110,
	Salt = 90,
	Sandstone = 96,
	Cobblestone = 84,
	Snow = 80,
	LeafyGrass = 84,
	Limestone = 300,
	Pavement = 180,
}
-- The pictures of the ground (ground_textures.py): the color and the normal map of each. All maps share them, and so do the
-- stains around the wrecks (wrecks.py). They aren't uploaded yet, and a material takes no other pictures: until then, the ground
-- has the yard's dirt.
local PICTURES = {
	Sand = { 101324935054826, 83353163497598 },
	Gravel = { 136692332269581, 137976561156647 },
	Crust = { 120398674191231, 101606790171794 },
	Road = { 126495379845317, 72935363405873 },
	Rock = { 82196257343046, 136230007269961 },
	Stone = { 99120255563240, 119453606856521 },
	-- The crust on acid and lava, white plates with gaps between them. Only a color, and not uploaded yet.
	Pool = { 0 },
}
local SHOWS = {
	Rock = "Rock",
	Slate = "Rock",
	Basalt = "Rock",
	Sand = "Sand",
	Ground = "Gravel",
	Mud = "Road",
	Asphalt = "Road",
	Salt = "Road",
	Sandstone = "Crust",
	Cobblestone = "Gravel",
	Limestone = "Rock",
	-- The ground under a pool.
	Pavement = "Crust",
	-- Shade or the dried salt of a map. One whose open ground is real snow or grass keeps Roblox's own look for it.
	Snow = if KINDS[1].material == Enum.Material.Snow
		then nil
		elseif KINDS[SECOND].material == Enum.Material.Snow then "Crust"
		else "Sand",
	LeafyGrass = if KINDS[1].material == Enum.Material.LeafyGrass then nil else "Gravel",
}
-- Sharper pictures for the maps after The Mechyard (models/map/arenas/pictures.py): ledges, cracks and stones of 5 to 60 studs with
-- their light painted in, because a normal map does nothing in the shade. Until they're uploaded, these maps have the ones above.
local SHARP = {
	Cliff = { 0, 0 },
	Earth = { 0, 0 },
	Snow = { 0, 0 },
	Meadow = { 0, 0 },
}
-- Which of them a material shows there, and how many studs one covers. No two kinds of rock are alike in size, so their layers
-- don't line up.
local SHARPER = {
	Rock = { "Cliff", 240 },
	Slate = { "Cliff", 208 },
	Basalt = { "Cliff", 224 },
	Limestone = { "Cliff", 232 },
	Sand = { "Earth", 240 },
	Ground = { "Earth", 290 },
	Snow = { if KINDS[1].material == Enum.Material.Snow then "Snow" else "Earth", 260 },
	Grass = { "Meadow", 220 },
	LeafyGrass = { if KINDS[1].material == Enum.Material.LeafyGrass then "Meadow" else "Earth", 240 },
}
-- The yard's own dirt (models/map/arena_materials.luau): color, normal and roughness.
local DIRT = { 138594951876413, 116356885889742, 77770858762318 }
-- Rock lies in layers that wave a little: from the bottom up, how thick each is in studs. No two are as thick, and a quarter of a
-- cliff is orange or pale, or it's one red wall from its foot to its top.
local LAYERS = {
	{ 96, ROCK },
	{ 40, WARM },
	{ 26, DARK },
	{ 110, ROCK },
	{ 22, LIGHT },
	{ 62, WARM },
	{ 100, ROCK },
	{ 34, DARK },
	{ 28, WARM },
	{ 102, ROCK },
	{ 34, LIGHT },
	{ 30, ROCK },
}
if Map.caps then
	-- What grows on the ledges of these maps doesn't lie in their walls.
	for _, item in LAYERS do
		item[2] = if item[2] == LIGHT then WARM else item[2]
	end
end
-- The pale layers are at most this many studs thick.
local PALE = 34
-- Under this many cells of sand comes rock, or a cliff shows a stripe of sand all the way down. From far away Roblox draws the
-- ground from larger cells, and with only 3 of them the pale rock underneath showed as spots on the roads.
local SKIN = 8
-- Roblox draws the ground this many studs over the cells that are filled (measured in Studio on 2026-12-24).
local OVER = 2

-- A cell of the map is Map.step studs wide, so what is smaller than that is made here: rock breaks into blocks of these
-- widths, each slid out or in by up to so many studs, and into ledges this many studs high.
local BLOCKS = { { 170, 48 }, { 68, 18 } }
local LEDGE = 110
-- Rock that is thinner than twice this many cells is taken off, or it stands up as a needle.
local THIN = 5
-- A hollow under an overhang of at most this many cells is filled: no mech fits into it, and it showed as a black hole.
local HOLLOW = 12
-- How far a block looks for the ground near it, and how far from its middle it looks for the way the cliff faces, in studs.
local NEAR, SIDEWAYS = 36, 22

-- Cliffs aren't smooth curtains: hard layers stand out over the soft ones under them, with straight fronts that broke off along
-- cracks. For each turn of the layers (LAYERS): where a part of the wall starts and how far it stands out, in studs. The thin ones are
-- the dark, soft layers. `cap` is the pale top of the part under it and breaks at the same cracks.
local WALL = {
	{ at = 0, out = 6 },
	{ at = 136, out = -15 },
	{ at = 162, out = 13 },
	{ at = 272, out = 16, cap = true },
	{ at = 296, out = -5 },
	{ at = 456, out = -17 },
	{ at = 490, out = 9 },
	{ at = 616, out = 12, cap = true },
	{ at = 650, out = -6 },
}
-- The cracks cut the wall into pieces this wide, and those into chips. Each stands out by up to so many studs more or less than its
-- part of the wall, and a part starts up to so many studs higher or lower.
local PIECE, PIECE_OUT, CHIP, CHIP_OUT, SHIFT = 84, 13, 42, 7, 16
-- In four of ten pieces a part of the wall broke off flush, this far out, or one long lip runs around the whole cliff.
local FLUSH = 4
-- A chip breaks again along beds this high, into square blocks. Some of them stand out or back by this much.
local BED, BED_OUT = 38, 11
-- Where a block fell out, the cliff is this many studs further back. Every few pieces a gap goes from the top to the bottom.
local GONE, GAP = 20, 26
-- Nothing stands further back or out than this.
local BACK, OUT = -44, 40
-- What stands out does so at least this high over the foot of the cliff, so no mech gets stuck under it. Down there each chip has up to two
-- steps that stand out this far each, and blocks of RUBBLE studs that fell off lie against the cliff in places.
local FREE, STEP, PILE, RUBBLE = 80, 13, 26, 24
-- Down there a slope that is too steep to climb is a stair of whole beds, or it looks melted: filled up from CLIMB on, and cut back too
-- from STEPS on. A step is filled up to its top only where the slope behind it reaches that high within TREAD studs.
local CLIMB, STEPS, TREAD = 0.8, 1.1, 24
-- How many cells a cliff needs around it: for its slope, for its foot and for what stands out the furthest.
local REACH = 12

-- A footprint (FOOT in rocks.py, here 1.55 times as large): a heel, a short sole and three toes, each a line with round ends from
-- (ahead, aside) to (ahead, aside) and half its width, in studs. The side toe stands for both. It is this deep, and the earth around
-- it was pushed up this high in places.
local FOOT = {
	{ -13.3, 0, -11.8, 0, 6 },
	{ -4, 0, -4, 2.8, 4.2 },
	{ -3.7, 0, 10.2, 0, 4 },
	{ -3.7, 3.1, 5.6, 9.9, 3.6 },
}
local DEEP, RIM = 5, 1.8
-- The ground in a footprint is what lies under the sand, always darker than what is around it, or it looks like paint. One step
-- darker can't be seen from a lift: in the first pictures from Roblox nobody found a single footprint.
local PRESSED = {
	[1] = ROAD,
	[2] = PRINT,
	[ROAD] = PRINT,
	[RUT] = PRINT,
	[CRUST] = ROAD,
	[GRAVEL] = PRINT,
	[SHADE] = PRINT,
	-- Nothing darker than this is left: the print shows by its shape.
	[DARKEST] = DARKEST,
}
-- On a map with ground of its own, a road's color on loose ground is too close to it: players saw no footprint.
if Map.kinds then
	PRESSED[1] = PRINT
end
-- The earth in a rut is damp and dark, too. A rut is where a road lies this many studs deeper than what is so many studs around it.
-- The cells of the map are too large to hold it: from them, its edge would be a saw.
local SUNK, BESIDE = 1.7, 20
-- The prints of Map are looked up in squares of this many studs, by the footprints that reach into them.
local AREA = 128

local heights, kinds, rocks, edges, calms
local prints = {}
-- The way to the eight cells of the map around one.
local AROUND = { -Map.side - 1, -Map.side, -Map.side + 1, -1, 1, Map.side - 1, Map.side, Map.side + 1 }

-- The height and the kind of ground of every cell, row by row from the south.
local function readMap()
	if heights then
		return
	end
	local text = {}
	for i = 1, Map.parts do
		text[i] = require(script.Parent[`Data{i}`])
	end
	local packed = EncodingService:Base64Decode(buffer.fromstring(table.concat(text)))
	local raw = EncodingService:DecompressBuffer(packed, Enum.CompressionAlgorithm.Zstd)
	local count = Map.side * Map.side
	assert(buffer.len(raw) == count * 3, "The height map has the wrong size")
	heights, kinds = buffer.create(count * 4), buffer.create(count)
	local height = 0
	for i = 0, count - 1 do
		local step = buffer.readu8(raw, i) + buffer.readu8(raw, count + i) * 256
		height += if step % 2 == 0 then step / 2 else -(step + 1) / 2
		buffer.writef32(heights, i * 4, height / Map.unit)
	end
	buffer.copy(kinds, 0, raw, count * 2, count)
	-- What is calm is rock like any other for its shape. A block may stand out over the cells beside it, so they are calm, too.
	calms = buffer.create(count)
	local own = {}
	for i = 2 * Map.side + 2, count - 2 * Map.side - 3 do
		local kind = buffer.readu8(kinds, i) + 1
		if kind == CALM or kind == CALM_TOP then
			buffer.writeu8(kinds, i, ROCK - 1)
			for row = -2, 2 do
				buffer.fill(calms, i + row * Map.side - 2, 2, 5)
			end
			if kind == CALM then
				table.insert(own, i)
			end
		end
	end
	for _, i in own do
		buffer.writeu8(calms, i, 1)
	end
	-- 0 is no rock, and rock is worth more the more rock lies around it: 0.5, 0.75 and 1 for the first, second and third cell.
	rocks = buffer.create(count * 4)
	for i = 0, count - 1 do
		buffer.writef32(rocks, i * 4, if buffer.readu8(kinds, i) + 1 == ROCK then 0.5 else 0)
	end
	for _, least in { 0.5, 0.75 } do
		for i = Map.side + 1, count - Map.side - 2 do
			local isInside = buffer.readf32(rocks, i * 4) == least
			for _, step in if isInside then AROUND else {} do
				isInside = isInside and buffer.readf32(rocks, (i + step) * 4) >= least
			end
			if isInside then
				buffer.writef32(rocks, i * 4, least + 0.25)
			end
		end
	end
	for _, step in Map.prints or {} do
		for x = (step[1] - 26) // AREA, (step[1] + 26) // AREA do
			for z = (step[2] - 26) // AREA, (step[2] + 26) // AREA do
				local key = x * 1000 + z
				prints[key] = prints[key] or {}
				table.insert(prints[key], step)
			end
		end
	end
	-- Whether a cell or one beside it is of another kind.
	edges = buffer.create(count)
	for i = Map.side + 1, count - Map.side - 2 do
		local kind = buffer.readu8(kinds, i)
		for _, step in AROUND do
			if buffer.readu8(kinds, i + step) ~= kind then
				buffer.writeu8(edges, i, 1)
				break
			end
		end
	end
end

-- Where a cell of the terrain lies on the map along one axis: the cell of the map, and how much it and its two neighbors
-- count. These weights give a soft surface that never swings over a cliff's edge.
local function weights(cell)
	local at = (cell + 0.5) * CELL / Map.step - 0.5
	local near = math.round(at)
	local off = at - near
	return near, 0.5 * (0.5 - off) ^ 2, 0.75 - off * off, 0.5 * (0.5 + off) ^ 2
end

-- The height of the map at a place in studs from its corner.
local function sample(across, along)
	local last = Map.side - 1
	local i, i0, i1, i2 = weights(across / CELL - 0.5)
	local j, j0, j1, j2 = weights(along / CELL - 0.5)
	i, j = math.clamp(i, 1, last - 1), math.clamp(j, 1, last - 1)
	local a, b, c =
		((last - j + 1) * Map.side + i) * 4, ((last - j) * Map.side + i) * 4, ((last - j - 1) * Map.side + i) * 4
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

-- Which way the ground falls the most in a block of the rock, turned a little, and from 0 to 1 how much of a cliff it is, or false
-- where it's nearly level.
local ways = {}
local function wayOf(middleX, middleZ)
	local key = middleX * RADIUS * 4 + middleZ
	if ways[key] == nil then
		local most, wayX, wayZ = 0.5, 0, 0
		for _, step in { { 0, 0 }, { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } } do
			local x, z = middleX + step[1] * SIDEWAYS, middleZ + step[2] * SIDEWAYS
			local slopeX = (sample(x + 12, z) - sample(x - 12, z)) / 24
			local slopeZ = (sample(x, z + 12) - sample(x, z - 12)) / 24
			local slope = math.sqrt(slopeX * slopeX + slopeZ * slopeZ)
			if slope > most then
				most, wayX, wayZ = slope, slopeX / slope, slopeZ / slope
			end
		end
		local turned = math.noise(middleX / 82, middleZ / 82, 33.3) * 0.9
		ways[key] = most > 0.5
			and {
				wayX * math.cos(turned) - wayZ * math.sin(turned),
				wayX * math.sin(turned) + wayZ * math.cos(turned),
				math.clamp((most - 0.7) / 0.5, 0, 1),
			}
	end
	return ways[key]
end

-- Rock at a place: blocks that stand out or back, with flat sides and level tops. Tells its height and how much of a cliff it is.
local function broken(across, along)
	local u, v, lift = 0, 0, 0
	local atX, atZ = across, along
	local middleX, middleZ
	-- From the small blocks to the big ones. A small one lies in a big one as a whole, or the border of the big one cuts
	-- off thin slices, which stand up as needles.
	for index = #BLOCKS, 1, -1 do
		local wide, push = BLOCKS[index][1], BLOCKS[index][2]
		-- The borders of the blocks wander, or they show the grid.
		local x = math.floor(atX / wide + math.noise(atX / wide * 0.55, atZ / wide * 0.55, index * 3.3) * 0.6)
		local z = math.floor(atZ / wide + math.noise(atX / wide * 0.55, atZ / wide * 0.55, index * 5.7) * 0.6)
		atX, atZ = (x + 0.5) * wide, (z + 0.5) * wide
		middleX, middleZ = middleX or atX, middleZ or atZ
		u += math.clamp(math.noise(x * 0.83, z * 0.83, index * 7.1) * 2.4, -1, 1) * push
		v += math.clamp(math.noise(x * 0.83, z * 0.83, index * 9.7) * 2.4, -1, 1) * push
		lift += math.noise(x * 0.83, z * 0.83, index * 12.3) * 0.9 / index ^ 2
	end
	-- The side of a small block is flat: along it, the ground is the same as in its middle.
	local way = wayOf(middleX, middleZ)
	if way then
		local far = (across - middleX) * way[1] + (along - middleZ) * way[2]
		u, v = u + middleX + way[1] * far, v + middleZ + way[2] * far
	else
		u, v = u + across, v + along
	end
	local height = sample(u, v)
	local level = height / LEDGE + lift
	local whole = math.floor(level)
	local part = math.clamp((level - whole - 0.42) / 0.16, 0, 1)
	local stair = (whole + part - lift) * LEDGE
	-- A block never goes deeper than the ground near it, or a low ledge has holes that a small mech falls into.
	local least = math.min(
		sample(across - NEAR, along),
		sample(across + NEAR, along),
		sample(across, along - NEAR),
		sample(across, along + NEAR)
	)
	return math.max(height + (stair - height) * 0.85, least) + math.noise(across / 60, along / 60, 11.5) * 7,
		if way then way[3] else 0
end

-- Whether a place on a road lies in a rut.
local function isRut(across, along)
	local around = 0
	for turn = 0, 7 do
		local angle = turn * math.pi / 4
		around += sample(across + math.cos(angle) * BESIDE, along + math.sin(angle) * BESIDE) / 8
	end
	return around - sample(across, along) > SUNK + math.noise(across / 14, along / 14, 90.1) * 1.4
end

-- What a footprint does to the ground at a place: how many studs higher it is, and whether a foot stood there.
local function pressed(across, along)
	local x, z = across - RADIUS, along - RADIUS
	for _, step in prints[(x // AREA) * 1000 + z // AREA] or {} do
		local dx, dz = x - step[1], z - step[2]
		if dx * dx + dz * dz < 676 then
			local ahead, aside = math.cos(step[3]), math.sin(step[3])
			local u, v = dx * ahead + dz * aside, math.abs(dz * ahead - dx * aside)
			local out = math.huge
			for _, part in FOOT do
				local long, side = part[3] - part[1], part[4] - part[2]
				local share =
					math.clamp(((u - part[1]) * long + (v - part[2]) * side) / (long * long + side * side), 0, 1)
				local du, dv = u - part[1] - share * long, v - part[2] - share * side
				out = math.min(out, math.sqrt(du * du + dv * dv) - part[5])
			end
			if out < 9 then
				local rough = math.clamp(0.6 + math.noise(across / 9, along / 9, 80.3) * 1.6, 0, 1)
				return RIM * rough * math.exp(-((out - 4) / 2.6) ^ 2) - DEEP * math.clamp(0.5 - out / 4, 0, 1), out < 0
			end
		end
	end
	return 0, false
end

-- The kind of ground around the cell `at` of the map that counts most, from how much each row and column counts. So the edge of a
-- road is a smooth line, though the cells of the map are bigger than those of the terrain.
local function kindAt(at, r0, r1, r2, c0, c1, c2)
	local most, best = 0, 1
	for _, kind in SOFT do
		local sum = 0
		for row, share in { r0, r1, r2 } do
			-- The map counts its rows from the south and keeps the north first.
			local from = at + (2 - row) * Map.side
			sum += share * ((if buffer.readu8(kinds, from - 1) + 1 == kind then c0 else 0) + (if buffer.readu8(
					kinds,
					from
				)
						+ 1
					== kind
				then c1
				else 0) + (if buffer.readu8(kinds, from + 1) + 1 == kind then c2 else 0))
		end
		if sum > most then
			most, best = sum, kind
		end
	end
	return best
end

-- The kind of loose ground near a cell of the terrain that it takes for its own, or `kind` if there is a road or rock.
local function mixed(x, z, kind)
	local across, along = (x + 0.5) * CELL, (z + 0.5) * CELL
	local east = math.noise(x * 0.71, z * 0.71, 3.5) * MIX + math.noise(across / 60, along / 60, 1.5) * WIND
	local south = math.noise(x * 0.71, z * 0.71, 7.5) * MIX + math.noise(across / 60, along / 60, 5.5) * WIND
	local last = Map.side - 1
	if Map.smooth then
		local a, b = (across + east) / Map.step - 0.5, (along + south) / Map.step - 0.5
		local shares, near, most = {}, kind, 0
		for i = 0, 3 do
			for j = 0, 3 do
				local column, row = math.floor(a) - 1 + i, math.floor(b) - 1 + j
				local at = (last - math.clamp(row, 0, last)) * Map.side + math.clamp(column, 0, last)
				local name = buffer.readu8(kinds, at) + 1
				local share = math.max(2 - math.abs(column - a), 0) * math.max(2 - math.abs(row - b), 0)
				shares[name] = (shares[name] or 0) + share
				if shares[name] > most then
					near, most = name, shares[name]
				end
			end
		end
		return if LOOSE[near] then near else kind
	end
	local column = math.clamp((across + east) // Map.step, 0, last)
	local row = math.clamp((along + south) // Map.step, 0, last)
	local near = buffer.readu8(kinds, (last - row) * Map.side + column) + 1
	return if LOOSE[near] then near else kind
end

-- How far down the layers of the rock lie at a place. The large waves tilt them by up to 4 degrees or so, and the pieces of cliff wall
-- follow those (`layer_wave` in arena_places.py). The small ones are at most 5 studs high, or the two wouldn't meet.
local function waveAt(across, along)
	return math.noise(across / 1000, along / 1000, 0.5) * 140 + math.noise(across / 210, along / 210, 7.5) * 8
end

-- The ground of the cells x0 to x1 and z0 to z1 of the terrain: calls take(x, z, height, kind) for each. South is where Z
-- grows, and the map counts its rows from the south.
local function survey(x0, x1, z0, z1, take)
	local last = Map.side - 1
	local first = math.clamp(weights(z0) - 1, 0, last)
	local wide = x1 - x0 + 1
	local tall, bare = {}, {}
	local filled = first - 1
	local ups, lefts, mids, rights = table.create(wide), table.create(wide), table.create(wide), table.create(wide)
	for x = x0, x1 do
		ups[x - x0 + 1], lefts[x - x0 + 1], mids[x - x0 + 1], rights[x - x0 + 1] = weights(x)
	end
	for z = z0, z1 do
		local near, back, here, ahead = weights(z)
		-- Each row of the map is worked out once for all columns.
		for row = filled + 1, math.clamp(near + 1, first, last) do
			local base = (last - row) * Map.side
			local h, r = table.create(wide), table.create(wide)
			for i = 1, wide do
				local a = (base + math.clamp(ups[i] - 1, 0, last)) * 4
				local b = (base + math.clamp(ups[i], 0, last)) * 4
				local c = (base + math.clamp(ups[i] + 1, 0, last)) * 4
				h[i] = buffer.readf32(heights, a) * lefts[i]
					+ buffer.readf32(heights, b) * mids[i]
					+ buffer.readf32(heights, c) * rights[i]
				r[i] = buffer.readf32(rocks, a) * lefts[i]
					+ buffer.readf32(rocks, b) * mids[i]
					+ buffer.readf32(rocks, c) * rights[i]
			end
			tall[row], bare[row] = h, r
			filled = row
		end
		local r0, r1, r2 =
			math.clamp(near - 1, first, last), math.clamp(near, first, last), math.clamp(near + 1, first, last)
		for i = 1, wide do
			local x = x0 + i - 1
			local across, along = (x + 0.5) * CELL, (z + 0.5) * CELL
			local height = tall[r0][i] * back + tall[r1][i] * here + tall[r2][i] * ahead
			local rock = bare[r0][i] * back + bare[r1][i] * here + bare[r2][i] * ahead
			if rock > 0.02 then
				-- A cliff starts at once. Where the land is gentle, the rock gets more broken cell by cell, or the ground beside it
				-- ends in a ridge.
				local high, steep = broken(across, along)
				local gentle = math.clamp((rock - 0.2) / 0.7, 0, 1)
				height += (high - height) * (gentle + (math.min(rock * 3, 1) - gentle) * steep)
			end
			local kind = ROCK
			if rock <= 0.15 then
				local at = (last - r1) * Map.side + math.clamp(ups[i], 0, last)
				kind = if buffer.readu8(edges, at) == 1
					then kindAt(at, back, here, ahead, lefts[i], mids[i], rights[i])
					else buffer.readu8(kinds, at) + 1
				if LOOSE[kind] then
					kind = mixed(x, z, kind)
				end
				if kind == ROAD and isRut(across, along) then
					kind = PRINT
				end
				local up, isIn = pressed(across, along)
				height += up
				kind = isIn and PRESSED[kind] or kind
			end
			take(x, z, height, kind)
		end
	end
end

-- For each cell of a square of `wide` cells, the least (or with `most`, the greatest) value within THIN cells of it.
local function around(values, wide, most)
	local pick = if most then math.max else math.min
	for _, step in { 1, wide } do
		local across = if step == 1 then wide else 1
		local next = table.create(wide * wide, 0)
		for line = 0, wide - 1 do
			local first = line * across + 1
			for i = 0, wide - 1 do
				local best = values[first + i * step]
				for k = math.max(i - THIN, 0), math.min(i + THIN, wide - 1) do
					best = pick(best, values[first + k * step])
				end
				next[first + i * step] = best
			end
		end
		values = next
	end
	return values
end

-- Where the middle of an arena is: its attribute Middle, or else the middle of the yard.
local function middleOf(yard)
	local middle = yard.Arena:GetAttribute("Middle")
	return if typeof(middle) == "Vector3" then middle else yard:GetPivot().Position
end

-- The corner of the arena in the world. Terrain is a grid, so the arena has to stand on it.
local function corner(yard)
	assert(yard:GetPivot().Rotation:FuzzyEq(CFrame.identity, 1e-4), "The yard is turned, but terrain can't be")
	local at = middleOf(yard)
	for _, axis in { "X", "Y", "Z" } do
		assert(
			math.abs(at[axis] / CELL - math.round(at[axis] / CELL)) < 0.01,
			`The arena is off the terrain grid along {axis}`
		)
	end
	return at - Vector3.new(RADIUS, 0, RADIUS)
end

local function region(from, x, z, low, high)
	local start = from + Vector3.new(x * CELL, low, z * CELL)
	return Region3.new(start, start + Vector3.new(SQUARE * CELL, high - low, SQUARE * CELL))
end

-- Calls `work` for every square of the arena, with a pause now and then so Studio stays alive.
local function squares(work, most)
	local began, done = os.clock(), 0
	local started = began
	for x = 0, SIDE - SQUARE, SQUARE do
		for z = 0, SIDE - SQUARE, SQUARE do
			if done == most then
				print(`{done} squares in {os.clock() - began} seconds`)
				return
			end
			if work(x, z) then
				done += 1
			end
			if os.clock() - started > 0.1 then
				task.wait()
				started = os.clock()
			end
		end
	end
	print(`{done} squares in {os.clock() - began} seconds`)
end

local function isInside(x, z)
	local across, along = (x + 0.5) * CELL - RADIUS, (z + 0.5) * CELL - RADIUS
	return across * across + along * along < RADIUS * RADIUS
end

-- Whether a square is so near to a lift that its shaft needs solid ground.
local function isLift(x, z)
	local half = SQUARE * CELL / 2
	local across, along = x * CELL + half - RADIUS, z * CELL + half - RADIUS
	for _, at in Map.lifts do
		if math.max(math.abs(at.X - across), math.abs(at.Z - along)) < PAD_SIZE / 2 + half + CELL * 4 then
			return true
		end
	end
	return false
end

-- Whether there is rock in a square or so near to it that it reaches in.
local function isCliff(x, z)
	local last, per = Map.side - 1, CELL / Map.step
	local more = REACH + 2 * THIN
	local x0, x1 = math.floor((x - more) * per), math.ceil((x + SQUARE + more) * per)
	local z0, z1 = math.floor((z - more) * per), math.ceil((z + SQUARE + more) * per)
	for row = math.max(z0, 0), math.min(z1, last) do
		for column = math.max(x0, 0), math.min(x1, last) do
			if buffer.readf32(rocks, ((last - row) * Map.side + column) * 4) > 0.02 then
				return true
			end
		end
	end
	return false
end

-- Whether the rock at a cell of the terrain has no layers, and whether it has no pale top either.
local function isCalm(x, z)
	local last = Map.side - 1
	local column, row = math.clamp(weights(x), 0, last), math.clamp(weights(z), 0, last)
	local calm = buffer.readu8(calms, (last - row) * Map.side + column)
	return calm > 0, calm == 1
end

-- The kind of the rock at a height, for a column whose layers are lifted by `wave`.
local TURN = 0
for _, item in LAYERS do
	TURN += item[1]
end
local function layer(y, wave)
	local at = (y + wave) % TURN
	for _, item in LAYERS do
		at -= item[1]
		if at < 0 then
			return item[2]
		end
	end
	return ROCK
end

-- For one column of a cliff, a function that tells how full its cell at a height is and what it's made of, or nil where the
-- ground isn't steep. `spot` is its place in `all`, the heights of the cells around it, and `foot` the lowest ground nearby. Unless the
-- map says that it's rock (`isRock`), a smooth slope up to CLIMB stays what it is, or red spots lie on the sand like paint. One without
-- layers is `calm`.
local function cliff(all, wide, spot, foot, isRock, across, along, wave, calm)
	local far = 6
	local slopeX = (all[spot + far * wide] - all[spot - far * wide]) / (2 * far * CELL)
	local slopeZ = (all[spot + far] - all[spot - far]) / (2 * far * CELL)
	local slope = math.sqrt(slopeX * slopeX + slopeZ * slopeZ)
	if slope <= 0.5 then
		return nil
	end
	-- A low shelf is steep too, though the ground around it isn't: the steepest of three pieces of the way across.
	local nearX, nearZ = 0, 0
	for from = -6, 2, 4 do
		nearX = math.max(nearX, math.abs(all[spot + (from + 4) * wide] - all[spot + from * wide]) / (4 * CELL))
		nearZ = math.max(nearZ, math.abs(all[spot + from + 4] - all[spot + from]) / (4 * CELL))
	end
	local shelf = math.sqrt(nearX * nearX + nearZ * nearZ)
	local sharp = math.max(slope, shelf)
	-- Smooth sand keeps its color up to 45 degrees. Rock color on it looks painted.
	if not isRock and sharp < 1 then
		return nil
	end
	local steep = math.min(math.max((slope - 0.5) / 0.7, math.min((shelf - 1) / 0.6, 0.5)), 1)
	local u, v = across / PIECE, along / PIECE
	local x = math.floor(u + math.noise(u * 0.6, v * 0.6, 2.2) * 0.7) * 0.73 + 0.31
	local z = math.floor(v + math.noise(u * 0.6, v * 0.6, 8.4) * 0.7) * 0.73 + 0.17
	local chipU, chipV = across / CHIP, along / CHIP
	local chipX = math.floor(chipU + math.noise(chipU * 0.5, chipV * 0.5, 14.2) * 0.8) * 0.73 + 0.31
	local chipZ = math.floor(chipV + math.noise(chipU * 0.5, chipV * 0.5, 17.4) * 0.8) * 0.73 + 0.17
	local starts, outs = table.create(#WALL), table.create(#WALL)
	for index, part in WALL do
		local own = if part.cap then index - 1 else index
		starts[index] = part.at + math.noise(x, z, index * 2.9 + 38.4) * SHIFT
		outs[index] = (if math.noise(x, z, own * 2.3 + 78.3) > -0.06 then part.out else FLUSH)
			+ math.clamp(math.noise(x, z, own * 3.7 - 3.2) * 2.2, -1, 1) * PIECE_OUT
			+ math.clamp(math.noise(chipX, chipZ, own * 4.1 - 3.4) * 2.2, -1, 1) * CHIP_OUT
	end
	-- Pale rock runs along a third of a cliff and gets thinner toward its ends. Elsewhere its layer is as red as the rest.
	local bare = PALE * (1 - math.clamp(math.noise(across / 330, along / 330, 11.6) * 7, 0, 1))
	local first = math.clamp(18 + math.noise(chipX, chipZ, 40.3) * 60, 0, 40)
	local second = first + math.clamp(20 + math.noise(chipX, chipZ, 43.9) * 60, 0, 36)
	local rubbleX, rubbleZ = math.floor(across / RUBBLE) * 0.73 + 0.31, math.floor(along / RUBBLE) * 0.73 + 0.17
	local pile = math.clamp(math.noise(across / 230, along / 230, 60.7) * 4, 0, 1)
		* math.clamp(30 + math.noise(rubbleX, rubbleZ, 61.9) * 90, 0, 62)
	local lift, bedLift = math.noise(x, z, 30.1), math.noise(chipX, chipZ, 20.9) * 1.6
	local gap = if math.noise(x, z, 50.7) > 0.24 then GAP else 0
	local chipOut = math.clamp(math.noise(chipX, chipZ, 46.1) * 2.4, -1, 1) * 9
		+ math.clamp(math.noise(rubbleX, rubbleZ, 52.3) * 2.4, -1, 1) * 7
	-- The wind blew the color of the ground onto the foot.
	local dust = 6 + 5 * math.noise(across / 47, along / 47, 70.3)
	-- The way out of the cliff, in cells.
	local outX, outZ = slopeX / slope / CELL, slopeZ / slope / CELL

	local band, gone
	local bed, step
	local function out(y)
		local level = y + wave
		local at, up = level % TURN, y - foot
		if at >= TURN + starts[1] then
			at -= TURN
		end
		local push = outs[#WALL]
		for index = #WALL, 1, -1 do
			if at >= starts[index] then
				push = outs[index]
				break
			end
		end
		if math.floor(level / BED + bedLift) ~= bed then
			bed = math.floor(level / BED + bedLift)
			local loose = math.noise(chipX, bed * 0.73 + 0.17, chipZ + 0.06)
			step = if loose > 0.2 then BED_OUT elseif loose < -0.2 then -BED_OUT else 0
		end
		push += step
		-- From one gap to the next it's the same block.
		if math.floor(level / 96 + lift) ~= band then
			band = math.floor(level / 96 + lift)
			gone = math.noise(x, band * 0.73 + 0.17, z + 0.06) > 0.34
		end
		push = if gap > 0 then -gap elseif gone then push - GONE else push
		local free = math.clamp((up - FREE) / 14, 0, 1)
		push = math.clamp(push, BACK, OUT) * free
		if free < 1 then
			-- A bed may stand out a little here too. What hangs over by less than two cells holds no mech.
			local low = chipOut + step * 0.7 + (if up < first then STEP else 0) + (if up < second then STEP else 0)
			push = math.max(push, low)
			push = math.max(push, if up < pile / 2 then PILE elseif up < pile then PILE / 2 else -math.huge)
		end
		return push * steep
	end
	local function heightAt(push)
		local a, b = outX * push, outZ * push
		local da, db = math.floor(a), math.floor(b)
		local base = spot + da * wide + db
		a, b = a - da, b - db
		return (all[base] * (1 - b) + all[base + 1] * b) * (1 - a)
			+ (all[base + wide] * (1 - b) + all[base + wide + 1] * b) * a
	end
	-- What is deeper in the cliff or higher in the air than anything can stand out or back is quick to tell.
	local least, most = math.huge, -math.huge
	for push = BACK, OUT + CELL, CELL do
		local height = heightAt(push)
		least, most = math.min(least, height), math.max(most, height)
	end
	local soft = CELL * math.max(slope, 1)
	least, most = least - OVER - soft - CELL, most + soft
	-- Where the slope is only just too steep, a step is only filled up. If the slope were cut as well, the step would stand in front of
	-- it as a thin wall.
	local soon, firm = math.clamp((sharp - CLIMB) / 0.2, 0, 1), math.clamp((sharp - STEPS) / 0.6, 0, 1)
	-- How full a cell is and what it's made of.
	return function(y)
		if y > most then
			return 0, ROCK
		elseif y < least then
			return 1, ROCK
		end
		local push = out(y)
		local look = layer(y, wave)
		if calm then
			-- No dust on it either: its foot is often a ledge, and that would glow as well.
			look = DARK
		elseif y - foot < dust then
			look = GRAVEL
		elseif look == LIGHT and layer(y - bare, wave) ~= LIGHT then
			look = ROCK
		end
		local over = heightAt(push) - OVER - y
		if soon > 0 and y > foot and y < foot + FREE then
			local top = (bed + 1 - bedLift) * BED - wave
			local middle = (math.max(top - BED, foot) + top) / 2
			local flat = over + y - middle
			if y > middle then
				flat = math.min(flat, heightAt(push + TREAD) - OVER - y)
			end
			local full = over + math.max(flat - over, 0) * soon
			over = full + (flat - full) * firm
		end
		return math.clamp(0.5 + over / soft, 0, 1), look
	end
end

-- Fills the low hollows in one column of a square, then tells how high it is filled from the ground, in cells, and what is filled
-- above that, as pairs of a first and a last cell. `fill` and `materials` are by height.
local function settle(fill, materials, column, layers)
	-- The lowest cells are always rock: where a cliff was cut back as deep as that, the whole column hung, was taken off, and left a
	-- hole that a mech falls through (The Caldera, 2026-12-26).
	for y = 1, 2 do
		if fill[y][column] < 1 then
			fill[y][column], materials[y][column] = 1, KINDS[DARK].material
		end
	end
	local ground, runs = 0, {}
	local last = 0
	for y = 1, layers do
		if fill[y][column] >= 0.4 then
			local gap = y - last - 1
			if last > 0 and gap > 0 and gap <= HOLLOW then
				for under = last + 1, y - 1 do
					fill[under][column], materials[under][column] = 1, materials[y][column]
				end
				gap = 0
			end
			if gap == 0 and #runs == 0 then
				ground = y
			elseif gap == 0 then
				runs[#runs][2] = y
			else
				table.insert(runs, { y, y })
			end
			last = y
		end
	end
	-- Only the ground itself ends softly. Higher up, a cell that is hardly filled shows as a crumb in the air.
	for y = ground + 2, layers do
		if fill[y][column] < 0.4 then
			fill[y][column], materials[y][column] = 0, Enum.Material.Air
		end
	end
	return ground, runs
end

-- Takes off what hangs in the air. `solid` holds for each column how high it is filled from below, in cells over FLOOR, and `hung`
-- lists what is filled above that: its column, its first and its last cell. A ledge touches the cliff through its neighbors.
local function clean(from, solid, hung)
	local columns = {}
	for _, run in hung do
		local spot = run.x * SIDE + run.z
		columns[spot] = columns[spot] or {}
		table.insert(columns[spot], run)
	end
	local held = {}
	local sides = { SIDE, -SIDE, 1, -1 }
	for _, run in hung do
		for _, step in sides do
			local spot = run.x * SIDE + run.z + step
			if spot >= 0 and spot < SIDE * SIDE and buffer.readu16(solid, spot * 2) >= run.first then
				run.isHeld = true
				table.insert(held, run)
				break
			end
		end
	end
	while #held > 0 do
		local run = table.remove(held)
		for _, step in sides do
			for _, other in columns[run.x * SIDE + run.z + step] or {} do
				if not other.isHeld and other.first <= run.last and other.last >= run.first then
					other.isHeld = true
					table.insert(held, other)
				end
			end
		end
	end
	local count = 0
	for _, run in hung do
		if not run.isHeld then
			count += 1
			local tall = run.last - run.first + 1
			local start = from + Vector3.new(run.x * CELL, FLOOR + (run.first - 1) * CELL, run.z * CELL)
			local materials, fill = {}, {}
			for y = 1, tall do
				materials[y], fill[y] = { Enum.Material.Air }, { 0 }
			end
			workspace.Terrain:WriteVoxels(
				Region3.new(start, start + Vector3.new(CELL, tall * CELL, CELL)),
				CELL,
				{ materials },
				{ fill }
			)
		end
	end
	print(`{count} of {#hung} hanging columns taken off`)
end

-- Takes off threads, thin plates and crumbs of rock in the columns `cuts` of a square: cells that at most two of their six neighbors
-- touch, and those with air on two opposite sides.
local function trim(fill, materials, cuts, layers)
	-- What the first round leaves of a thread goes in the second.
	for _ = 1, 2 do
		local loose = {}
		for _, cut in cuts do
			local a, b = cut[1], cut[2]
			if a > 1 and a < SQUARE and b > 1 and b < SQUARE then
				local own, west, east = fill[a], fill[a - 1], fill[a + 1]
				for y = 2, layers - 1 do
					if own[y][b] >= 0.4 then
						local down, up = own[y - 1][b] >= 0.4, own[y + 1][b] >= 0.4
						local north, south = own[y][b - 1] >= 0.4, own[y][b + 1] >= 0.4
						local left, right = west[y][b] >= 0.4, east[y][b] >= 0.4
						local count = (if down then 1 else 0)
							+ (if up then 1 else 0)
							+ (if north then 1 else 0)
							+ (if south then 1 else 0)
							+ (if left then 1 else 0)
							+ (if right then 1 else 0)
						if count <= 2 or not (down or up) or not (north or south) or not (left or right) then
							table.insert(loose, { a, y, b })
						end
					end
				end
			end
		end
		for _, cell in loose do
			fill[cell[1]][cell[2]][cell[3]] = 0
			materials[cell[1]][cell[2]][cell[3]] = Enum.Material.Air
		end
	end
end

local function textures()
	-- The stone that a quarry sawed. Only pieces of the wrecks use it (wrecks.luau), so it stays plain limestone until its
	-- picture is uploaded.
	if PICTURES.Stone[1] ~= 0 then
		local stone = MaterialService:FindFirstChild("ArenaStone") or Instance.new("MaterialVariant")
		stone.Name, stone.BaseMaterial, stone.StudsPerTile = "ArenaStone", Enum.Material.Limestone, 60
		stone.ColorMap = `rbxassetid://{PICTURES.Stone[1]}`
		stone.NormalMap = `rbxassetid://{PICTURES.Stone[2]}`
		stone.Parent = MaterialService
	end
	for _, material in { Enum.Material.Snow, Enum.Material.LeafyGrass } do
		if not SHOWS[material.Name] then
			MaterialService:SetBaseMaterialOverride(material, "")
		end
	end
	-- What only another map has, such as ice, keeps Roblox's own look.
	for name, shows in SHOWS do
		local material = (Enum.Material :: any)[name]
		local variant = MaterialService:FindFirstChild(`YardTerrain{name}`)
		if not variant then
			variant = Instance.new("MaterialVariant")
			variant.Name = `YardTerrain{name}`
			variant.BaseMaterial = material
			variant.Parent = MaterialService
		end
		local color, normal = PICTURES[shows][1], PICTURES[shows][2]
		if color == 0 then
			color, normal = DIRT[1], DIRT[2]
		end
		-- The layers of the rock stay level only if its picture isn't turned from tile to tile.
		variant.MaterialPattern = if shows == "Rock" and color ~= DIRT[1]
			then Enum.MaterialPattern.Regular
			else Enum.MaterialPattern.Organic
		variant.AlphaMode = Enum.AlphaMode.Opaque
		variant.ColorMap = `rbxassetid://{color}`
		variant.NormalMap = `rbxassetid://{normal}`
		variant.RoughnessMap = `rbxassetid://{DIRT[3]}`
		variant.StudsPerTile = STUDS[name]
		MaterialService:SetBaseMaterialOverride(material, variant.Name)
	end
	for name, look in if Map.kinds then SHARPER else {} do
		local picture = SHARP[look[1]]
		if picture[1] == 0 then
			continue
		end
		local material = (Enum.Material :: any)[name]
		local variant = MaterialService:FindFirstChild(`YardTerrain{name}`)
		if not variant then
			variant = Instance.new("MaterialVariant")
			variant.Name, variant.BaseMaterial, variant.Parent = `YardTerrain{name}`, material, MaterialService
		end
		-- Layers stay level only if the picture isn't turned from tile to tile.
		variant.MaterialPattern = if look[1] == "Cliff"
			then Enum.MaterialPattern.Regular
			else Enum.MaterialPattern.Organic
		variant.ColorMap, variant.NormalMap = `rbxassetid://{picture[1]}`, `rbxassetid://{picture[2]}`
		variant.RoughnessMap = `rbxassetid://{DIRT[3]}`
		variant.StudsPerTile = look[2]
		MaterialService:SetBaseMaterialOverride(material, variant.Name)
	end
end

-- The pictures that only one map has, after textures(): Map.pictures has for each material the IDs of its color and its normal map, and how
-- many studs they cover.
local function own()
	for name, look in Map.pictures or {} do
		local material = (Enum.Material :: any)[name]
		local variant = MaterialService:FindFirstChild(`YardTerrain{name}`)
		if not variant then
			variant = Instance.new("MaterialVariant")
			variant.Name, variant.BaseMaterial = `YardTerrain{name}`, material
			variant.Parent = MaterialService
		end
		-- Layers stay level only if the picture isn't turned from tile to tile.
		variant.MaterialPattern = if look.level then Enum.MaterialPattern.Regular else Enum.MaterialPattern.Organic
		variant.AlphaMode = Enum.AlphaMode.Opaque
		variant.ColorMap, variant.NormalMap = `rbxassetid://{look.color}`, `rbxassetid://{look.normal}`
		variant.RoughnessMap = `rbxassetid://{DIRT[3]}`
		variant.StudsPerTile = look.studs
		MaterialService:SetBaseMaterialOverride(material, variant.Name)
	end
end

-- A lift and the shaft under it.
local function lifts(yard)
	local list = {}
	for _, lift in yard.SpawnPoints:GetChildren() do
		local platform = lift:FindFirstChild("Platform")
		local shaft
		for _, item in yard.Arena.Shafts:GetChildren() do
			local gap = item:GetBoundingBox().Position - platform.Position
			if Vector3.new(gap.X, 0, gap.Z).Magnitude < 20 then
				shaft = item
			end
		end
		table.insert(
			list,
			{ lift = lift, shaft = shaft, top = platform.Position + Vector3.new(0, platform.Size.Y / 2, 0) }
		)
	end
	table.sort(list, function(a, b)
		return a.lift.Name < b.lift.Name
	end)
	return list
end

local function moveLift(item, to)
	local move = to - item.top
	item.lift:PivotTo(item.lift:GetPivot() + move)
	if item.shaft then
		item.shaft:PivotTo(item.shaft:GetPivot() + move)
	end
end

function Ground.write(yard, most)
	readMap()
	local terrain = workspace.Terrain
	local from = corner(yard)
	for _, kind in KINDS do
		terrain:SetMaterialColor(kind.material, kind.color)
	end
	textures()
	own()
	local solid, hung = buffer.create(SIDE * SIDE * 2), {}
	squares(function(x, z)
		local low, high, inside = math.huge, -math.huge, 0
		local tops, looks, cuts = {}, {}, {}
		-- More on each side: the thin rock is found with the ground around it, and rock has to reach down to the ground of
		-- the square beside this one.
		local more = if isCliff(x, z) then REACH + 2 * THIN else 2
		local wide = SQUARE + 2 * more
		local all = table.create(wide * wide, 0)
		survey(x - more, x + SQUARE + more - 1, z - more, z + SQUARE + more - 1, function(cx, cz, height, look)
			local a, b = cx - x, cz - z
			all[(a + more) * wide + b + more + 1] = height
			if a >= 0 and a < SQUARE and b >= 0 and b < SQUARE and isInside(cx, cz) then
				looks[a * SQUARE + b] = look
				inside += 1
			end
		end)
		local foot
		if more > 2 then
			all = around(around(all, wide, false), wide, true)
			foot = around(around(all, wide, false), wide, false)
		end
		-- What stands out of a cliff can reach over the ground of this square.
		local reach = if foot then REACH else 2
		for a = -reach, SQUARE + reach - 1 do
			for b = -reach, SQUARE + reach - 1 do
				local height = all[(a + more) * wide + b + more + 1]
				low, high = math.min(low, height), math.max(high, height)
				if a >= 0 and b >= 0 and b < SQUARE and looks[a * SQUARE + b] then
					tops[a * SQUARE + b] = height
				end
			end
		end
		if inside == 0 then
			return false
		end
		local whole = inside == SQUARE * SQUARE
		local bottom = math.floor(low / CELL) * CELL - SHELL
		local top = math.ceil(high / CELL) * CELL + CELL
		if whole then
			local under = if isLift(x, z) then KINDS[ROCK].material else Enum.Material.Air
			terrain:FillRegion(region(from, x, z, FLOOR, bottom), CELL, under)
			terrain:FillRegion(region(from, x, z, top, SKY), CELL, Enum.Material.Air)
		end
		local place = region(from, x, z, bottom, top)
		local layers = (top - bottom) / CELL
		local materials, fill
		if whole then
			materials, fill = table.create(SQUARE), table.create(SQUARE)
			for a = 1, SQUARE do
				materials[a], fill[a] = table.create(layers), table.create(layers)
				for y = 1, layers do
					materials[a][y], fill[a][y] = table.create(SQUARE), table.create(SQUARE)
				end
			end
		else
			-- A square on the edge keeps what is outside the arena.
			materials, fill = terrain:ReadVoxels(place, CELL)
		end
		for spot, height in tops do
			local a, b = spot // SQUARE + 1, spot % SQUARE + 1
			local cells = (height - bottom - OVER) / CELL
			local full, look = math.floor(cells), looks[spot]
			-- What is steeper than a mech can climb is rock, whatever the map says.
			local here = (a - 1 + more) * wide + b + more
			-- The edge of a wheel track is a step too, but only a cliff turns a road into rock.
			local most = CELL * (if ROADS[look] then 3 else 1.2)
			local steep = 0
			for _, step in { 1, -1, wide, -wide } do
				steep = math.max(steep, math.abs(all[here + step] - height))
			end
			if steep > most then
				look = ROCK
			end
			-- The sun bleached what lies flat on top of a cliff, but not the lowest steps at its foot, or they look patched.
			local over = if foot then height - foot[here] else 0
			local isStep = over > 20 and over < 80
			local calm, isBare = isCalm(x + a - 1, z + b - 1)
			local isPale = look == ROCK and steep < CELL * 0.35 and not isStep and not isBare
			-- The heather of Old Fairground and the moss of The Crevasse lie as one cloak on wide tops, never as spots on ledges and in cracks.
			if isPale and (Map.id == "Fairground" or Map.id == "Crevasse") then
				for _, step in { 6, -6, 6 * wide, -6 * wide, 3, -3, 3 * wide, -3 * wide } do
					isPale = isPale and math.abs(all[here + step] - height) < CELL * 1.5
				end
			end
			local pale = if isPale then full - 1 else math.huge
			local last = cells - full
			local skin = if look == ROCK then math.huge else full + 1 - SKIN
			local across, along = (x + a) * CELL, (z + b) * CELL
			local wave = waveAt(across, along)
			local cut = foot and cliff(all, wide, here, foot[here], look == ROCK, across, along, wave, calm)
			local column, under = (x + a - 1) * SIDE + z + b - 1, (bottom - FLOOR) / CELL
			if cut then
				table.insert(cuts, { a, b })
				for y = 1, layers do
					local share, kind = cut(bottom + (y - 0.5) * CELL)
					fill[a][y][b] = share
					materials[a][y][b] = if share == 0
						then Enum.Material.Air
						else KINDS[if y > pale then LIGHT else kind].material
				end
				continue
			end
			buffer.writeu16(solid, column * 2, under + full + (if last >= 0.4 then 1 else 0))
			for y = 1, layers do
				local share = if y <= full then 1 elseif y == full + 1 then last else 0
				fill[a][y][b] = share
				materials[a][y][b] = if share == 0
					then Enum.Material.Air
					elseif y > pale then KINDS[LIGHT].material
					elseif y > skin then KINDS[look].material
					else KINDS[if calm then DARK else layer(bottom + y * CELL, wave)].material
			end
		end
		trim(fill, materials, cuts, layers)
		-- What hangs is found in what is left after that: what was cut off a thread stayed in the air as a stone.
		for _, cut in cuts do
			local a, b = cut[1], cut[2]
			local ground, runs = settle(fill[a], materials[a], b, layers)
			local column, under = (x + a - 1) * SIDE + z + b - 1, (bottom - FLOOR) / CELL
			buffer.writeu16(solid, column * 2, under + ground)
			for _, run in runs do
				table.insert(
					hung,
					{ x = x + a - 1, z = z + b - 1, first = under + run[1], last = under + run[2], isHeld = false }
				)
			end
		end
		terrain:WriteVoxels(place, CELL, materials, fill)
		return true
	end, most)
	clean(from, solid, hung)
end

-- Compares the ground with the map at random places a mech can drive over, and prints how far off it is.
function Ground.compare(yard, count)
	readMap()
	local from = corner(yard)
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Include
	rays.FilterDescendantsInstances = { workspace.Terrain }
	local random = Random.new(1)
	local errors, sum = {}, 0
	while #errors < count do
		local x, z = random:NextInteger(20, SIDE - 21), random:NextInteger(20, SIDE - 21)
		local across, along = (x + 0.5) * CELL, (z + 0.5) * CELL
		if (across - RADIUS) ^ 2 + (along - RADIUS) ^ 2 < (RADIUS - 40) ^ 2 then
			survey(x, x, z, z, function(_, _, height, look)
				if look == ROCK then
					return
				end
				local start, down = from + Vector3.new(across, SKY, along), Vector3.yAxis * (FLOOR - SKY)
				local hit = workspace:Raycast(start, down, rays)
				if not hit then -- the squares that were written last take a moment until a ray can hit them
					task.wait(1)
					hit = workspace:Raycast(start, down, rays)
				end
				local off = if hit then hit.Position.Y - from.Y - height else math.huge
				if not hit then
					print(`no ground at {across - RADIUS}, {along - RADIUS}, where the map is {height} high`)
				end
				table.insert(errors, math.abs(off))
				sum += off
			end)
		end
	end
	table.sort(errors)
	print(
		string.format(
			"ground against the map at %d places: %.2f on average, half within %.2f, 95 of 100 within %.2f, worst %.2f",
			count,
			sum / count,
			errors[count // 2],
			errors[math.floor(count * 0.95)],
			errors[count]
		)
	)
	return errors
end

local function mark(name, size, at, parent)
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.Position = at
	part.Anchored = true
	part.Transparency = 1
	part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, false
	part.Parent = parent
	return part
end

local function clearMarks(yard)
	local arena = yard.Arena
	for _, pad in CollectionService:GetTagged("LiftPad") do
		if pad:IsDescendantOf(arena) then
			pad:Destroy()
		end
	end
	for _, name in { "ModuleSlots", "LiftPads" } do
		local folder = arena:FindFirstChild(name)
		if folder then
			folder:Destroy()
		end
	end
end

function Ground.marks(yard)
	clearMarks(yard)
	local middle = middleOf(yard)
	local pads, slots = Instance.new("Folder"), Instance.new("Folder")
	pads.Name, slots.Name = "LiftPads", "ModuleSlots"
	for index, at in Map.lifts do
		local pad = mark("LiftPad", Vector3.new(PAD_SIZE, 1, PAD_SIZE), middle + at, pads)
		if Map.faces then
			-- From the east to the left, and a lift looks along -Z, which is north.
			pad.CFrame *= CFrame.Angles(0, math.rad(Map.faces[index] - 90), 0)
			pad:SetAttribute("Faces", true)
		end
		pad:AddTag("LiftPad")
	end
	for index, at in Map.sites do
		local slot = mark(string.format("Slot%02d", index), Vector3.one * SITE_SIZE, middle + at, slots)
		slot.CFrame *= CFrame.Angles(0, math.rad(if Map.turns then Map.turns[index] else 0), 0)
	end
	-- The game takes the lifts off the map when it starts, and lays a cover where each one stood. On its pad that cover
	-- is under the ground.
	for index, item in lifts(yard) do
		moveLift(item, middle + Map.lifts[index])
	end
	pads.Parent, slots.Parent = yard.Arena, yard.Arena
	-- The loading screen shows the name and the picture that belong to this id (src/shared/Maps.luau).
	yard.Arena:SetAttribute("Map", Map.id or "Mechyard")
end

-- Water is metal without any gloss, which keeps its color from all sides. Plain Metal turned pure white from the air, where it
-- mirrored the sun. The picture for both maps is white all over (Glow in src/shared/FxImages.luau).
local WHITE = "rbxassetid://79931591872664"
local function dull(tile)
	local variant = MaterialService:FindFirstChild("ArenaPool")
	if not variant then
		variant = Instance.new("MaterialVariant")
		variant.Name, variant.BaseMaterial = "ArenaPool", Enum.Material.Metal
		variant.RoughnessMap, variant.MetalnessMap = WHITE, WHITE
		variant.Parent = MaterialService
	end
	tile.MaterialVariant = variant.Name
end

-- Acid and lava glow through the gaps between the plates of their crust (models/map/arenas/pool_crust.py). The picture goes on from
-- one tile to the next, so on each it starts where the grid of the whole arena does.
local function crust(tile, at, hot)
	local look = Map.pool.crust
	local plates = Instance.new("Texture")
	plates.Name, plates.Face = "Crust", Enum.NormalId.Top
	plates.Texture = `rbxassetid://{PICTURES.Pool[1]}`
	plates.Color3 = look.color
	-- Over the hotter lava it is thin.
	plates.Transparency = if hot then look.clear + 0.35 else look.clear
	plates.StudsPerTileU, plates.StudsPerTileV = look.wide, look.wide
	plates.OffsetStudsU = (tile.Size.X / 2 - at.X) % look.wide
	plates.OffsetStudsV = (tile.Size.Z / 2 - at.Z) % look.wide
	plates.Parent = tile
end

-- A geyser of acid: a jet that falls back, darker toward its foot, drops that fly further out, and steam that the wind takes away. Seen
-- from 3,500 studs away in a trial in Studio on 2026-12-26. With light of its own (LightEmission) it burned out to white. A narrow
-- mouth throws lower than a wide one.
local function geyser(at, wide, folder)
	local force = math.clamp(wide / 110, 0.6, 1)
	local jet = {
		{
			Color = ColorSequence.new(Color3.fromRGB(84, 136, 34), Color3.fromRGB(142, 170, 92)),
			Size = { 0.35, 0.7, 1.3 },
			Transparency = { 0.05, 0.35, 1 },
			Speed = NumberRange.new(225 * force, 270 * force),
			Acceleration = Vector3.new(0, -52, 0),
			Lifetime = NumberRange.new(4.6, 6.4),
			SpreadAngle = Vector2.new(4, 4),
			Rate = 40,
		},
		{
			Color = ColorSequence.new(Color3.fromRGB(104, 160, 40)),
			Size = { 0.12, 0.1, 0.06 },
			Transparency = { 0, 0, 0.4 },
			Speed = NumberRange.new(170 * force, 260 * force),
			Acceleration = Vector3.new(0, -85, 0),
			Lifetime = NumberRange.new(4, 5.5),
			SpreadAngle = Vector2.new(13, 13),
			Rate = 40,
		},
		{
			Color = ColorSequence.new(Color3.fromRGB(170, 182, 158)),
			Size = { 0.6, 1.3, 2.2 },
			Transparency = { 0.7, 0.82, 1 },
			Speed = NumberRange.new(80, 110),
			Acceleration = Vector3.new(9, 0, 3),
			Lifetime = NumberRange.new(5, 7),
			SpreadAngle = Vector2.new(8, 8),
			Rate = 5,
		},
	}
	local mouth = mark("Geyser", Vector3.new(wide * 0.4, 1, wide * 0.4), at, folder)
	for _, look in jet do
		local emitter = Instance.new("ParticleEmitter")
		emitter.Texture = "rbxasset://textures/particles/smoke_main.dds"
		emitter.EmissionDirection = Enum.NormalId.Top
		emitter.LightEmission, emitter.LightInfluence = 0, 1
		emitter.Rotation, emitter.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-30, 30)
		for name, value in look do
			if type(value) == "table" then
				-- From birth over the middle of its life to its end. Sizes are shares of the mouth's width.
				local times = if name == "Size" then wide else 1
				emitter[name] = NumberSequence.new({
					NumberSequenceKeypoint.new(0, value[1] * times),
					NumberSequenceKeypoint.new(0.5, value[2] * times),
					NumberSequenceKeypoint.new(1, value[3] * times),
				})
			else
				emitter[name] = value
			end
		end
		emitter.Parent = mouth
	end
end

-- The surface of the pools: flat tiles at one height, hidden by the ground wherever that is higher. Mechs wade through them and
-- shots pass, so they change nothing in a fight.
function Ground.pools(yard)
	local arena = yard.Arena
	local old = arena:FindFirstChild("Pools")
	if old then
		old:Destroy()
	end
	if not Map.pool then
		return
	end
	local folder = Instance.new("Folder")
	folder.Name = "Pools"
	local middle = middleOf(yard)
	-- Lava and acid have tiles of their own, at the height of each pool: x, height, z, width, depth, 1 for the hotter color and how
	-- far it is turned. The turned ones are the bright line along a shore, which has no crust.
	if Map.pool.tiles then
		for _, tileAt in Map.pool.tiles do
			local at, hot = Vector3.new(tileAt[1], tileAt[2], tileAt[3]), tileAt[6] == 1
			local tile = mark("Pool", Vector3.new(tileAt[4], 1, tileAt[5]), middle + at, folder)
			tile.Material, tile.Transparency = Map.pool.material, 0
			tile.Color = if hot then Map.pool.hot else Map.pool.color
			if hot and tileAt[7] then
				tile.CFrame *= CFrame.Angles(0, math.rad(tileAt[7]), 0)
			else
				crust(tile, at, hot)
			end
		end
		for _, mouth in Map.pool.geysers or {} do
			local x, y, z, wide = table.unpack(mouth)
			geyser(middle + Vector3.new(x, y, z), wide, folder)
		end
		folder.Parent = arena
		return
	end
	readMap()
	local last = Map.side - 1
	local across = math.floor(POOL / Map.step)
	for row = 0, last, across do
		for column = 0, last, across do
			local wet = false
			for i = row, math.min(row + across - 1, last) do
				for j = column, math.min(column + across - 1, last) do
					wet = wet or buffer.readu8(kinds, i * Map.side + j) + 1 == SECOND
				end
			end
			if wet then
				local wide = across * Map.step
				local at = Vector3.new(
					(column * Map.step + wide / 2) - RADIUS,
					Map.pool.height,
					RADIUS - (row * Map.step + wide / 2)
				)
				local tile = mark("Pool", Vector3.new(wide, 1, wide), middle + at, folder)
				-- Never Glass: up close it lets the ground through, and from the next tile on it's a mirror of the sky.
				tile.Material, tile.Color, tile.Transparency = Map.pool.material, Map.pool.color, 0
				dull(tile)
				-- The ripples of the sand's picture are the waves.
				local waves = Instance.new("Texture")
				waves.Face = Enum.NormalId.Top
				waves.Texture = `rbxassetid://{PICTURES.Sand[1]}`
				waves.StudsPerTileU, waves.StudsPerTileV = POOL / 4, POOL / 4
				waves.Color3 = Map.pool.color:Lerp(Color3.new(1, 1, 1), 0.12)
				waves.Transparency = 0.45
				waves.Parent = tile
			end
		end
	end
	folder.Parent = arena
end

return Ground
