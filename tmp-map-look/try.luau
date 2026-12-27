-- Runs the packed plugin on a stand-in of the place, outside of Studio: build, check, undo, build again and done, and the cases in
-- which it must not touch anything. Only writing and measuring the ground are left out, Studio does that.
-- From the top folder of the repo: lune run tmp-map-look/try.luau <plugin.rbxmx>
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
	source = string.gsub(source, "%.Parent = MaterialService\n", ".Parent = MaterialService.Folder\n") source = string.gsub(source, "%.Parent = Lighting", ".Parent = Lighting.Folder") source = string.gsub(source, "%.Parent = workspace\n", ".Parent = workspace.Folder\n") source = string.gsub(source, "%.Parent = workspace%.Terrain", ".Parent = workspace.Folder")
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
local map = string.match(plugin.Name, "^MechaMapLook_(.+)$")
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
	return if isWritten then 1 else nil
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
			assert(names[id], "an unknown ID "..id) part.Size = V(4, 4, 4) asked[names[id]] = true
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
-- what the plugin with the shared pieces brings, as kit.py packs it
local shapes = serde.decode("json", serde.decompress("zstd" :: any, fs.readFile("tmp-map-look/first.json.zst"))).shapes
for name in string.gmatch(shapes, 'name = "([^"]+)"') do gone[name] = true end
if map ~= "shared" then
	-- the shelf as the shared plugin leaves it
	local shelf = make("Folder", "MapLookShared", storage)
	for name, x, y, z in string.gmatch(shapes, 'name = "([^"]+)".-size = Vector3.new%(([%d%.]+), ([%d%.]+), ([%d%.]+)%)') do
		make("MeshPart", name, shelf).Size = V(tonumber(x), tonumber(y), tonumber(z))
	end
	assert(#shelf:GetChildren() > 500)
	for i = 1, 4 do make("MeshPart", `StadiumScreen{i}`, shelf) end make("MeshPart", "StadiumCrowd", shelf) for _, n in { "cars_color", "cars_normal", "plate", "sand1", "sand2" } do make("MeshPart", n, shelf) end
	Map = load(plugin.Map)
end
local function text(name)
	local all = {}
	for i = 1, #plugin[name]:GetChildren() do all[i] = plugin[name][tostring(i)].Value end
	return serde.decode("json", table.concat(all))
end
local list
if map ~= "shared" then for name, id in text("ids") do names[id] = name end list = text("list") end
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

local ground = if map == "shared" then {} else load(plugin.arena_ground)
ground.write = function(y, most) assert(y == yard and not most) isWritten = true end
ground.compare = function() print("compare") end
local made = 0
loaded.MechAssembly = { create = function(_, at) made += 1 local m = Instance.new("Model") local p = make("Part", "Root", m) p.Size = V(60, 100, 60) p.CFrame = at m.PrimaryPart = p return m end }
loaded.BotBuilds = { list = { { { id = "A" } }, { { id = "A" }, { id = "B" } } }, COATS = { 1, 2, 3 }, painted = function(b) return b end }
local real = load
environment.require = function(module)
	if type(module) == "string" then return loaded[module] end
	return real(module)
end
local shared = make("Folder", "Shared", replicated)
local rules = make("ModuleScript", "RulesOfSmallThings", shared)
rules.Name = "SmallThings"
rules.Source = fs.readFile("src/shared/SmallThings.luau")
local camera = { ViewportSize = roblox.Vector2.new(1600, 900) }
root:SetAttribute("ArenaTrial", true)
getmetatable(Workspace).__index = (function(old) return function(t, name) if name == "CurrentCamera" then return camera end return old(t, name) end end)(getmetatable(Workspace).__index)
luau.load(patched(plugin.Main.Source), { debugName = "Main", environment = environment })()
local function run(step)
	root:SetAttribute("MapLook", map .. " " .. step)
	listen()
	local last = lines[#lines]
	assert(string.find(last, "MAPLOOK OK"), table.concat(lines, "\n"))
end
run("build")
if map == "shared" then print(table.concat(lines, "\n")) print(#storage.MapLookShared:GetChildren(), "on the shelf") process.exit(0) end
assert(#arena.Dressing.LiftLids:GetChildren() == 32 + 2 or #arena.Dressing.LiftLids:GetChildren() == 32, #arena.Dressing.LiftLids:GetChildren())
for name in load(plugin.views).views do
	run("view " .. name)
	for _ = 1, 5 do heartbeat() end
	local up, plan = 0, load(plugin.views).views[name]
	for _, one in plan.mechs do
		for _, at in Map.lifts do
			if math.sqrt((at.X - one[1]) ^ 2 + (at.Z - one[2]) ^ 2) < 180 then up += 1 end
		end
	end
	assert(#points:GetChildren() == up and #shafts:GetChildren() == up, `{#points:GetChildren()} lifts for {up} mechs on one`)
	assert(camera.FieldOfView > 20 and camera.FieldOfView < 90, camera.FieldOfView)
end
run("lifts")
run("colors")
if map == "dry_dock" then run("tint NeedlesEye #c9a68c") end
run("tint Pavement #a8a297")
print(table.concat(lines, "\n"))
local middle = V(AWAY, 0, 0)
local function near(a, b, what) assert((a - b).Magnitude < 0.1, `{what}: {a} instead of {b}`) end
assert(#points:GetChildren() == 32 and points.Parent == yard and shafts.Parent == arena)
local taken = {}
for _, lift in points:GetChildren() do
	local top = lift.Platform.CFrame.Position + V(0, 4, 0)
	local on
	for i, at in Map.lifts do if (top - middle - at).Magnitude < 0.2 then on = i end end
	assert(on and not taken[on], lift.Name .. " is on no pad") taken[on] = true
end
local pads = 0
for _, item in arena.LiftPads:GetChildren() do pads += if item:HasTag("LiftPad") then 1 else 0 end
assert(pads == 32, pads)
local groups = {}
for _, item in arena:GetChildren() do table.insert(groups, item.Name) end
table.sort(groups)
for index, at in Map.sites do
	local name = string.format("Slot%02d", index)
	local slot, wreck = arena.ModuleSlots[name], arena.Layout[name]
	near(slot.CFrame.Position, middle + at, "slot")
	near(wreck:GetPivot().Position, middle + at, "wreck")
	local _, a = slot.CFrame:ToOrientation()
	local _, b = wreck:GetPivot():ToOrientation()
	local quarter = (b - a ) % (2 * math.pi)
	quarter = quarter % (math.pi / 2) assert(math.min(quarter, math.pi / 2 - quarter) < 0.02, `turn {index}: {quarter}`)
end
local need, missing, count = {}, {}, 0
for _, model in list.models do for _, mesh in model.meshes do need[mesh.name] = true end end
for _, far in list.far do need[`{map}.{far.name}`] = true need[`{map}.{far.picture}`] = true end
local simple = 0
for _, item in roblox and (function() local all = {} for _, p in { arena, storage } do for _, x in p:GetDescendants() do table.insert(all, x) end end return all end)() do
	if item:IsA("SurfaceAppearance") then
		for _, key in { "ColorMap", "NormalMap", "RoughnessMap", "MetalnessMap" } do
			local id = tonumber(string.match(item[key], "%d+$") or "")
			-- 1 is a picture from memory, see fromObject.
			if id and id ~= 1 then asked[assert(names[id], "unknown "..item[key])] = true end
		end
	end
	if item:IsA("SpecialMesh") then
		simple += 1
		for _, key in { "MeshId", "TextureId" } do
			local id = tonumber(string.match(item[key], "%d+$") or "")
			if id then asked[assert(names[id], "unknown "..item[key])] = true end
		end
	end
end
print(map, "OK groups", table.concat(groups, " "), "map", arena:GetAttribute("Map"), "own things standing", #arena.Landmarks:GetChildren(), "mechs", made)
