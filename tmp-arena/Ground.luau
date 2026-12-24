--!nocheck
-- Writes the new arena's ground into the yard's terrain. The ground is a height map, packed in the Data modules beside
-- this one by export.py.
--
-- Run it in Studio, in a test copy first:
--   local ground = require(folder.Ground)
--   ground.keep(workspace.SoloYard)     copies today's ground to ServerStorage.BeforeNewArena
--   ground.write(workspace.SoloYard, 20) writes 20 squares of 128 studs and prints the seconds, to time it first
--   ground.write(workspace.SoloYard)    writes all 2,040 squares, with a pause every tenth of a second
--   ground.marks(workspace.SoloYard)    puts the lift pads and the wreck sites on it, and moves today's lifts there
--   ground.compare(workspace.SoloYard, 5000) prints how far the ground is off the map
--   ground.restore(workspace.SoloYard)  puts today's ground, pads and sites back
--
-- Only the arena inside the ring changes. The ground under the hangar stays as it is.
local CollectionService = game:GetService("CollectionService")
local EncodingService = game:GetService("EncodingService")
local MaterialService = game:GetService("MaterialService")
local ServerStorage = game:GetService("ServerStorage")

local Map = require(script.Parent.Map)

local Ground = {}

local CELL = 4
local RADIUS = 3200
-- The ground is solid down to FLOOR, and everything up to SKY is cleared: today's hills reach higher than flat ground.
-- The deepest place of the new arena is 180 studs down, and a lift for the biggest mech needs a shaft of 352.
local FLOOR, SKY = -376, 904
-- Cells along one side of the squares that are written at once.
local SQUARE = 32
local OLD = "BeforeNewArena"
local PAD_SIZE, SITE_SIZE = 360, 8

-- What each part of the ground is made of, in the order of export.py. The light of the bright skies makes every color
-- a good deal lighter, so these are darker than the ground in the pictures Justin saw.
local KINDS = {
	{ material = Enum.Material.Sand, color = Color3.fromRGB(130, 88, 58) },
	{ material = Enum.Material.Ground, color = Color3.fromRGB(106, 71, 50) },
	{ material = Enum.Material.Mud, color = Color3.fromRGB(84, 68, 56) },
	{ material = Enum.Material.Salt, color = Color3.fromRGB(66, 53, 44) },
	{ material = Enum.Material.Rock, color = Color3.fromRGB(121, 91, 67) },
	{ material = Enum.Material.Slate, color = Color3.fromRGB(100, 74, 54) },
	{ material = Enum.Material.Basalt, color = Color3.fromRGB(138, 106, 80) },
}
local ROCK, DARK, LIGHT = 5, 6, 7
-- The yard's own textures (models/map/arena_materials.luau) and how many studs one covers. The walls here are up to six
-- mechs high, so the rock is drawn at twice the size it had, and each layer at another one, or it repeats.
local STUDS = { Rock = 118, Slate = 92, Basalt = 104, Sand = 80, Ground = 64, Mud = 48, Salt = 56 }
local DIRT = { 138594951876413, 116356885889742, 77770858762318 }
-- Rock lies in layers that wave a little: from the bottom up, how thick each is in studs.
local LAYERS = { { 52, ROCK }, { 18, DARK }, { 40, ROCK }, { 16, LIGHT }, { 26, ROCK }, { 10, DARK } }
-- Under this many cells of sand comes rock, or a cliff shows a stripe of sand all the way down.
local SKIN = 3
-- Where the ground is measured on samples, far above everything.
local SAMPLES = 2400

local heights, kinds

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
end

-- The corner of the arena in the world. Terrain is a grid, so the yard has to stand on it.
local function corner(yard)
	local pivot = yard:GetPivot()
	assert(pivot.Rotation:FuzzyEq(CFrame.identity, 1e-4), "The yard is turned, but terrain can't be")
	local at = pivot.Position
	for _, axis in { "X", "Y", "Z" } do
		assert(math.abs(at[axis] / CELL - math.round(at[axis] / CELL)) < 0.01, `The yard is off the terrain grid along {axis}`)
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
	for x = 0, Map.side - SQUARE, SQUARE do
		for z = 0, Map.side - SQUARE, SQUARE do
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

