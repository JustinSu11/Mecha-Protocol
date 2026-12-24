--!nocheck
-- Writes the new arena's ground into the yard's terrain. The ground is a height map, packed in the Data modules beside
-- this one by export.py.
--
-- Run it in Studio, in a test copy first:
--   local ground = require(folder.Ground)
--   ground.keep(workspace.SoloYard)     copies today's ground to ServerStorage.BeforeNewArena
--   ground.write(workspace.SoloYard, 20) writes 20 squares of 128 studs and prints the seconds, to time it first
--   ground.write(workspace.SoloYard)    writes all 2,040 squares, with a pause every tenth of a second
--   ground.marks(workspace.SoloYard)    puts the lift pads and the wreck sites on it
--   ground.restore(workspace.SoloYard)  puts today's ground, pads and sites back
--
-- Only the arena inside the ring changes. The ground under the hangar stays as it is.
local CollectionService = game:GetService("CollectionService")
local EncodingService = game:GetService("EncodingService")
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

-- What each part of the ground is made of, in the order of export.py. The colors are those of the pictures Justin saw,
-- none lighter than about 170 of 255, or they go pale under the bright skies.
local KINDS = {
	{ material = Enum.Material.Sand, color = Color3.fromRGB(189, 131, 78) },
	{ material = Enum.Material.Ground, color = Color3.fromRGB(166, 120, 78) },
	{ material = Enum.Material.Sandstone, color = Color3.fromRGB(196, 143, 90) },
	{ material = Enum.Material.Pavement, color = Color3.fromRGB(134, 113, 92) },
	{ material = Enum.Material.Rock, color = Color3.fromRGB(104, 94, 86) },
}
local ROCK = 5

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

function Ground.keep(yard)
	assert(not ServerStorage:FindFirstChild(OLD), `ServerStorage.{OLD} is already there`)
	local terrain = workspace.Terrain
	local from = corner(yard)
	local folder = Instance.new("Folder")
	folder.Name = OLD
	for index, kind in KINDS do
		folder:SetAttribute(`Color{index}`, terrain:GetMaterialColor(kind.material))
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

function Ground.write(yard, most)
	assert(ServerStorage:FindFirstChild(OLD), "Run keep first")
	readMap()
	local terrain = workspace.Terrain
	local from = corner(yard)
	for _, kind in KINDS do
		terrain:SetMaterialColor(kind.material, kind.color)
	end
	squares(function(x, z)
		local low, high, inside = math.huge, -math.huge, 0
		local tops, looks = {}, {}
		for a = 0, SQUARE - 1 do
			for b = 0, SQUARE - 1 do
				if isInside(x + a, z + b) then
					-- The map counts its rows from the south, and south is where Z grows.
					local at = (Map.side - 1 - (z + b)) * Map.side + x + a
					local height = buffer.readf32(heights, at * 4)
					local spot = a * SQUARE + b
					tops[spot], looks[spot] = height, buffer.readu8(kinds, at) + 1
					low, high = math.min(low, height), math.max(high, height)
					inside += 1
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
			local look = KINDS[looks[spot]].material
			for y = 1, layers do
				local share = math.clamp((height - bottom) / CELL - (y - 1), 0, 1)
				fill[a][y][b] = share
				materials[a][y][b] = if share > 0 then look else Enum.Material.Air
			end
		end
		terrain:WriteVoxels(place, CELL, materials, fill)
		return true
	end, most)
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
	pads.Parent, slots.Parent = yard.Arena, yard.Arena
end

function Ground.restore(yard)
	local folder = ServerStorage:FindFirstChild(OLD)
	assert(folder, `ServerStorage.{OLD} is missing`)
	local terrain = workspace.Terrain
	for index, kind in KINDS do
		terrain:SetMaterialColor(kind.material, folder:GetAttribute(`Color{index}`))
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
