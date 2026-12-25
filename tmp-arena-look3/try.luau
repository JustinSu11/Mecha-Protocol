-- Runs the packed plugin on a stand-in of the place, outside of Studio: build, check, undo, build again and done, and the cases in
-- which it must not touch anything. Only writing and measuring the ground are left out, Studio does that.
-- lune run tmp-arena-place/try.luau <plugin.rbxmx>
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local task = require("@lune/task")
local Instance, CFrame, Vector3, Enum = roblox.Instance, roblox.CFrame, roblox.Vector3, roblox.Enum
local V = Vector3.new

-- What Lune's instances can't do by themselves.
local function parts(item)
	local found = if item:IsA("BasePart") then { item } else {}
	for _, part in item:GetDescendants() do
		if part:IsA("BasePart") then
			table.insert(found, part)
		end
	end
	return found
end
local function box(item)
	local low, high = V(1, 1, 1) * math.huge, V(1, 1, 1) * -math.huge
	for _, part in parts(item) do
		local f, s = part.CFrame, part.Size / 2
		local half = V(
			math.abs(f.RightVector.X) * s.X + math.abs(f.UpVector.X) * s.Y + math.abs(f.LookVector.X) * s.Z,
			math.abs(f.RightVector.Y) * s.X + math.abs(f.UpVector.Y) * s.Y + math.abs(f.LookVector.Y) * s.Z,
			math.abs(f.RightVector.Z) * s.X + math.abs(f.UpVector.Z) * s.Y + math.abs(f.LookVector.Z) * s.Z
		)
		low, high = low:Min(f.Position - half), high:Max(f.Position + half)
	end
	return CFrame.new((low + high) / 2), high - low
end
local function pivot(model)
	return if model.PrimaryPart then model.PrimaryPart.CFrame else (box(model))
end
-- Lune keeps the Position of a part apart from its CFrame, so the scripts read and write the CFrame here.
local function patched(source)
	for _, name in { "part", "mark" } do
		source =
			string.gsub(source, `(\n%s*){name}%.Position = ([^\n]+)`, `%1{name}.CFrame = {name}.CFrame.Rotation + (%2)`)
		source = string.gsub(
			source,
			`(\n%s*){name}%.Position %*= ([^\n]+)`,
			`%1{name}.CFrame = {name}.CFrame.Rotation + {name}.CFrame.Position * %2`
		)
	end
	for _, name in { "part", "platform", "slot" } do
		source = string.gsub(source, `%f[%w]{name}%.Position`, `{name}.CFrame.Position`)
	end
	-- A service is a table here, and nothing can be put into one.
	return (string.gsub(source, "%.Parent = MaterialService\n", ".Parent = MaterialService.Folder\n"))
end
roblox.implementMethod("Model", "GetPivot", pivot)
roblox.implementMethod("Model", "PivotTo", function(model, to)
	local by = to * pivot(model):Inverse()
	for _, part in parts(model) do
		part.CFrame = by * part.CFrame
	end
end)
roblox.implementMethod("Model", "GetBoundingBox", box)
roblox.implementMethod("Model", "GetExtentsSize", function(model)
	return (select(2, box(model)))
end)
local scales = {}
roblox.implementMethod("Model", "GetScale", function()
	return 1
end)
roblox.implementMethod("Model", "ScaleTo", function(model, scale)
	scales[model] = scale
	local from = pivot(model)
	for _, part in parts(model) do
		local offset = from:ToObjectSpace(part.CFrame)
		part.Size *= scale
		part.CFrame = from * (offset.Rotation + offset.Position * scale)
	end
end)

local plugin = roblox.deserializeModel(fs.readFile(process.args[1]))[1]
local function make(class: string, name: string, parent)
	local made = Instance.new(class)
	made.Name = name
	made.Parent = parent
	return made
end
local storage, replicated = make("Folder", "ServerStorage"), make("Folder", "ReplicatedStorage")
local root, materials = make("Folder", "Workspace"), make("Folder", "MaterialService")

