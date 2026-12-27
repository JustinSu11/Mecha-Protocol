--!nocheck
-- Puts the new arena into the game's place, 16,200 studs from the hangar, and takes the old one away. make.luau packs it with the
-- scripts of models/map, the packed ground and the asset IDs. It uploads nothing and never saves. Set the attribute MechaArena of
-- Workspace, in Edit:
-- "build"  checks the place and loads every mesh first, and changes nothing if something is off. Then it keeps the old arena in
--          ServerStorage.ArenaBefore, builds the new one and checks it
-- "check"  only checks what stands there
-- "undo"   puts the old arena back, its ground included
-- "done"   deletes what "build" kept
-- Every run ends with a line ARENA OK or ARENA WRONG.
local AssetService = game:GetService("AssetService")
local CollectionService = game:GetService("CollectionService")
local ContentProvider = game:GetService("ContentProvider")
local HttpService = game:GetService("HttpService")
local MaterialService = game:GetService("MaterialService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local PLACE = 0
-- How far the middle of the new arena is from the middle of the hangar, and how far it reaches.
local AWAY, APOTHEM = 16200, 8002
-- The new hangar ends this far from its middle. Up to there nothing of the old arena may stay.
local HANGAR = 4480
-- The old ring's front wall. Between it and HANGAR stand the old docks, which the hangar's own package replaces.
local OLD_RING = 3150
-- The heights that arena_ground.luau clears, and the squares in which the old ground is kept.
local FLOOR, SKY, SQUARE = -824, 1608, 128
-- A lift with its shaft, and how deep the shaft has to be for a mech of 330 studs.
local LIFT, DEEP = 360, 352
local LIFTS, SITES = 32, 10
local HERE = script.Parent
local BEFORE = "ArenaBefore"
local V = Vector3.new

if RunService:IsRunning() then
	return
end

local function tool(name)
	return require(HERE[name])
end
local Map = tool("Map")

-- One roll of the wrecks, the way ArenaRotation makes it: the module and its quarter turns. The game rolls anew in each break.
local ROLL = {
	{ "PowerPlant", 1 },
	{ "ContainerYard", 0 },
	{ "CrushedCars", 2 },
	{ "Quarry", 3 },
	{ "Refinery", 0 },
	{ "Town", 1 },
	{ "TankFarm", 3 },
	{ "Harbor", 2 },
	{ "BuildingSite", 0 },
	{ "TrainWreck", 1 },
}

local read
local function list()
	if not read then
		local text = {}
		for index = 1, #HERE.list:GetChildren() do
			text[index] = HERE.list[tostring(index)].Value
		end
		read = HttpService:JSONDecode(table.concat(text))
	end
	return read
end

local function flat(at)
	return V(at.X, 0, at.Z)
end

local function rays()
	local only = RaycastParams.new()
	only.FilterType = Enum.RaycastFilterType.Include
	only.FilterDescendantsInstances = { Workspace.Terrain }
	return only
end

-- The parts in a square column of the world, tile by tile, without those in `skip`. Each name once, with how often it's there.
local function standing(middle, half, low, high, skip)
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = skip
	params.MaxParts = 200
	local names, tile = {}, 1000
	for x = -half + tile / 2, half - tile / 2, tile do
		for z = -half + tile / 2, half - tile / 2, tile do
			local frame = CFrame.new(middle + V(x, (low + high) / 2, z))
			for _, part in Workspace:GetPartBoundsInBox(frame, V(tile, high - low, tile), params) do
				if flat(part.Position - middle).Magnitude < half then
					local name = string.gsub(part:GetFullName(), "%d+", "#")
					names[name] = (names[name] or 0) + 1
				end
			end
		end
		task.wait()
	end
	return names
end

-- Each lift with the shaft under it, in the order of their names.
local function lifts(yard)
	local found = {}
	for _, lift in yard.SpawnPoints:GetChildren() do
		local platform, own = lift:FindFirstChild("Platform"), nil
		for _, shaft in yard.Arena.Shafts:GetChildren() do
			if platform and flat(shaft:GetBoundingBox().Position - platform.Position).Magnitude < 20 then
				own = shaft
			end
		end
		table.insert(found, { lift = lift, platform = platform, shaft = own })
	end
	table.sort(found, function(a, b)
		return a.lift.Name < b.lift.Name
	end)
	return found
end

-- How far a lift with its shaft reaches from the middle of its floor: across, down and along, in the lift's own directions.
local function reach(item)
	local frame = item.platform.CFrame * CFrame.new(0, item.platform.Size.Y / 2, 0)
	local across, down, along = 0, 0, 0
	for _, model in { item.lift, item.shaft } do
		for _, part in model:GetDescendants() do
			if part:IsA("BasePart") then
				local at, size = frame:ToObjectSpace(part.CFrame), part.Size / 2
				local right, up, back =
					at.RightVector:Abs() * size.X, at.UpVector:Abs() * size.Y, at.LookVector:Abs() * size.Z
				local half = right + up + back
				across = math.max(across, math.abs(at.X) + half.X)
				along = math.max(along, math.abs(at.Z) + half.Z)
				down = math.max(down, half.Y - at.Y)
			end
		end
	end
	return V(across, down, along)
end

-- Why the place isn't ready for the build.
local function ready()
	local wrong = {}
	local yard = Workspace:FindFirstChild("SoloYard")
	if not yard then
		return { "there is no SoloYard" }
	end
	for _, name in { "Arena", "SpawnPoints", "Foundations", "HangarRing" } do
		if not yard:FindFirstChild(name) then
			table.insert(wrong, `SoloYard.{name} is missing`)
		end
	end
	if not (ServerStorage:FindFirstChild("ScrapyardKit") and ServerStorage.ScrapyardKit:FindFirstChild("Modules")) then
		table.insert(wrong, "ServerStorage.ScrapyardKit.Modules is missing")
	end
	if #wrong > 0 then
		return wrong
	end
	for _, name in { "Shafts", "Layout" } do
		if not yard.Arena:FindFirstChild(name) then
			table.insert(wrong, `SoloYard.Arena.{name} is missing`)
		end
	end
	if yard.Arena:GetAttribute("Middle") or ServerStorage:FindFirstChild(BEFORE) then
		table.insert(wrong, "an earlier build is there already, run undo or done first")
	end
	if yard:GetAttribute("GiantOutside") then
		table.insert(wrong, "the new hangar is there already, but the arena has to go in first")
	end
	if #wrong > 0 then
		return wrong
	end

	local all = lifts(yard)
	if #all ~= LIFTS then
		table.insert(wrong, `there are {#all} lifts instead of {LIFTS}`)
	end
	for _, item in all do
		if not (item.platform and item.lift:FindFirstChild("Hatch") and item.shaft) then
			table.insert(wrong, `{item.lift.Name} has no platform, hatch or shaft`)
		end
	end
	local pivot = yard:GetPivot()
	if not pivot.Rotation:FuzzyEq(CFrame.identity, 1e-4) then
		table.insert(wrong, "SoloYard is turned, but terrain can't be")
	end
	for _, axis in { "X", "Y", "Z" } do
		if math.abs(pivot.Position[axis] / 4 - math.round(pivot.Position[axis] / 4)) > 0.001 then
			table.insert(wrong, `the pivot of SoloYard is off the terrain's grid along {axis}`)
		end
	end
	for name, times in standing(pivot.Position + V(AWAY, 0, 0), 8000, FLOOR, SKY, { Workspace.Terrain }) do
		table.insert(wrong, `stands where the new arena goes: {name}, {times} times`)
	end
	return wrong
end

local loaded

-- Loads every mesh and picture once. Returns the builder of the wrecks, or what doesn't load or has the wrong size.
local function load()
	if loaded then
		return loaded, {}
	end
	local ids, sizes, wrong = tool("ids"), tool("sizes"), {}
	local function compare(name, size)
		local want = V(table.unpack(sizes[name]))
		-- An ID that belongs to another mesh shows here.
		if (size - want).Magnitude > 0.02 * want.Magnitude + 0.05 then
			table.insert(wrong, `the mesh {name} ({ids[name]}) is {size} studs instead of {want}`)
		end
	end
	local ok, meshes, looks, far = pcall(tool("wreck_assets"), list(), ids)
	if not ok then
		return nil, { tostring(meshes) }
	end
	local count = 0
	for name, mesh in meshes do
		count += 1
		compare(name, mesh.Size)
	end
	-- The far backdrop is made of SpecialMeshes, which don't tell their size.
	for name in far do
		count += 1
		local works, mesh = pcall(function()
			return AssetService:CreateMeshPartAsync(Content.fromAssetId(ids[name]))
		end)
		if works then
			compare(name, mesh.Size)
		else
			table.insert(wrong, `the mesh {name} ({ids[name]}) doesn't load`)
		end
	end
	for name in sizes do
		if not (meshes[name] or far[name]) then
			table.insert(wrong, `the mesh {name} isn't used`)
		end
	end
	print(`ARENA {count} meshes loaded`)
	-- A picture that can't be loaded stays white without an error, so ask for each one, three times at most.
	local pictures, last = {}, {}
	for name, number in ids do
		if not sizes[name] then
			pictures[`rbxassetid://{number}`] = name
		end
	end
	for _ = 1, 3 do
		local open = {}
		for address in pictures do
			table.insert(open, address)
		end
		for _, address in open do
			-- Studio answers Failure for a picture's bare address, so ask for it on something that shows it.
			local shown = Instance.new("ImageLabel")
			shown.Image = address
			ContentProvider:PreloadAsync({ shown }, function(_, status)
				last[address] = status
				if status == Enum.AssetFetchStatus.Success then
					pictures[address] = nil
				end
			end)
			shown:Destroy()
		end
	end
	for address, name in pictures do
		print(`ARENA the picture {name} ({address}): {last[address]}`)
		if last[address] == Enum.AssetFetchStatus.Failure then
			table.insert(wrong, `the picture {name} ({address}) doesn't load`)
		end
	end
	if next(pictures) == nil then
		print("ARENA all pictures loaded")
	end
	if #wrong > 0 then
		return nil, wrong
	end
	loaded = tool("wrecks")(list(), meshes, looks, far)
	return loaded, {}
end

-- What has to stand in the arena, by the list that wrecks.py wrote.
local function want()
	local each, count, pieces = {}, { module = 0, small = 0 }, {}
	for _, item in list().models do
		pieces[item.name] = #item.meshes
	end
	for _, item in list().models do
		local meshes = #item.meshes
		for _, rock in item.rocks or {} do
			meshes += pieces[rock.piece]
		end
		each[item.name] = { group = item.group, meshes = meshes, solid = #item.solid }
		if count[item.group] then
			count[item.group] += 1
		end
	end
	return each, count
end

-- What is wrong with the new arena.
local function check()
	local yard, wrong = Workspace.SoloYard, {}
	local arena, pivot = yard.Arena, yard:GetPivot().Position
	local middle = pivot + V(AWAY, 0, 0)
	local function need(name, got, expected)
		print(`ARENA {name}: {got}`)
		if got ~= expected then
			table.insert(wrong, `{name}: {got}, expected {expected}`)
		end
	end
	if arena:GetAttribute("Middle") ~= middle then
		return { `the attribute Middle of the arena is {arena:GetAttribute("Middle")} instead of {middle}` }
	end
	need("apothem", yard:GetAttribute("ArenaApothem"), APOTHEM)
	need("map", arena:GetAttribute("Map"), "Mechyard")
	if (yard:GetAttribute("LiftDepth") or 0) < DEEP then
		table.insert(wrong, `LiftDepth is under {DEEP}`)
	end

	-- The groups of the arena, and that nothing of the old one is left in it.
	local groups = {}
	for _, item in arena:GetChildren() do
		table.insert(groups, item.Name)
	end
	table.sort(groups)
	need("groups", table.concat(groups, " "), "Dressing Landmarks Layout LiftPads ModuleSlots Shafts")
	if #wrong > 0 then
		return wrong
	end

	-- The wrecks.
	local each, count = want()
	-- `apart` is what lies on the way to a wreck. It isn't part of it.
	local function whole(model, name, apart)
		local meshes, solid = 0, model:FindFirstChild("Solid")
		for _, part in model:GetDescendants() do
			if part:IsA("BasePart") and not part.Anchored then
				table.insert(wrong, `{model:GetFullName()} has a part that isn't anchored`)
				break
			end
			if part:IsA("MeshPart") then
				meshes += if apart and part:IsDescendantOf(apart) then 0 else 1
				if part.MeshId == "" or part.Size.Magnitude < 0.01 then
					table.insert(wrong, `{part:GetFullName()} is empty`)
				end
			end
		end
		local info = each[name]
		if not info then
			table.insert(wrong, `{model:GetFullName()} isn't in the list`)
		elseif meshes ~= info.meshes or (if solid then #solid:GetChildren() else 0) ~= info.solid then
			table.insert(
				wrong,
				`{model:GetFullName()} has {meshes} meshes and {if solid then #solid:GetChildren() else 0} solid shapes`
			)
		end
	end
	local kit = ServerStorage.ScrapyardKit
	need("modules", #kit.Modules:GetChildren(), count.module)
	for _, model in kit.Modules:GetChildren() do
		whole(model, model.Name)
	end
	need("start wall", kit:FindFirstChild("BlastWall") ~= nil, true)
	local small = ReplicatedStorage:FindFirstChild("SmallThings")
	need("small things", if small then #small:GetChildren() - 1 else 0, count.small)
	need("ground cover", ReplicatedStorage:FindFirstChild("GroundCover") ~= nil, true)
	need("lids on the lifts", #arena.Dressing.LiftLids:GetChildren(), 32)
	-- Three more than the list: the backdrop, the rocks on the horizon, and the hidden blocks that close the low gaps.
	need("landmarks", #arena.Landmarks:GetChildren(), #list().fixed + 3)
	local fillers = arena.Landmarks:FindFirstChild("Fillers")
	need("blocks in low gaps", if fillers then #fillers:GetChildren() else 0, #list().fillers)
	for _, model in arena.Landmarks:GetChildren() do
		if model.Name ~= "Backdrop" and model.Name ~= "Fillers" and model.Name ~= "Horizon" then
			whole(model, model.Name)
		end
	end
	-- The ground, the landmarks, both halves of the giant and the wall around the arena.
	need(
		"backdrops",
		if arena.Landmarks:FindFirstChild("Backdrop") then #arena.Landmarks.Backdrop:GetChildren() else 0,
		5
	)
	local ways = 0
	for _, spot in kit.Trails:GetChildren() do
		ways += #spot:GetChildren()
	end
	-- Each site has a way for each of the wrecks.
	need("ways to the places", ways, SITES * count.module)
	need("sky", arena.Layout:GetAttribute("Sky"), "Clear")
	need("wrecks on their sites", #arena.Layout:GetChildren(), SITES)
	need("sites", #arena.ModuleSlots:GetChildren(), SITES)
	for index, at in Map.sites do
		local name = string.format("Slot%02d", index)
		local slot, wreck = arena.ModuleSlots:FindFirstChild(name), arena.Layout:FindFirstChild(name)
		if not (slot and wreck) or (slot.Position - middle - at).Magnitude > 0.1 then
			table.insert(wrong, `site {index} isn't at its place`)
		elseif (wreck:GetPivot().Position - slot.Position).Magnitude > 0.1 then
			table.insert(wrong, `the wreck of site {index} isn't on it`)
		else
			local way = wreck:FindFirstChild(wreck:GetAttribute("ModuleId"))
			if not way or #way:GetChildren() == 0 then
				table.insert(wrong, `nothing lies on the way to site {index}`)
			end
			whole(wreck, wreck:GetAttribute("ModuleId"), way)
		end
	end

	task.wait()
	-- The ground: whole everywhere, level where a lift comes up, and as high as the map says.
	local only = rays()
	local function height(at)
		local hit = Workspace:Raycast(V(at.X, middle.Y + SKY, at.Z), V(0, FLOOR - SKY, 0), only)
		return if hit then hit.Position.Y - middle.Y else nil
	end
	local holes, spots = 0, 0
	for x = -7800, 7800, 200 do
		for z = -7800, 7800, 200 do
			if x * x + z * z < 7800 * 7800 then
				spots += 1
				holes += if height(middle + V(x, 0, z)) then 0 else 1
			end
		end
	end
	need(`holes in the ground at {spots} spots`, holes, 0)
	for index, at in Map.lifts do
		local low, high = math.huge, -math.huge
		for x = -LIFT / 2, LIFT / 2, LIFT / 8 do
			for z = -LIFT / 2, LIFT / 2, LIFT / 8 do
				local tall = height(middle + at + V(x, 0, z)) or math.huge
				low, high = math.min(low, tall), math.max(high, tall)
			end
		end
		if high - low > 4 or math.abs(high - at.Y) > 4 then
			table.insert(wrong, `the ground at lift {index} goes from {low} to {high}, and should be {at.Y}`)
		end
	end
	for index, at in Map.sites do
		local tall = height(middle + at)
		if not tall or math.abs(tall - at.Y) > 4 then
			table.insert(wrong, `the ground at site {index} is {tall} instead of {at.Y}`)
		end
	end
	if holes == 0 then
		local errors = tool("arena_ground").compare(yard, 5000)
		if errors[4750] > 6 then
			table.insert(wrong, `the ground is off the map: 5 of 100 places by more than {errors[4750]} studs`)
		end
	end

	task.wait()
	-- The lifts.
	local pads = 0
	for _, pad in CollectionService:GetTagged("LiftPad") do
		pads += if pad:IsDescendantOf(arena) then 1 else 0
	end
	need("lift pads", pads, LIFTS)
	local plates = 0
	for _, item in yard.SpawnPoints:GetDescendants() do
		plates += if item.Name == "LiftPlate" and item:IsA("Decal") then 1 else 0
	end
	need("dressed lift plates", plates, LIFTS * 2)
	need("lifts", #yard.SpawnPoints:GetChildren(), LIFTS)
	for index, item in lifts(yard) do
		if not (item.platform and item.shaft) then
			table.insert(wrong, `{item.lift.Name} has no platform or shaft`)
			continue
		end
		local top = item.platform.Position + V(0, item.platform.Size.Y / 2, 0)
		if not Map.lifts[index] or (top - middle - Map.lifts[index]).Magnitude > 0.1 then
			table.insert(wrong, `{item.lift.Name} isn't on its pad`)
		end
		local size = reach(item)
		if index == 1 then
			print(`ARENA lift: floor {item.platform.Size.X} wide, with its shaft {2 * size.X} wide and {size.Y} deep`)
		end
		if size.Y < DEEP - 1 or math.max(size.X, size.Z) > LIFT / 2 + 5 or item.platform.Size.X < 0.8 * LIFT then
			table.insert(
				wrong,
				`{item.lift.Name}: floor {item.platform.Size.X} wide, with its shaft {2 * size.X} wide and {size.Y} deep`
			)
		end
	end
	task.wait()

	-- Where the new hangar comes: nothing of the old arena.
	local skip = { Workspace.Terrain }
	for _, name in { "HangarRing", "Perimeter", "Distant foundry", "Elevator" } do
		table.insert(skip, yard:FindFirstChild(name))
	end
	for name, times in standing(pivot, 5000, 5, SKY, skip) do
		table.insert(wrong, `still stands around the hangar: {name}, {times} times`)
	end
	local hills = 0
	for x = -HANGAR, HANGAR, 80 do
		for z = -HANGAR, HANGAR, 80 do
			if x * x + z * z < HANGAR * HANGAR then
				hills += if Workspace:Raycast(pivot + V(x, SKY, z), V(0, FLOOR - SKY, 0), only) then 1 else 0
			end
		end
	end
	need("spots with old ground", hills, 0)
	return wrong
end

-- The squares of old ground around the hangar, as cells of the terrain.
local function squares(yard, work)
	local terrain = Workspace.Terrain
	local pivot = yard:GetPivot().Position
	local size = Vector3int16.new(SQUARE / 4, (SKY - FLOOR) / 4, SQUARE / 4)
	local reach = math.ceil((HANGAR + SQUARE) / SQUARE) * SQUARE
	local began = os.clock()
	for x = -reach, reach - SQUARE, SQUARE do
		for z = -reach, reach - SQUARE, SQUARE do
			if V(x + SQUARE / 2, 0, z + SQUARE / 2).Magnitude > HANGAR + SQUARE then
				continue
			end
			local at = (pivot + V(x, FLOOR, z)) / 4
			work(terrain, Vector3int16.new(math.round(at.X), math.round(at.Y), math.round(at.Z)), size)
			if os.clock() - began > 0.1 then
				task.wait()
				began = os.clock()
			end
		end
	end
end

local function region(from, size)
	return Region3.new(V(from.X, from.Y, from.Z) * 4, (V(from.X, from.Y, from.Z) + V(size.X, size.Y, size.Z)) * 4)
end

-- The colors and textures that arena_ground.luau gives to the ground.
local GROUND =
	{ "Sand", "Ground", "Mud", "Salt", "Rock", "Slate", "Basalt", "Sandstone", "Cobblestone", "Limestone", "Asphalt" }

-- Keeps everything that the build changes. Nothing is changed before all of it is kept.
local function keep(yard)
	local before = Instance.new("Folder")
	before.Name = BEFORE
	before.Parent = ServerStorage
	for _, name in { "ArenaApothem", "LiftDepth" } do
		before:SetAttribute(name, yard:GetAttribute(name))
	end
	local looks = Instance.new("Folder")
	looks.Name = "Looks"
	looks.Parent = before
	for _, name in GROUND do
		local material = Enum.Material[name]
		before:SetAttribute(`Color{name}`, Workspace.Terrain:GetMaterialColor(material))
		before:SetAttribute(`Override{name}`, MaterialService:GetBaseMaterialOverride(material))
		local variant = MaterialService:FindFirstChild(`YardTerrain{name}`)
		if variant then
			variant:Clone().Parent = looks
		end
	end
	local ground = Instance.new("Folder")
	ground.Name = "Ground"
	squares(yard, function(terrain, from, size)
		local copy = terrain:CopyRegion(Region3int16.new(from, from + size))
		copy.Name = `{from.X} {from.Y} {from.Z}`
		copy.Parent = ground
	end)
	ground.Parent = before
	local names = { "Arena", "Modules", "Lifts" }
	local folders = {}
	for _, name in names do
		folders[name] = Instance.new("Folder")
		folders[name].Name = name
		folders[name].Parent = before
	end
	-- The lifts and their shafts get bigger and move, so these are copies.
	for _, item in { yard.SpawnPoints, yard.Arena.Shafts } do
		local copy = item:Clone()
		assert(copy and #copy:GetDescendants() == #item:GetDescendants(), `{item.Name} can't be copied whole`)
		copy.Parent = folders.Lifts
	end
	return before, folders
end

local function moveAll(from, to, except)
	for _, item in from:GetChildren() do
		if item.Name ~= except then
			item.Parent = to
		end
	end
end

-- Twice as wide and deep, for a mech of 330 studs.
local function bigger(yard)
	for _, item in lifts(yard) do
		local platform = item.platform
		local top = platform.Position + V(0, platform.Size.Y / 2, 0)
		for _, model in { item.lift, item.shaft } do
			local from = model:GetPivot()
			model:ScaleTo(model:GetScale() * 2)
			model:PivotTo(from.Rotation + top + (from.Position - top) * 2)
		end
		-- The yellow arrows on the floor point to the mech's left in the old map. They should point ahead.
		local paint = platform:FindFirstChild("DeckPaint", true)
		if paint and not paint:FindFirstChild("Turned") then
			local turned = Instance.new("Frame")
			turned.Name = "Turned"
			turned.BackgroundTransparency = 1
			turned.Size = UDim2.fromScale(1, 1)
			turned.AnchorPoint = Vector2.new(0.5, 0.5)
			turned.Position = UDim2.fromScale(0.5, 0.5)
			turned.Rotation = 90
			for _, mark in paint:GetChildren() do
				if mark:IsA("GuiObject") then
					mark.Parent = turned
				end
			end
			turned.Parent = paint
		end
	end
end

-- The first wrecks on their sites, the way ArenaRotation puts them there.
local function roll(yard, middle)
	local layout = Instance.new("Model")
	layout.Name = "Layout"
	layout:SetAttribute("Sky", "Clear")
	for index, choice in ROLL do
		local module = ServerStorage.ScrapyardKit.Modules[choice[1]]:Clone()
		module.Name = string.format("Slot%02d", index)
		module:SetAttribute("Slot", index)
		module:SetAttribute("ModuleId", choice[1])
		module:SetAttribute("QuarterTurns", choice[2])
		module:PivotTo(CFrame.new(middle + Map.sites[index]) * CFrame.Angles(0, choice[2] * math.pi / 2, 0))
		module.Parent = layout
		-- What lies on the way to this wreck, as in ArenaRotation.luau.
		local ways = ServerStorage.ScrapyardKit.Trails:FindFirstChild(module.Name)
		local way = ways and ways:FindFirstChild(choice[1])
		if way then
			way:Clone().Parent = module
		end
	end
	layout.Parent = yard.Arena
end

local function build()
	local wrong = ready()
	local wrecks
	if #wrong == 0 then
		print("ARENA loading every mesh and picture")
		wrecks, wrong = load()
	end
	if #wrong > 0 then
		table.insert(wrong, "nothing was changed")
		return wrong
	end

	local yard = Workspace.SoloYard
	local arena, pivot = yard.Arena, yard:GetPivot()
	local middle = pivot.Position + V(AWAY, 0, 0)
	local before, folders = keep(yard)
	print("ARENA the old one is kept")

	-- From here on, undo is needed to get back. Nothing pauses until all of it is moved.
	before:SetAttribute("Whole", true)
	local kit = ServerStorage.ScrapyardKit
	moveAll(arena, folders.Arena, "Shafts")
	moveAll(kit.Modules, folders.Modules)
	for name, parent in
		{ BlastWall = kit, Trails = kit, SmallThings = ReplicatedStorage, GroundCover = ReplicatedStorage }
	do
		local old = parent:FindFirstChild(name)
		if old then
			old.Parent = before
		end
	end
	arena:SetAttribute("Middle", middle)
	arena:SetAttribute("Map", "Mechyard")
	yard:SetAttribute("ArenaApothem", APOTHEM)
	yard:SetAttribute("LiftDepth", DEEP)

	squares(yard, function(terrain, from, size)
		terrain:FillRegion(region(from, size), 4, Enum.Material.Air)
	end)
	bigger(yard)
	local ground = tool("arena_ground")
	print("ARENA writing the ground, about 15 minutes")
	ground.write(yard)
	ground.marks(yard)
	-- Needs the marks: a lid goes on each of them.
	local ids = tool("ids")
	tool("lift_plates")(yard, ids.LiftPlate, { ids.LiftSand1, ids.LiftSand2 })
	print("ARENA building the wrecks")
	wrecks.kit()
	wrecks.small()
	task.wait()
	wrecks.landmarks(yard)
	task.wait()
	wrecks.trails(yard)
	task.wait()
	roll(yard, middle)
	wrong = check()
	if (yard:GetPivot().Position - pivot.Position).Magnitude > 0.1 then
		table.insert(wrong, "the pivot of SoloYard moved")
	end
	return wrong
end

local function undo()
	local before = ServerStorage:FindFirstChild(BEFORE)
	if not before then
		return { `there is no ServerStorage.{BEFORE}` }
	end
	if not before:GetAttribute("Whole") then
		-- The build stopped before it changed anything.
		before:Destroy()
		return {}
	end
	local yard = Workspace.SoloYard
	if yard:GetAttribute("GiantOutside") then
		return { "the new hangar stands where the old arena goes, undo that first", "nothing was changed" }
	end
	local arena, kit, terrain = yard.Arena, ServerStorage.ScrapyardKit, Workspace.Terrain
	local middle = arena:GetAttribute("Middle")

	arena:ClearAllChildren()
	kit.Modules:ClearAllChildren()
	yard.SpawnPoints:Destroy()
	for name, parent in
		{ BlastWall = kit, Trails = kit, SmallThings = ReplicatedStorage, GroundCover = ReplicatedStorage }
	do
		local new = parent:FindFirstChild(name)
		if new then
			new:Destroy()
		end
		local old = before:FindFirstChild(name)
		if old then
			old.Parent = parent
		end
	end
	moveAll(before.Arena, arena)
	moveAll(before.Modules, kit.Modules)
	before.Lifts.SpawnPoints.Parent = yard
	before.Lifts.Shafts.Parent = arena
	arena:SetAttribute("Middle", nil)
	arena:SetAttribute("Map", nil)
	for _, name in { "ArenaApothem", "LiftDepth" } do
		yard:SetAttribute(name, before:GetAttribute(name))
	end

	for _, name in GROUND do
		local material = Enum.Material[name]
		terrain:SetMaterialColor(material, before:GetAttribute(`Color{name}`))
		MaterialService:SetBaseMaterialOverride(material, before:GetAttribute(`Override{name}`))
		local variant, old =
			MaterialService:FindFirstChild(`YardTerrain{name}`), before.Looks:FindFirstChild(`YardTerrain{name}`)
		if variant then
			variant:Destroy()
		end
		if old then
			old.Parent = MaterialService
		end
	end
	local stone = MaterialService:FindFirstChild("ArenaStone")
	if stone then
		stone:Destroy()
	end
	-- Copies of the ground's materials for wrecks.luau.
	for _, variant in MaterialService:GetChildren() do
		if string.find(variant.Name, "^ArenaNear") then
			variant:Destroy()
		end
	end
	for x = -8000, 7872, SQUARE do
		for z = -8000, 7872, SQUARE do
			local from = middle + V(x, FLOOR, z)
			terrain:FillRegion(Region3.new(from, from + V(SQUARE, SKY - FLOOR, SQUARE)), 4, Enum.Material.Air)
		end
		task.wait()
	end
	for index, copy in before.Ground:GetChildren() do
		local at = string.split(copy.Name, " ")
		terrain:PasteRegion(copy, Vector3int16.new(tonumber(at[1]), tonumber(at[2]), tonumber(at[3])), true)
		if index % 50 == 0 then
			task.wait()
		end
	end
	before:Destroy()
	print(`ARENA the old one is back: {#arena:GetDescendants()} descendants`)
	return {}
end

local function done()
	local wrong = check()
	if not ServerStorage:FindFirstChild(BEFORE) then
		table.insert(wrong, `there is no ServerStorage.{BEFORE}`)
	end
	if #wrong > 0 then
		table.insert(wrong, "nothing was deleted")
		return wrong
	end
	ServerStorage[BEFORE]:Destroy()
	return {}
end

local STEPS = { build = build, check = check, undo = undo, done = done }
local busy = false
Workspace:GetAttributeChangedSignal("MechaArena"):Connect(function()
	local name = Workspace:GetAttribute("MechaArena")
	-- Plugins load in every window. Only the game's place, or a copy that says it is one, listens.
	if name == nil or not (game.PlaceId == PLACE or Workspace:GetAttribute("MechaArenaCopy")) then
		return
	end
	Workspace:SetAttribute("MechaArena", nil)
	if busy or not STEPS[name] then
		print(`ARENA WRONG, {name}: {if busy then "another step still runs" else "no such step"}`)
		return
	end
	busy = true
	local began = os.clock()
	local ok, wrong = xpcall(STEPS[name], function(problem)
		return `{problem}\n{debug.traceback()}`
	end)
	if not ok then
		wrong = { wrong }
	end
	busy = false
	local seconds = math.round(os.clock() - began)
	if #wrong == 0 then
		print(`ARENA OK, {name}, {seconds} s`)
	else
		print(`ARENA WRONG, {name}, {seconds} s:\n{table.concat(wrong, "\n")}`)
	end
end)
print("ARENA plugin is there and waits")