-- How full the top cell has to be for ground at a certain height. Roblox draws the surface above the cells, and not in
-- a straight line, which would leave a ripple on every slope. So this writes samples into the sky and measures them.
function Ground.calibrate(yard)
	local terrain = workspace.Terrain
	local COUNT, WIDE = 64, 4
	local from = yard:GetPivot().Position + Vector3.new(-COUNT * WIDE * CELL / 2, SAMPLES, 0)
	local size = Vector3.new((COUNT + 1) * WIDE * CELL, 4 * CELL, WIDE * CELL)
	local place = Region3.new(from, from + size)
	local materials, fill = {}, {}
	for a = 1, (COUNT + 1) * WIDE do
		local share = (a - 1) // WIDE / COUNT
		materials[a], fill[a] = {}, {}
		for y, amount in { 1, 1, share, 0 } do
			materials[a][y] = table.create(WIDE, if amount > 0 then Enum.Material.Rock else Enum.Material.Air)
			fill[a][y] = table.create(WIDE, amount)
		end
	end
	terrain:WriteVoxels(place, CELL, materials, fill)
	task.wait(1)
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Include
	rays.FilterDescendantsInstances = { terrain }
	local tops, line = {}, {}
	for i = 0, COUNT do
		local at = from + Vector3.new((i + 0.5) * WIDE * CELL, 60, WIDE * CELL / 2)
		local hit = workspace:Raycast(at, Vector3.yAxis * -100, rays)
		assert(hit, "The samples didn't show up")
		tops[i] = hit.Position.Y - from.Y - CELL * 2
		table.insert(line, string.format("%.2f", tops[i]))
	end
	terrain:FillRegion(place, CELL, Enum.Material.Air)
	print("height over the cell, from empty to full:", table.concat(line, " "))
	-- Turn it around: how full for each 256th of the way from one cell to the next.
	local curve = { base = tops[0] }
	local i = 1
	for step = 0, 256 do
		local want = tops[0] + (tops[COUNT] - tops[0]) * step / 256
		while i < COUNT and tops[i] < want do
			i += 1
		end
		local low, high = tops[i - 1], math.max(tops[i], tops[i - 1] + 1e-4)
		curve[step] = math.clamp((i - 1 + math.clamp((want - low) / (high - low), 0, 1)) / COUNT, 0, 1)
	end
	return curve
end

-- The rock at a height, for a column whose layers are lifted by `wave`.
local function layer(y, wave)
	local thick = 0
	for _, item in LAYERS do
		thick += item[1]
	end
	local at = (y + wave) % thick
	for _, item in LAYERS do
		at -= item[1]
		if at < 0 then
			return KINDS[item[2]].material
		end
	end
	return KINDS[ROCK].material
end

local function textures(sizes)
	for name, studs in sizes do
		local variant = MaterialService:FindFirstChild(`YardTerrain{name}`)
		if not variant then
			variant = Instance.new("MaterialVariant")
			variant.Name = `YardTerrain{name}`
			variant.BaseMaterial = Enum.Material[name]
			variant.MaterialPattern = Enum.MaterialPattern.Organic
			variant.AlphaMode = Enum.AlphaMode.Opaque
			variant.ColorMap = `rbxassetid://{DIRT[1]}`
			variant.NormalMap = `rbxassetid://{DIRT[2]}`
			variant.RoughnessMap = `rbxassetid://{DIRT[3]}`
			variant.Parent = MaterialService
		end
		variant.StudsPerTile = studs
		MaterialService:SetBaseMaterialOverride(Enum.Material[name], variant.Name)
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
		table.insert(list, { lift = lift, shaft = shaft, top = platform.Position + Vector3.new(0, platform.Size.Y / 2, 0) })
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