local HERE = setmetatable({}, {
	__index = function(_, name)
		return assert(plugin:FindFirstChild(name), name)
	end,
})
local lines, listen = {}, nil
local environment
local loaded = {}
local function load(module)
	local name = module.Name
	if not loaded[name] then
		loaded[name] = luau.load(patched(module.Source), { debugName = name, environment = environment })()
	end
	return loaded[name]
end

-- The ground: the squares of the old one, and whether the new one is written.
local AWAY, SQUARE = 16200, 128
local old, isWritten, hill = {}, false, 0
local colors, overrides = {}, {}
local function key(x, z)
	return `{math.floor(x / SQUARE)} {math.floor(z / SQUARE)}`
end
local function oldGround()
	table.clear(old)
	for x = -3264, 3136, SQUARE do
		for z = -3264, 3136, SQUARE do
			old[key(x, z)] = true
		end
	end
end
local Map = nil
local function height(at)
	local x, z = at.X - AWAY, at.Z
	if x * x + z * z < 8000 * 8000 then
		if not isWritten then
			return nil
		end
		for _, list in { Map.lifts, Map.sites } do
			for _, spot in list do
				if math.max(math.abs(spot.X - x), math.abs(spot.Z - z)) < 200 then
					return spot.Y + (if list == Map.lifts and x > spot.X then hill else 0)
				end
			end
		end
		return 1
	end
	return if old[key(at.X, at.Z)] then 40 else nil
end
local Terrain = {
	SetMaterialColor = function(_, material, color)
		colors[material.Name] = color
	end,
	GetMaterialColor = function(_, material)
		return colors[material.Name]
	end,
	FillRegion = function(_, region)
		local from, to = region.CFrame.Position - region.Size / 2, region.CFrame.Position + region.Size / 2
		assert(from.Y == -824 and to.Y == 1608, "the wrong heights")
		if from.X > AWAY - 8001 then
			isWritten = false
			return
		end
		assert(region.Size.X == SQUARE and region.Size.Z == SQUARE, "not a square")
		old[key(from.X + 1, from.Z + 1)] = nil
	end,
	CopyRegion = function(_, region)
		local copy = Instance.new("Folder")
		copy:SetAttribute("Is", old[key(region.Min.X * 4 + 1, region.Min.Z * 4 + 1)] == true)
		return copy
	end,
	PasteRegion = function(_, copy, corner)
		assert(corner.Y * 4 == -824, "pasted at the wrong height")
		old[key(corner.X * 4 + 1, corner.Z * 4 + 1)] = if copy:GetAttribute("Is") then true else nil
	end,
}

-- Services are folders here, with the methods that a folder doesn't have.
local function service(folder, extra)
	return setmetatable(extra, {
		__index = function(_, name)
			local value = (folder :: any)[name]
			return if type(value) == "function"
				then function(_, ...)
					return value(folder, ...)
				end
				else value
		end,
	})
end
local ids, sizes, broken = nil, nil, {}
local Workspace = service(root, {
	Terrain = Terrain,
	GetAttributeChangedSignal = function()
		return {
			Connect = function(_, call)
				listen = call
			end,
		}
	end,
	Raycast = function(_, from)
		local tall = height(from)
		return if tall then { Position = V(from.X, tall, from.Z), Distance = from.Y - tall } else nil
	end,
	GetPartBoundsInBox = function(_, frame, size, params)
		local found = {}
		for _, item in root:GetDescendants() do
			if not item:IsA("BasePart") then
				continue
			end
			local gap, half = item.CFrame.Position - frame.Position, (item.Size + size) / 2
			if math.abs(gap.X) < half.X and math.abs(gap.Y) < half.Y and math.abs(gap.Z) < half.Z then
				local isSkipped = false
				for _, skip in params.FilterDescendantsInstances do
					isSkipped = isSkipped or (skip ~= Terrain and (item == skip or item:IsDescendantOf(skip)))
				end
				if not isSkipped then
					table.insert(found, item)
				end
			end
		end
		return found
	end,
})
local function byId(content)
	return assert(tonumber(string.match(content.Uri, "%d+$")), "no ID")
