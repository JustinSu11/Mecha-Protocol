-- Runs the packed plugin on a stand-in of the place, outside of Studio: a build, and the cases in which it must not touch anything. Only
-- writing the ground is left out, Studio does that.
-- From the top folder of the repo: lune run tmp-dry-dock/try.luau <plugin.rbxmx>
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local task = require("@lune/task")
local Instance, CFrame, Vector3 = roblox.Instance, roblox.CFrame, roblox.Vector3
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
	source = string.gsub(source, "%.Parent = MaterialService\n", ".Parent = MaterialService.Folder\n") source = string.gsub(source, "%.Parent = Lighting", ".Parent = Lighting.Folder") source = string.gsub(source, "%.Parent = workspace\n", ".Parent = workspace.Folder\n") source = string.gsub(source, "%.Parent = Workspace%.Terrain", ".Parent = Workspace.Folder")
	for _, name in { "part", "mark" } do
		source =
			string.gsub(source, `(\n%s*){name}%.Position = ([^\n]+)`, `%1{name}.CFrame = {name}.CFrame.Rotation + (%2)`)
		source = string.gsub(
			source,
			`(\n%s*){name}%.Position %*= ([^\n]+)`,
			`%1{name}.CFrame = {name}.CFrame.Rotation + {name}.CFrame.Position * %2`
		)
	end
	for _, name in { "part", "platform", "slot", "original", "pad", "one", "lid" } do
		source = string.gsub(source, `%f[%w]{name}%.Position`, `{name}.CFrame.Position`)
	end
	return source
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
local map = "dry_dock"
local function make(class: string, name: string, parent)
	local made = Instance.new(class)
	made.Name = name
	made.Parent = parent
	return made
end
local storage, replicated = make("Folder", "ServerStorage"), make("Folder", "ReplicatedStorage")
local root, materials = make("Folder", "Workspace"), make("Folder", "MaterialService")


local HERE = plugin
local lines, listen = {}, nil
local overrides = {}
local environment
local loaded, asked = {}, {}
local function load(module)
	local name = module.Name
	if not loaded[name] then
		loaded[name] = luau.load(patched(module.Source), { debugName = name, environment = environment })()
	end
	return loaded[name]
end
local AWAY = 16200
local Terrain = setmetatable({ SetMaterialColor = function(_, m, c) assert(m and c) end, FindFirstChildOfClass = function() return nil end }, {})
local isWritten = false
local Map
local function height(at)
	if not isWritten then
		return nil
	end
	for _, all in { Map.lifts, Map.sites } do
		for _, spot in all do
			if math.abs(at.X - AWAY - spot.X) < 10 and math.abs(at.Z - spot.Z) < 10 then
				return spot.Y
			end
		end
	end
	return 1