function Ground.keep(yard)
	assert(not ServerStorage:FindFirstChild(OLD), `ServerStorage.{OLD} is already there`)
	local terrain = workspace.Terrain
	local from = corner(yard)
	local folder = Instance.new("Folder")
	folder.Name = OLD
	for index, kind in KINDS do
		folder:SetAttribute(`Color{index}`, terrain:GetMaterialColor(kind.material))
	end
	for name in STUDS do
		local variant = MaterialService:FindFirstChild(`YardTerrain{name}`)
		if variant then
			folder:SetAttribute(`Studs{name}`, variant.StudsPerTile)
		end
	end
	for _, item in lifts(yard) do
		folder:SetAttribute(`Lift{item.lift.Name}`, item.top)
	end
	squares(function(x, z)
		local low = (from + Vector3.new(x * CELL, FLOOR, z * CELL)) / CELL
		local first = Vector3int16.new(math.round(low.X), math.round(low.Y), math.round(low.Z))
		local last = first + Vector3int16.new(SQUARE, (SKY - FLOOR) / CELL, SQUARE)
		local copy = terrain:CopyRegion(Region3int16.new(first, last))
		copy.Name = "Ground"
		copy:SetAttribute("Corner", Vector3.new(first.X, first.Y, first.Z))
		copy.Parent = folder
		return true
	end)
	for _, name in { "ModuleSlots" } do
		local old = yard.Arena:FindFirstChild(name)
		if old then
			old:Clone().Parent = folder
		end
	end
	local pads = Instance.new("Folder")
	pads.Name = "Pads"
	for _, pad in CollectionService:GetTagged("LiftPad") do
		if pad:IsDescendantOf(yard.Arena) then
			pad:Clone().Parent = pads
		end
	end
	pads.Parent = folder
	folder.Parent = ServerStorage
end