end
local names = {}
local services = {
	Workspace = Workspace,
	ServerStorage = storage,
	ReplicatedStorage = replicated,
	MaterialService = service(materials, {
		Folder = materials,
		GetBaseMaterialOverride = function(_, material)
			return overrides[material.Name] or ""
		end,
		SetBaseMaterialOverride = function(_, material, name)
			overrides[material.Name] = name
		end,
	}),
	RunService = {
		IsRunning = function()
			return false
		end,
	},
	HttpService = {
		JSONDecode = function(_, text)
			return serde.decode("json", text)
		end,
		JSONEncode = function(_, value)
			return serde.encode("json", value)
		end,
	},
	CollectionService = {
		GetTagged = function(_, tag)
			local found = {}
			for _, parent in { root, storage } do
				for _, item in parent:GetDescendants() do
					if item:HasTag(tag) then
						table.insert(found, item)
					end
				end
			end
			return found
		end,
	},
	AssetService = {
		CreateMeshPartAsync = function(_, content)
			local id = byId(content)
			assert(not broken[id], "no such mesh")
			local part = Instance.new("MeshPart")
			part.Size = V(table.unpack(sizes[assert(names[id], "an unknown ID")]))
			part.MeshId = `rbxassetid://{id}`
			return part
		end,
		-- As in Studio on 2026-12-25: it doesn't take uploaded pictures.
		CreateSurfaceAppearanceAsync = function()
			error("AssetService:CreateSurfaceAppearance: ColorMap value should be an EditableImage Content")
		end,
	},
	ContentProvider = {
		PreloadAsync = function(_, addresses, tell)
			for _, shown in addresses do
				assert(typeof(shown) == "Instance", "Studio answers Failure for a bare address")
				local address = shown.Image
				local id = tonumber(string.match(address, "^rbxassetid://(%d+)$"))
				assert(names[id], "an unknown picture")
				tell(address, if broken[id] then Enum.AssetFetchStatus.Failure else Enum.AssetFetchStatus.Success)
			end
		end,
	},
	EncodingService = {},
}
environment = {
	game = {
		PlaceId = 125952188173765,
		GetService = function(_, name)
			return assert(services[name], name)
		end,
	},
	workspace = Workspace,
	Content = {
		fromAssetId = function(id, ...)
			assert(select("#", ...) == 0, "Invalid number of arguments.")
			return roblox.Content.fromUri(`rbxassetid://{id}`)
		end,
	},
	RaycastParams = {
		new = function()
			return {}
		end,
	},
	OverlapParams = {
		new = function()
			return {}
		end,
	},
	task = { wait = function() end, spawn = task.spawn, defer = task.defer },
	print = function(...)
		table.insert(lines, table.concat({ ... }, " "))
	end,
	script = { Parent = HERE },
	require = load,
}
for _, name in
	{
		"Instance",
		"CFrame",
		"Vector3",
		"Vector3int16",
		"Region3",
		"Region3int16",
		"ColorSequence",
		"NumberSequence",
		"NumberSequenceKeypoint",
		"Vector2",
		"Color3",
		"Enum",
		"UDim2",
	}
do
	environment[name] = roblox[name]
end
Map = load(plugin.Map)
local function all(name)
	local list = {}
	for index = 1, #plugin[name]:GetChildren() do
		list[index] = plugin[name][tostring(index)].Value
	end
	return table.concat(list)
end
ids, sizes = serde.decode("json", all("ids")), serde.decode("json", fs.readFile(process.args[2]))
for name, id in ids do
	names[id] = name