end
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
	Terrain = Terrain, Folder = root,
	GetAttributeChangedSignal = function()
		return {
			Connect = function(_, call)
				listen = call
			end,
		}
	end,
	Raycast = function(_, from)
		local tall = height(from)
		-- A ray that starts in the ground doesn't hit it.
		return if tall and from.Y >= tall then { Position = V(from.X, tall, from.Z), Distance = from.Y - tall, Normal = V(0, 1, 0), Material = roblox.Enum.Material.Sand } else nil
	end,
	GetPartBoundsInRadius = function() return {} end,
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
local heartbeat
local services = {
	Workspace = Workspace,
	ServerStorage = storage,
	ReplicatedStorage = replicated,
	MaterialService = service(materials, { Folder = materials,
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
		Heartbeat = { Connect = function(_, call) heartbeat = call end },
		PreRender = { Connect = function(_, call) heartbeat = call end },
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
		GetInstanceAddedSignal = function() return { Connect = function() end } end,
		GetInstanceRemovedSignal = function() return { Connect = function() end } end,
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
			local part = Instance.new("MeshPart")
			if type(content) == "table" then
				-- One that was built in memory: its size from its own corners.
				local low, high = V(1, 1, 1) * math.huge, V(1, 1, 1) * -math.huge
				for _, at in content.points do
					low, high = low:Min(at), high:Max(at)
				end
				assert((low + high).Magnitude < 0.02, "a mesh isn't around its middle")
				part.Size = high - low
				return part
			end
			local id = byId(content)
			assert(not broken[id], "no such mesh")
			assert(names[id], "an unknown ID "..id) part.Size = if sizes[names[id]] then V(table.unpack(sizes[names[id]])) else V(4, 4, 4) asked[names[id]] = true
			part.MeshId = `rbxassetid://{id}`
			return part
		end,
		CreateEditableImage = function(_, about)
			assert(about.Size.X == 1024)
			return { WritePixelsBuffer = function(_, _, size, data) assert(buffer.len(data) == size.X * size.Y * 4) end }
		end,
		CreateEditableMesh = function()
			local it = { points = {}, faces = 0 }
			function it:AddVertex(at) table.insert(self.points, at) return #self.points end
			function it:AddNormal(way) assert(math.abs(way.Magnitude - 1) < 0.01, "a normal of zero") return 1 end
			function it:AddUV(at) assert(at.X == at.X) return 1 end
			function it:AddTriangle(a, b, c) assert(a ~= b and b ~= c and self.points[a] and self.points[b] and self.points[c]) self.faces += 1 return self.faces end
			function it:SetFaceNormals() end
			function it:SetFaceUVs() end
			return it
		end,
		CreateSurfaceAppearanceAsync = function(_, maps)
			for _, content in maps do
				assert(names[byId(content)], "an unknown picture") asked[names[byId(content)]] = true
			end
			return Instance.new("SurfaceAppearance")
		end,
	},
	EncodingService = {
		Base64Decode = function(_, data)
			local LETTERS, code = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/", {}
			for i = 1, 64 do code[string.byte(LETTERS, i)] = i - 1 end
			local text = buffer.tostring(data)
			local clean = string.gsub(text, "=", "")
			local made, at, bits, have = buffer.create(#clean * 3 // 4), 0, 0, 0
			for i = 1, #clean do
				bits, have = bits * 64 + code[string.byte(clean, i)], have + 6
				if have >= 8 then
					have -= 8
					buffer.writeu8(made, at, bits // 2 ^ have)
					bits, at = bits % 2 ^ have, at + 1
				end
			end
			return made
		end,
		DecompressBuffer = function(_, data)
			local out = serde.decompress("zstd", buffer.tostring(data))
			return buffer.fromstring(out)
		end,
	},
	ContentProvider = { PreloadAsync = function(_, list, call)
		for _, label in list do
			local id = tonumber(string.match(label.Image, "%d+$"))
			assert(names[id], "an unknown picture") asked[names[id]] = true
			call(label.Image, if broken[id] then roblox.Enum.AssetFetchStatus.Failure else roblox.Enum.AssetFetchStatus.Success)
		end
	end },
	UserInputService = { PreferredInput = 1 },
	Lighting = (function() local f = make("Folder", "Lighting") return service(f, { Folder = f, GetSunDirection = function() return V(0.7, 0.7, 0.1).Unit end }) end)(),
	ServerScriptService = { Server = { MechAssembly = "MechAssembly", BotBuilds = "BotBuilds" } },
}
environment = {
	game = {
		PlaceId = 0,
		GetService = function(_, name)
			return assert(services[name], name)
		end,
	},
	workspace = Workspace,
	Content = {
		fromObject = function(object) return if object.WritePixelsBuffer then roblox.Content.fromUri('rbxassetid://1') else object end,
		fromAssetId = function(id)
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
	task = { wait = function(t) if map == "shared" and t then coroutine.yield() end end, spawn = task.spawn, defer = task.defer },
	print = function(...)
		table.insert(lines, table.concat({ ... }, " "))
	end,
	script = { Parent = HERE }, os = os,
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
		"Vector2",
		"Color3",
		"Enum",
		"UDim2",
		"ColorSequence", "NumberRange", "NumberSequence", "NumberSequenceKeypoint",
	}
do
	environment[name] = roblox[name]
end

environment.Random = { new = function(seed)
	local state = seed % 2147483647
	local r = {}
	function r:NextNumber(a, b) state = (state * 48271 + 11) % 2147483647 return (a or 0) + ((b or 1) - (a or 0)) * state / 2147483647 end
	function r:NextInteger(a, b) return math.floor(self:NextNumber(a, b + 1)) end
	return r
end }
roblox.implementMethod("Folder", "WaitForChild", function(at, n) return assert(at:FindFirstChild(n), n) end)
local gone = {}
Map = load(plugin.Map)
local function text(name)
	local all = {}
	for i = 1, #plugin[name]:GetChildren() do all[i] = plugin[name][tostring(i)].Value end
	return serde.decode("json", table.concat(all))
end
local list = text("list")
sizes = text("sizes")
for name, id in text("ids") do names[id] = name end
-- the place as the first arena leaves it: big lifts beside the hangar
local yard = make("Model", "SoloYard", root)
yard.PrimaryPart = make("Part", "YardOrigin", yard)
yard.PrimaryPart.CFrame = CFrame.new()
local arena = make("Model", "Arena", yard)
arena:SetAttribute("Middle", V(AWAY, 0, 0)) arena:SetAttribute("Map", "Mechyard")
for _, name in { "LiftPads", "ModuleSlots" } do make("Part", "LiftPad", make("Folder", name, arena)):AddTag("LiftPad") end
local shafts, points = make("Model", "Shafts", arena), make("Model", "SpawnPoints", yard)
for index = 1, 32 do
	local two = string.format("%02d", index)
	local at = CFrame.new(AWAY + index * 450 - 7000, 37, 4000)
	local lift = make("Model", `Spawn{two}`, points)
	local platform = make("Part", "Platform", lift)
	platform.Size, platform.CFrame = V(304, 8, 304), at * CFrame.new(0, -4, 0)
	local hatch = make("Part", "Hatch", lift)
	hatch.Size, hatch.CFrame = V(304, 4, 304), at * CFrame.new(0, -2, 0)
	local wall = make("Part", "Wall", make("Model", `Well{two}`, shafts))
	wall.Size, wall.CFrame = V(360, 384, 360), at * CFrame.new(0, -194, 0)
end
local kit = make("Folder", "ScrapyardKit", storage)
make("Folder", "Modules", kit)
make("Folder", "SmallThings", replicated)

local ground = load(plugin.arena_ground)
ground.write = function(y, most) assert(y == yard and not most) isWritten = true end
ground.compare = function() print("compare") end
-- What ground.write would do for the pictures.
local write = ground.write
ground.write = function(...)
	write(...)
	for name, look in Map.pictures do
		local variant = materials:FindFirstChild(`YardTerrain{name}`) or make("MaterialVariant", `YardTerrain{name}`, materials)
		variant.ColorMap = `rbxassetid://{look.color}`
	end
end
make("Folder", "Landmarks", arena)
make("Folder", "Layout", arena)
make("Folder", "Trails", kit)
local camera = { ViewportSize = roblox.Vector2.new(1600, 900) }
getmetatable(Workspace).__index = (function(old) return function(t, name) if name == "CurrentCamera" then return camera end return old(t, name) end end)(getmetatable(Workspace).__index)
luau.load(patched(plugin.Main.Source), { debugName = "Main", environment = environment })()
local function run(step)
	root:SetAttribute("MechaDryDock", step)
	listen()
	return lines[#lines]
end
local before = #root:GetDescendants()
-- It has to wait for the word that this is a copy, and never works in the shared place.
run("build")
assert(root:GetAttribute("MechaDryDock") == "build" and #lines == 1, "it runs in a file that isn't marked as a copy")
root:SetAttribute("MechaArenaCopy", true)
environment.game.PlaceId = 125952188173765
run("build")
assert(root:GetAttribute("MechaDryDock") == "build" and #lines == 1, "it runs in the shared place")
environment.game.PlaceId = 0
local ids = text("ids")
for _, name in { "dry_dock.BakedBoulder1", "dry_dock.GroundSandColor", "DryPowerPlant_red" } do
	broken[ids[name]] = true
	local last = run("build")
	assert(string.find(last, "WRONG") and string.find(last, "nothing was changed") and string.find(last, name, 1, true), last)
	broken[ids[name]] = nil
end
local kept = sizes["dry_dock.BakedBoulder2"]
sizes["dry_dock.BakedBoulder2"] = { 1, 2, 3 }
assert(string.find(run("build"), "BakedBoulder2 is"), "a mesh of another size passes")
sizes["dry_dock.BakedBoulder2"] = kept
assert(#root:GetDescendants() == before, "a build that stops changes the place")
table.clear(lines)
local last = run("build")
print(table.concat(lines, "\n"))
assert(string.find(last, "DRYDOCK OK"), "the build is wrong")
-- What the check has to find.
for what, spoil in
	{
		["a place is gone"] = function() kit.Modules:GetChildren()[1]:Destroy() end,
		["the old name"] = function() arena:SetAttribute("Map", "Mechyard") end,
		["another picture"] = function() materials.YardTerrainSand.ColorMap = "rbxassetid://5" end,
	}
do
	spoil()
	assert(string.find(run("check"), "WRONG"), what .. " isn't found")
	local again = run("build")
	assert(string.find(again, "OK"), `a second build after {what}: {again}`)
end
for _, parent in { root, storage } do
	for _, item in parent:GetDescendants() do
		if item:IsA("SpecialMesh") and item.MeshId ~= "" then
			local name = names[tonumber(string.match(item.MeshId, "%d+$"))]
			assert(name, "an unknown far mesh " .. item.MeshId)
			asked[name] = true
		end
	end
end
for name in load(plugin.views).views do
	local seen = run("view " .. name)
	assert(string.find(seen, "OK"), seen)
end
assert(string.find(run("view nothing"), "WRONG"), "an unknown view passes")
local unused = {}
for _, name in names do
	if not asked[name] then
		table.insert(unused, name)
	end
end
assert(#unused == 0, "never asked for: " .. table.concat(unused, " "))
print("OK", #arena.Landmarks:GetChildren(), "landmarks,", #kit.Modules:GetChildren(), "places")