function Ground.write(yard, most, given)
	assert(ServerStorage:FindFirstChild(OLD), "Run keep first")
	readMap()
	local terrain = workspace.Terrain
	local from = corner(yard)
	for _, kind in KINDS do
		terrain:SetMaterialColor(kind.material, kind.color)
	end
	textures(STUDS)
	local curve = given or Ground.calibrate(yard)
	squares(function(x, z)
		local low, high, inside = math.huge, -math.huge, 0
		local tops, looks = {}, {}
		-- Two cells more on each side: rock has to reach down to the ground of the square beside this one.
		for a = -2, SQUARE + 1 do
			for b = -2, SQUARE + 1 do
				if isInside(x + a, z + b) then
					-- The map counts its rows from the south, and south is where Z grows.
					local at = (Map.side - 1 - (z + b)) * Map.side + x + a
					local height = buffer.readf32(heights, at * 4)
					low, high = math.min(low, height), math.max(high, height)
					if a >= 0 and a < SQUARE and b >= 0 and b < SQUARE then
						local spot = a * SQUARE + b
						tops[spot], looks[spot] = height, buffer.readu8(kinds, at) + 1
						inside += 1
					end
				end
			end
		end
		if inside == 0 then
			return false
		end
		local whole = inside == SQUARE * SQUARE
		-- A square on the edge keeps what is outside the arena, so it is read first and written back whole.
		local bottom = if whole then math.floor(low / CELL) * CELL - CELL * 2 else FLOOR
		local top = if whole then math.ceil(high / CELL) * CELL + CELL else SKY
		if whole then
			terrain:FillRegion(region(from, x, z, FLOOR, bottom), CELL, KINDS[ROCK].material)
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
			materials, fill = terrain:ReadVoxels(place, CELL)
		end
		for spot, height in tops do
			local a, b = spot // SQUARE + 1, spot % SQUARE + 1
			local cells = (height - bottom - curve.base) / CELL
			local full, look = math.floor(cells), looks[spot]
			local last = curve[math.round((cells - full) * 256)]
			local skin = if look == ROCK then math.huge else full + 1 - SKIN
			local across, along = (x + a) * CELL, (z + b) * CELL
			local wave = math.noise(across / 300, along / 300, 0.5) * 60 + math.noise(across / 70, along / 70, 7.5) * 14
			for y = 1, layers do
				local share = if y <= full then 1 elseif y == full + 1 then last else 0
				fill[a][y][b] = share
				materials[a][y][b] = if share == 0
					then Enum.Material.Air
					elseif y > skin then KINDS[look].material
					else layer(bottom + y * CELL, wave)
			end
		end
		terrain:WriteVoxels(place, CELL, materials, fill)
		return true
	end, most)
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
		local x, z = random:NextInteger(0, Map.side - 1), random:NextInteger(0, Map.side - 1)
		local at = (Map.side - 1 - z) * Map.side + x
		local across, along = (x + 0.5) * CELL, (z + 0.5) * CELL
		if (across - RADIUS) ^ 2 + (along - RADIUS) ^ 2 < (RADIUS - 40) ^ 2 and buffer.readu8(kinds, at) + 1 ~= ROCK then
			local hit = workspace:Raycast(from + Vector3.new(across, SKY, along), Vector3.yAxis * (FLOOR - SKY), rays)
			local off = if hit then hit.Position.Y - from.Y - buffer.readf32(heights, at * 4) else math.huge
			table.insert(errors, math.abs(off))
			sum += off
		end
	end
	table.sort(errors)
	print(string.format("ground against the map at %d places: %.2f on average, half within %.2f, 95 of 100 within %.2f, worst %.2f",
		count, sum / count, errors[count // 2], errors[math.floor(count * 0.95)], errors[count]))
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
	local slots = arena:FindFirstChild("ModuleSlots")
	if slots then
		slots:Destroy()
	end
end

function Ground.marks(yard)
	assert(ServerStorage:FindFirstChild(OLD), "Run keep first")
	clearMarks(yard)
	local middle = yard:GetPivot().Position
	local pads, slots = Instance.new("Folder"), Instance.new("Folder")
	pads.Name, slots.Name = "LiftPads", "ModuleSlots"
	for _, at in Map.lifts do
		mark("LiftPad", Vector3.new(PAD_SIZE, 1, PAD_SIZE), middle + at, pads):AddTag("LiftPad")
	end
	for index, at in Map.sites do
		mark(string.format("Slot%02d", index), Vector3.one * SITE_SIZE, middle + at, slots)
	end
	-- The game takes the lifts off the map when it starts, and lays a cover where each one stood. On its pad that cover
	-- is under the ground.
	for index, item in lifts(yard) do
		moveLift(item, middle + Map.lifts[index])
	end
	pads.Parent, slots.Parent = yard.Arena, yard.Arena
end

function Ground.restore(yard)
	local folder = ServerStorage:FindFirstChild(OLD)
	assert(folder, `ServerStorage.{OLD} is missing`)
	local terrain = workspace.Terrain
	for index, kind in KINDS do
		terrain:SetMaterialColor(kind.material, folder:GetAttribute(`Color{index}`))
	end
	for name in STUDS do
		local before = folder:GetAttribute(`Studs{name}`)
		if before then
			textures({ [name] = before })
		end
	end
	for _, item in lifts(yard) do
		moveLift(item, folder:GetAttribute(`Lift{item.lift.Name}`))
	end
	for index, copy in folder:GetChildren() do
		if copy:IsA("TerrainRegion") then
			local at = copy:GetAttribute("Corner")
			terrain:PasteRegion(copy, Vector3int16.new(at.X, at.Y, at.Z), true)
			if index % 50 == 0 then
				task.wait()
			end
		end
	end
	clearMarks(yard)
	local new = yard.Arena:FindFirstChild("LiftPads")
	if new then
		new:Destroy()
	end
	local slots = folder:FindFirstChild("ModuleSlots")
	if slots then
		slots:Clone().Parent = yard.Arena
	end
	local pads = folder.Pads:Clone()
	pads.Name = "LiftPads"
	pads.Parent = yard.Arena
end

return Ground