end
local offBy = 0.2
local ground = load(plugin.arena_ground)
ground.write = function(yard, most)
	assert(yard.Arena:GetAttribute("Middle") == V(AWAY, 0, 0) and not most, "the ground goes somewhere else")
	overrides.Salt, overrides.Rock, overrides.Limestone = "YardTerrainSalt", "YardTerrainRock", "YardTerrainLimestone"
	colors.Rock, colors.Limestone = roblox.Color3.new(0, 1, 0), roblox.Color3.new(0, 1, 0)
	materials.YardTerrainRock.StudsPerTile = 190
	make("MaterialVariant", "YardTerrainSalt", materials)
	make("MaterialVariant", "ArenaStone", materials)
	isWritten = true
end
ground.compare = function()
	return table.create(5000, offBy)
end

local function place()
	for _, folder in { root, storage, replicated, materials } do
		folder:ClearAllChildren()
	end
	oldGround()
	isWritten = false
	table.clear(overrides)
	for _, name in { "Sand", "Ground", "Mud", "Salt", "Rock", "Slate", "Basalt", "Limestone", "Asphalt" } do
		colors[name] = roblox.Color3.new(1, 0, 0)
	end
	overrides.Rock = "YardTerrainRock"
	make("MaterialVariant", "YardTerrainRock", materials).StudsPerTile = 40
	local yard = make("Model", "SoloYard", root)
	yard:SetAttribute("ArenaApothem", 3200)
	yard:SetAttribute("LiftDepth", 192)
	yard.PrimaryPart = make("Part", "YardOrigin", yard)
	yard.PrimaryPart.CFrame = CFrame.new()
	yard.PrimaryPart.Size = V(1, 1, 1)
	make("Model", "Foundations", yard)
	make("Part", "Wall", make("Model", "HangarRing", yard)).CFrame = CFrame.new(0, 100, 3300)
	make("Part", "Fence", make("Model", "Perimeter", yard)).CFrame = CFrame.new(0, 300, 3300)
	local arena = make("Model", "Arena", yard)
	for _, name in { "Cover", "Dressing", "Landmarks", "ModuleSlots" } do
		make("Part", name, make("Folder", name, arena)).CFrame = CFrame.new(300, 50, 200)
	end
	local pad = make("Part", "LiftPad", arena.Dressing)
	pad:AddTag("LiftPad")
	make("Part", "Hull", make("Model", "Slot01", make("Model", "Layout", arena))).CFrame = CFrame.new(-900, 90, 700)
	local shafts, points = make("Model", "Shafts", arena), make("Model", "SpawnPoints", yard)
	for index = 1, 32 do
		local two = string.format("%02d", index)
		local at = CFrame.Angles(0, index * math.pi / 16, 0) * CFrame.new(0, 0, 2690)
		at = CFrame.new(at.Position)
		local lift = make("Model", `Spawn{two}`, points)
		local platform = make("Part", "Platform", lift)
		platform.Size, platform.CFrame = V(152, 4, 152), at * CFrame.new(0, -3, 0)
		make("Frame", "Arrow", make("SurfaceGui", "DeckPaint", platform))
		local hatch = make("Part", "Hatch", lift)
		hatch.Size, hatch.CFrame = V(152, 2, 152), at * CFrame.new(0, -1, 0)
		local wall = make("Part", "Wall", make("Model", `Well{two}`, shafts))
		wall.Size, wall.CFrame = V(180, 192, 180), at * CFrame.new(0, -97, 0)
	end
	local modules = make("Model", "Modules", make("Folder", "ScrapyardKit", storage))
	make("Part", "Hull", make("Model", "HollowTower", modules))
	for _, item in root:GetDescendants() do
		if item:IsA("BasePart") then
			item.Anchored = true
		end
	end
	return yard
end

