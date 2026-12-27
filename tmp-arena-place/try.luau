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
	-- The numbers differ from Roblox's, but they stay the same for one seed.
	Random = {
		new = function(seed)
			local state = seed or 1
			local function number(low, high)
				state = (state * 1103515245 + 12345) % 2 ^ 31
				return (low or 0) + state / 2 ^ 31 * ((high or 1) - (low or 0))
			end
			return {
				NextNumber = function(_, low, high)
					return number(low, high)
				end,
				NextInteger = function(_, low, high)
					return math.floor(number(low, high + 1))
				end,
			}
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
Map, ids, sizes = load(plugin.Map), load(plugin.ids), load(plugin.sizes)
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
local function sum()
	local all = {}
	for _, parent in { root, storage, replicated, materials } do
		for _, item in parent:GetDescendants() do
			local name = item:GetFullName()
			all[name] = (all[name] or 0) + 1
			if item:IsA("BasePart") then
				all[name .. " at"] = tostring(item.CFrame) .. tostring(item.Size)
			end
			for key, value in item:GetAttributes() do
				all[`{name}.{key}`] = tostring(value)
			end
		end
	end
	for name, color in colors do
		all[`color {name}`] = tostring(color)
	end
	for name, override in overrides do
		all[`override {name}`] = if override == "" then nil else override
	end
	all.rock = materials.YardTerrainRock.StudsPerTile
	for square in old do
		all[`ground {square}`] = true
	end
	all.written = isWritten
	return all
end
local function same(a, b)
	for name, count in a do
		assert(b[name] == count, `{name}: {b[name]} instead of {count}`)
	end
	for name in b do
		assert(a[name] ~= nil, `{name} is new`)
	end
end
local function run(step: string)
	table.clear(lines)
	root:SetAttribute("MechaArena", step)
	listen()
	assert(root:GetAttribute("MechaArena") == nil, "the signal stays set")
	return lines[#lines]
end
local function expect(step: string, start: string, part: string?)
	local said = run(step)
	assert(string.sub(said, 1, #start) == start and (not part or string.find(said, part, 1, true)), `{step}: {said}`)
	print(`ok: {step} -> {string.sub(string.gsub(said, "\n", " | "), 1, 300)}`)
end

luau.load(patched(plugin.Main.Source), { debugName = "Main", environment = environment })()

-- It changes nothing if something is off.
local yard = place()
local before = sum()
local function refuses(part, change, back)
	change()
	expect("build", "ARENA WRONG", part)
	assert(string.find(lines[#lines], "nothing was changed", 1, true), "it doesn't say that nothing changed")
	back()
	same(before, sum())
end
refuses("the arena has to go in first", function()
	yard:SetAttribute("GiantOutside", true)
end, function()
	yard:SetAttribute("GiantOutside", nil)
end)
local tower = nil
refuses("stands where the new arena goes: Workspace.Tower, 1 times", function()
	tower = make("Part", "Tower", root)
	tower.CFrame = CFrame.new(12100, 20, 3100)
end, function()
	tower:Destroy()
end)
refuses("off the terrain's grid along X", function()
	yard.PrimaryPart.CFrame = CFrame.new(1, 0, 0)
end, function()
	yard.PrimaryPart.CFrame = CFrame.new()
end)
local shaft = yard.Arena.Shafts.Well09
refuses("Spawn09 has no platform, hatch or shaft", function()
	shaft.Parent = nil
end, function()
	shaft.Parent = yard.Arena.Shafts
end)
refuses("Boulder4", function()
	broken[ids.Boulder4] = true
end, function()
	table.clear(broken)
end)
refuses("the mesh FarTown", function()
	broken[ids.FarTown] = true
end, function()
	table.clear(broken)
end)
refuses("the picture StadiumCrowd", function()
	broken[ids.StadiumCrowd] = true
end, function()
	table.clear(broken)
end)
refuses("the mesh cottage_bone", function()
	names[ids.cottage_bone], names[ids.Boulder1] = "Boulder1", "cottage_bone"
end, function()
	names[ids.cottage_bone], names[ids.Boulder1] = "cottage_bone", "Boulder1"
end)
expect("undo", "ARENA WRONG", "no ServerStorage.ArenaBefore")
same(before, sum())

-- There and back.
expect("build", "ARENA OK")
print(table.concat(lines, "\n"))
-- Every painted wreck shows the uploaded pictures, and only those.
do
	local color, crowd, screen, cars = 0, 0, 0, 0
	for _, item in root.SoloYard.Arena:GetDescendants() do
		if item:IsA("SurfaceAppearance") then
			local id = tonumber(string.match(tostring(item.ColorMap), "(%d+)$"))
			if id == ids.WreckColor then
				color += 1
				assert(item.AlphaMode == Enum.AlphaMode.TintMask, "the paint covers the whole wreck")
				for property, name in
					{ NormalMap = "WreckNormal", RoughnessMap = "WreckRough", MetalnessMap = "WreckMetal" }
				do
					assert(
						string.match(tostring(item[property]), "(%d+)$") == tostring(ids[name]),
						`{property} is wrong`
					)
				end
			elseif id == ids.WreckCars then
				cars += 1
				assert(
					string.match(tostring(item.NormalMap), "(%d+)$") == tostring(ids.WreckCarsNormal),
					"the cars have the wrong bumps"
				)
			elseif id == ids.StadiumCrowd then
				crowd += 1
			elseif
				id == ids.StadiumScreen1
				or id == ids.StadiumScreen2
				or id == ids.StadiumScreen3
				or id == ids.StadiumScreen4
			then
				screen += 1
			else
				error(`{item:GetFullName()} shows {item.ColorMap}`)
			end
		end
	end
	print(`ok: {color} painted meshes, {cars} of cars, {crowd} with the crowd and {screen} with the screens`)
	assert(color > 100 and cars > 0 and crowd > 0 and screen > 0, "pictures are missing")
end
-- In the joint test of 2026-12-27 the low side of the boulder at 4,382 / -2,686 hung up to 37 studs over the sand. A third of a
-- boulder is under the lowest ground around it, and of such a one as many studs more as `sink` says.
local reported, sunk = false, 0
for index, place in serde.decode("json", fs.readFile("tmp-arena-place/list.json")).fixed do
	if not place.sink then
		continue
	end
	local model = root.SoloYard.Arena.Landmarks:GetChildren()[index]
	local at = model:GetPivot()
	local low, high = math.huge, -math.huge
	for _, part in model:GetChildren() do
		local spot = at:PointToObjectSpace(part.CFrame.Position).Y
		low, high = math.min(low, spot - part.Size.Y / 2), math.max(high, spot + part.Size.Y / 2)
	end
	local isReported = math.abs(place.at[1] - 4382) < 1 and math.abs(place.at[3] + 2686) < 1
	-- Next to a lift or a site the ground here has steps.
	if height(at.Position) == 1 or isReported then
		local gap = at.Position.Y - (1 + (high - low) / 6 - place.sink)
		assert(math.abs(gap) < 0.1, `{model.Name} {index} stands {gap} studs too high`)
		reported = reported or isReported
		sunk += 1
	end
end
assert(reported and sunk > 50, `only {sunk} boulders stand deeper`)
expect("check", "ARENA OK")
expect("build", "ARENA WRONG", "earlier build")
yard:SetAttribute("GiantOutside", true)
expect("undo", "ARENA WRONG", "undo that first")
yard:SetAttribute("GiantOutside", nil)
expect("undo", "ARENA OK")
same(before, sum())

-- And to the end, with what the check has to find.
expect("build", "ARENA OK")
local arena = yard.Arena
local function finds(part, change, back)
	change()
	expect("done", "ARENA WRONG", part)
	assert(storage:FindFirstChild("ArenaBefore"), "the way back is gone")
	back()
end
finds("spots with old ground: ", function()
	old[key(1000, 1000)] = true
end, function()
	old[key(1000, 1000)] = nil
end)
finds("the ground at lift 1 goes from", function()
	hill = 9
end, function()
	hill = 0
end)
finds("nothing lies on the way to site 1", function()
	arena.Layout.Slot01[arena.Layout.Slot01:GetAttribute("ModuleId")].Name = "Away"
end, function()
	arena.Layout.Slot01.Away.Name = arena.Layout.Slot01:GetAttribute("ModuleId")
end)
finds("off the map", function()
	offBy = 20
end, function()
	offBy = 0.2
end)
finds("holes in the ground", function()
	isWritten = false
end, function()
	isWritten = true
end)
local spare = yard.SpawnPoints.Spawn05
finds("lifts: 31", function()
	spare.Parent = nil
end, function()
	spare.Parent = yard.SpawnPoints
end)
finds("Spawn05 isn't on its pad", function()
	spare:PivotTo(spare:GetPivot() * CFrame.new(0, 3, 0))
end, function()
	spare:PivotTo(spare:GetPivot() * CFrame.new(0, -3, 0))
end)
local mesh = arena.Landmarks.FallenGiant:FindFirstChildWhichIsA("MeshPart")
local home = mesh.Parent
finds("FallenGiant has", function()
	mesh.Parent = nil
end, function()
	mesh.Parent = home
end)
finds("groups: Cover", function()
	make("Folder", "Cover", arena)
end, function()
	arena.Cover:Destroy()
end)
finds("still stands around the hangar: Workspace.Leftover", function()
	make("Part", "Leftover", root).CFrame = CFrame.new(-1500, 60, 400)
end, function()
	root.Leftover:Destroy()
end)
expect("done", "ARENA OK")
assert(#storage:GetChildren() == 1, "something is left in ServerStorage")
local left = {}
for _, item in storage.ScrapyardKit:GetChildren() do
	table.insert(left, item.Name)
end
table.sort(left)
assert(table.concat(left, " ") == "BlastWall Modules Trails", `the kit holds {table.concat(left, " ")}`)
print("ok: the arena goes in, comes out again, and leaves nothing behind")