-- What a place holds: every name with its count, and where each lift is.
-- The game's file with the first arena in it.
local yard = place()
yard.Arena:SetAttribute("Middle", V(AWAY, 0, 0))
root:SetAttribute("ArenaTrial", true)
yard.Arena.Dressing:ClearAllChildren()
make("Folder", "LiftPads", yard.Arena)
for _, name in { "Rock", "Limestone" } do overrides[name] = "x" end
local made, tris = 0, 0
services.AssetService.CreateEditableMesh = function()
	local mesh, low, high = { count = 0 }, V(1, 1, 1) * math.huge, V(1, 1, 1) * -math.huge
	local n = 0
	function mesh:AddVertex(p) low, high = low:Min(p), high:Max(p); n += 1; return n end
	function mesh:AddNormal(p) assert(math.abs(p.Magnitude - 1) < 0.01, "a normal of the wrong length"); n += 1; return n end
	function mesh:AddUV(p) n += 1; return n end
	function mesh:AddTriangle(a, b, c) assert(a and b and c, "a corner is missing"); mesh.count += 1; return 1 end
	function mesh:SetFaceNormals(_, list) assert(#list == 3) end
	function mesh:SetFaceUVs(_, list) assert(#list == 3) end
	mesh.size = function() return high - low end
	return mesh
end
local byMesh = services.AssetService.CreateMeshPartAsync
services.AssetService.CreateMeshPartAsync = function(self, content, options)
	if type(content) == "table" then
		local part = Instance.new("MeshPart")
		part.Size = content.mesh.size()
		made += 1; tris += content.mesh.count
		return part
	end
	return byMesh(self, content)
end
environment.Content.fromObject = function(mesh) return { mesh = mesh } end
services.EncodingService.Base64Decode = function(_, b) return b end
services.EncodingService.DecompressBuffer = function() return buffer.fromstring(fs.readFile(process.args[3])) end
environment.buffer = buffer
environment.Enum = setmetatable({}, { __index = function(_, k) if k == "CompressionAlgorithm" then return { Zstd = 1 } end return Enum[k] end })
environment.settings = function() return { Rendering = {} } end
local lighting = make("Folder", "Lighting")
services.Lighting = setmetatable({}, { __index = function(_, k) if k == "GetChildren" or k == "FindFirstChild" then return function(_, ...) return (lighting :: any)[k](lighting, ...) end end return nil end })
services.Players, services.ServerScriptService = {}, make("Folder", "ServerScriptService")
services.UserInputService = { PreferredInput = 1 }
services.RunService.Heartbeat = { Connect = function() print("cover starts") end }
environment.game.PlaceId = 1
rawset(Workspace, "CurrentCamera", { ViewportSize = roblox.Vector2.new(1600, 900) })
local signals = { Connect = function() end }
services.CollectionService.GetInstanceAddedSignal = function() return signals end
services.CollectionService.GetInstanceRemovedSignal = function() return signals end
environment.task = { wait = function(s) if s == 0.1 then coroutine.yield() end end, spawn = task.spawn, defer = task.defer }
environment.Random = { new = function(seed)
	local n = seed
	return { NextNumber = function(_, a, b)
		n = (n * 16807 + 11) % 2147483647
		a, b = a or 0, b or 1
		return a + (b - a) * n / 2147483647
	end, NextInteger = function(self, a, b) return math.floor(self:NextNumber(a, b + 0.999)) end }
end }
local out = environment.print
environment.print = function(...) print("   ", ...) end
roblox.implementMethod("Folder", "WaitForChild", function(at, n) return assert(at:FindFirstChild(n), n) end)
luau.load(patched(plugin.Main.Source), { debugName = "Main", environment = environment })()
local function step(text)
	root:SetAttribute("ArenaLook", text)
	listen()
end
step("build")
print(made, "own meshes", tris, "triangles")
local arena = yard.Arena
for _, item in arena:GetChildren() do print(item.Name, #item:GetChildren()) end
print("lids", #arena.Dressing.LiftLids:GetChildren(), "templates", #replicated.GroundCover:GetChildren(), #replicated.SmallThings:GetChildren())
local count = 0
for _, item in arena.Landmarks:GetChildren() do if item.Name == "StadiumPylon" then count += 1 end end
print("pylons", count)
step("sky 2")
step("view near")
