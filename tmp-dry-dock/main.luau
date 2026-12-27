--!nocheck
-- Turns a copy of the version's file, with the first arena in it, into Dry Dock's own place. make.luau packs it with the scripts of
-- models/map, the packed ground and the asset IDs. It uploads nothing, saves nothing, and does nothing in the shared place. Set the
-- attribute MechaDryDock of Workspace, in Edit:
-- "build"  loads every mesh and picture first and changes nothing if one is missing. Then it takes the first arena away, builds Dry
--          Dock in the same spot and checks it
-- "check"  only checks what stands there
-- "view <name>"  puts the camera and the game's sunny sky up for one of the pictures in views.luau. Only after the file is saved: the
--          sky must not get into it.
-- Every run ends with a line DRYDOCK OK or DRYDOCK WRONG.
local AssetService = game:GetService("AssetService")
local CollectionService = game:GetService("CollectionService")
local ContentProvider = game:GetService("ContentProvider")
local HttpService = game:GetService("HttpService")
local Lighting = game:GetService("Lighting")
local MaterialService = game:GetService("MaterialService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

-- The game's own place, which this never touches.
local SHARED = 125952188173765
local MAP, LIFTS, SITES = "dry_dock", 32, 10
local SKY, FLOOR = 1608, -824
local HERE = script.Parent
local V = Vector3.new

if RunService:IsRunning() then
	return
end

local function tool(name)
	return require(HERE[name])
end
local texts = {}
local function read(name)
	if not texts[name] then
		local all = {}
		for index = 1, #HERE[name]:GetChildren() do
			all[index] = HERE[name][tostring(index)].Value
		end
		texts[name] = HttpService:JSONDecode(table.concat(all))
	end
	return texts[name]
end
local function say(line)
	print(`DRYDOCK {line}`)
end

local function picture(name): string
	return `rbxassetid://{assert(read("ids")[name], `there is no ID for {name}`)}`
end

local loaded
-- Everything uploaded, once. Returns the meshes and looks, or what doesn't load or has another size than it should.
local PILLAR = "dry_dock.BakedNeedlesEye5"

local function load()
	if loaded then
		return loaded, {}
	end
	local list, ids, wrong = read("list"), read("ids"), {}
	local ok, meshes, looks, far = pcall(tool("wreck_assets"), list, ids, MAP)
	if not ok then
		return nil, { tostring(meshes) }
	end
	local rocks = {}
	for name, rock in read("rocks").models do
		local look = Instance.new("SurfaceAppearance")
		look.ColorMap, look.NormalMap = picture(`{MAP}.{name}Color`), picture(`{MAP}.{name}Normal`)
		-- White is fully rough (Glow in src/shared/FxImages.luau). Without it, rocks close by shone like wet clay.
		look.RoughnessMap = "rbxassetid://79931591872664"
		rocks[name] = {}
		for index, piece in rock.pieces do
			local works, part = pcall(function()
				return AssetService:CreateMeshPartAsync(Content.fromAssetId(ids[piece.name]), {
					CollisionFidelity = Enum.CollisionFidelity.Box,
					-- Roblox's simpler version of the pillar beside the arch has a gap below its head.
					RenderFidelity = if piece.name == PILLAR
						then Enum.RenderFidelity.Precise
						else Enum.RenderFidelity.Automatic,
				})
			end)
			if not works then
				table.insert(wrong, `the mesh {piece.name} doesn't load: {part}`)
				continue
			end
			part.Name = "NewRock"
			part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
			-- The caps of the rocks lie on them with an open edge.
			part.DoubleSided = true
			part.Material, part.Color = Enum.Material.Plastic, Color3.new(1, 1, 1)
			look:Clone().Parent = part
			rocks[name][index] = part
		end
	end
	-- An ID that belongs to another mesh shows in its size.
	local function compare(name, size)
		local want = read("sizes")[`{MAP}.{name}`] or read("sizes")[name]
		if want and (size - V(table.unpack(want))).Magnitude > 0.02 * V(table.unpack(want)).Magnitude + 0.05 then
			table.insert(wrong, `the mesh {name} is {size} studs instead of {V(table.unpack(want))}`)
		end
	end
	for name, mesh in meshes do
		compare(name, mesh.Size)
	end
	for name, rock in read("rocks").models do
		for index, piece in rock.pieces do
			if rocks[name][index] then
				compare(piece.name, rocks[name][index].Size)
			end
		end
	end
	-- A picture that can't be loaded stays white without an error, so ask for each one, three times at most.
	local open = {}
	for _, name in read("pictures") do
		open[name] = "not asked"
	end
	for _ = 1, 3 do
		for name in table.clone(open) do
			local shown = Instance.new("ImageLabel")
			shown.Image = picture(name)
			ContentProvider:PreloadAsync({ shown }, function(_, status)
				open[name] = if status == Enum.AssetFetchStatus.Success then nil else status
			end)
			shown:Destroy()
		end
	end
	for name, status in open do
		say(`the picture {name}: {status}`)
		if status == Enum.AssetFetchStatus.Failure then
			table.insert(wrong, `the picture {name} doesn't load`)
		end
	end
	if #wrong > 0 then
		return nil, wrong
	end
	loaded = { meshes = meshes, looks = looks, far = far, rocks = rocks }
	return loaded, {}
end

-- The new rocks in the places of the old ones, which stay invisible: mechs and shots still meet their shapes.
local function newRocks(folder): number
	local count, waited, kinds = 0, os.clock(), {}
	for name, look in read("rocks").models do
		kinds[look.mesh] = name
	end
	local old = {}
	-- By the name of the mesh, because a rock can also be a piece of something larger.
	for _, like in folder:GetDescendants() do
		local name = if like:IsA("MeshPart") and like.Transparency < 1 then kinds[like.Name] else nil
		if not name then
			continue
		end
		local model, look = like.Parent, read("rocks").models[name]
		local scale = like.Size / V(table.unpack(look.size))
		local home = like.CFrame * CFrame.new(V(table.unpack(look.middle)) * -scale)
		-- Hidden only once all new ones stand: in a place, all rocks share one model.
		for _, part in model:GetChildren() do
			if part:IsA("MeshPart") and table.find(look.names, part.Name) then
				old[part] = true
			end
		end
		for index, piece in look.pieces do
			local part = loaded.rocks[name][index]:Clone()
			part.Size *= scale
			part.CFrame = home * CFrame.new(V(table.unpack(piece.middle)) * scale)
			part.Parent = model
			count += 1
		end
		if os.clock() - waited > 0.5 then
			task.wait()
			waited = os.clock()
		end
	end
	for part in old do
		part.Transparency, part.CastShadow = 1, false
	end
	return count
end

local function coded(value): number
	value = math.clamp(value, 0, 1)
	return if value <= 0.0031308 then value * 12.92 else 1.055 * value ^ (1 / 2.4) - 0.055
end
local function linear(value): number
	return if value <= 0.04045 then value / 12.92 else ((value + 0.055) / 1.055) ^ 2.4
end

local STONES = { Rock = true, Slate = true, Basalt = true, Limestone = true }
local LOOSE = { Sand = true, Ground = true, Mud = true, Salt = true, Cobblestone = true, Sandstone = true }
-- Stones, banks and rubble that keep their mesh: their color moves as far as that of the rock or of the sand did.
local function recolor(folder): number
	local count = 0
	local stone, sand = V(table.unpack(read("rocks").stone)), V(table.unpack(read("rocks").sand))
	for _, part in folder:GetDescendants() do
		if not part:IsA("BasePart") or part.Name == "NewRock" or part.Transparency == 1 then
			continue
		end
		if part:FindFirstChildOfClass("SurfaceAppearance") or part.MaterialVariant == "ArenaStone" then
			continue
		end
		local by = if STONES[part.Material.Name] then stone elseif LOOSE[part.Material.Name] then sand else nil
		local c = part.Color
		-- Only what is as pink as the old rock and sand: steel, concrete and the stadium stay.
		if by and c.R > c.G * 1.15 and c.R > c.B * 1.08 then
			part.Color = Color3.new(
				coded(linear(c.R) * by.X),
				coded(linear(c.G) * by.Y),
				coded(linear(c.B) * by.Z)
			)
			count += 1
		end
	end
	return count
end

-- The ground's new pictures are redder than the old ones, so floors, drifts and the rims of the lifts, which show them in a color of
-- their own, came out dark red. Measured in Studio on 12-27 next to the ground.
local function lighter(folder): number
	local count = 0
	for _, part in folder:GetDescendants() do
		if not part:IsA("MeshPart") or part.Transparency == 1 or not LOOSE[part.Material.Name] then
			continue
		end
		local c = part.Color
		if string.match(part.Name, "^LiftBank%d_earth$") then
			part.Color = if c.R > 0.41 then Color3.fromRGB(154, 154, 152) else Color3.fromRGB(146, 146, 144)
		elseif part.MaterialVariant ~= "ArenaStone" and not part:FindFirstChildOfClass("SurfaceAppearance") and c.R > c.G * 1.05 then
			part.Color = Color3.new(coded(linear(c.R) * 1.35), coded(linear(c.G) * 1.5), coded(linear(c.B) * 1.5))
		else
			continue
		end
		count += 1
	end
	return count
end

-- What is wrong with the arena that stands there.
local function check()
	local yard, wrong = Workspace.SoloYard, {}
	local arena, Map, list = yard.Arena, tool("Map"), read("list")
	local middle = arena:GetAttribute("Middle")
	local function need(name, got, expected)
		say(`{name}: {got}`)
		if got ~= expected then
			table.insert(wrong, `{name}: {got}, expected {expected}`)
		end
	end
	need("map", arena:GetAttribute("Map"), "DryDock")
	local groups = {}
	for _, item in arena:GetChildren() do
		table.insert(groups, item.Name)
	end
	table.sort(groups)
	need("groups", table.concat(groups, " "), "Dressing Landmarks Layout LiftPads ModuleSlots Shafts")
	if #wrong > 0 then
		return wrong
	end
	local count, places = { module = 0, small = 0 }, {}
	for _, item in list.models do
		if count[item.group] then
			count[item.group] += 1
		end
		if item.group == "module" then
			assert(not places[item.name], `{item.name} is in the list twice`)
			places[item.name] = item
		end
	end
	local kit = ServerStorage.ScrapyardKit
	need("places in the kit", #kit.Modules:GetChildren(), count.module)
	for _, model in kit.Modules:GetChildren() do
		local meshes = 0
		for _, part in model:GetDescendants() do
			meshes += if part:IsA("MeshPart") and part.Name ~= "NewRock" then 1 else 0
		end
		if meshes < #places[model.Name].meshes then
			table.insert(wrong, `{model.Name} has {meshes} meshes instead of {#places[model.Name].meshes}`)
		end
	end
	need("small things", #ReplicatedStorage.SmallThings:GetChildren() - 1, count.small)
	-- Three more than the list: the backdrop, the rocks on the horizon, and the hidden blocks that close the low gaps.
	need("landmarks", #arena.Landmarks:GetChildren(), #list.fixed + 3)
	need("blocks in low gaps", #arena.Landmarks.Fillers:GetChildren(), #list.fillers)
	need("backdrops", #arena.Landmarks.Backdrop:GetChildren(), 4)
	need("places on their sites", #arena.Layout:GetChildren(), SITES)
	need("lids on the lifts", #arena.Dressing.LiftLids:GetChildren(), LIFTS)
	need("old trails", kit:FindFirstChild("Trails") == nil, true)
	local pieces = {}
	for _, look in read("rocks").models do
		pieces[look.mesh] = #look.pieces
	end
	local new, old, all = 0, 0, 0
	for _, folder in { arena.Landmarks, arena.Layout, kit.Modules } do
		for _, part in folder:GetDescendants() do
			if part.Name == "NewRock" then
				new += 1
			elseif part:IsA("BasePart") and pieces[part.Name] then
				all += pieces[part.Name]
				old += if part.Transparency < 1 then 1 else 0
			end
		end
	end
	need("new rocks", new, all)
	need("rocks with their old look", old, 0)
	if new == 0 then
		table.insert(wrong, "no rock has its new look")
	end
	for name, look in Map.pictures do
		local variant = MaterialService:FindFirstChild(`YardTerrain{name}`)
		if not variant or variant.ColorMap ~= `rbxassetid://{look.color}` then
			table.insert(wrong, `the ground {name} has another picture`)
		end
	end
	local pads = 0
	for _, pad in CollectionService:GetTagged("LiftPad") do
		pads += if pad:IsDescendantOf(arena) then 1 else 0
	end
	need("lift pads", pads, LIFTS)
	task.wait()
	local only = RaycastParams.new()
	only.FilterType, only.IgnoreWater = Enum.RaycastFilterType.Include, true
	only.FilterDescendantsInstances = { Workspace.Terrain }
	local function height(at)
		local hit = Workspace:Raycast(V(at.X, middle.Y + SKY, at.Z), V(0, FLOOR - SKY, 0), only)
		return if hit then hit.Position.Y - middle.Y else nil
	end
	local holes = 0
	for x = -7800, 7800, 200 do
		for z = -7800, 7800, 200 do
			if x * x + z * z < 7800 * 7800 then
				holes += if height(middle + V(x, 0, z)) then 0 else 1
			end
		end
	end
	need("holes in the ground", holes, 0)
	for _, all in { lift = Map.lifts, site = Map.sites } do
		for index, at in all do
			local tall = height(middle + at)
			if not tall or math.abs(tall - at.Y) > 4 then
				table.insert(wrong, `the ground at place {index} is {tall} instead of {at.Y}`)
			end
		end
	end
	return wrong
end

local function build()
	local yard = Workspace:FindFirstChild("SoloYard")
	local arena = yard and yard:FindFirstChild("Arena")
	if not (arena and arena:GetAttribute("Middle")) then
		return { "the first arena doesn't stand in this file", "nothing was changed" }
	end
	if ServerStorage:FindFirstChild("ArenaBefore") then
		return { "the old arena is still kept, set MechaArena to done first", "nothing was changed" }
	end
	say("loading every mesh and picture")
	local kept, wrong = load()
	if #wrong > 0 then
		table.insert(wrong, "nothing was changed")
		return wrong
	end
	-- The pictures of the ground have to be known before arena_ground reads the map.
	local Map, list, ids = tool("Map"), read("list"), read("ids")
	for _, look in Map.pictures do
		look.color, look.normal = assert(ids[`{look.tile}Color`], look.tile), assert(ids[`{look.tile}Normal`], look.tile)
	end
	for _, name in { "Landmarks", "Layout", "Pools", "Dressing" } do
		local old = arena:FindFirstChild(name)
		if old then
			old:Destroy()
		end
	end
	local cover = ReplicatedStorage:FindFirstChild("GroundCover")
	if cover then
		cover:Destroy()
	end
	local ground = tool("arena_ground")
	say("writing the ground, about 15 minutes")
	ground.write(yard)
	ground.marks(yard)
	tool("lift_plates")(yard, ids.LiftPlate, { ids.LiftSand1, ids.LiftSand2 }, Color3.fromHex(list.colors.dust))
	say("building")
	-- The crowd in blocks of one color, which only maps 2 to 8 have.
	for _, paint in { "crowd", "fans" } do
		kept.looks[paint].ColorMap = picture("StadiumCrowd2")
	end
	local wrecks = tool("wrecks")(list, kept.meshes, kept.looks, kept.far)
	say(`{wrecks.kit()} places, {wrecks.small()} small things, {wrecks.landmarks(yard)} pieces`)
	wrecks.trails(yard) -- takes those of the first arena away: this map has stops of its own on the ways
	say(tool("dry_dock_horizon")(arena, kept.meshes.HorizonTalus))
	local modules = ServerStorage.ScrapyardKit.Modules
	-- The places come up anew in each break, so their templates get the new look, too.
	say(`{recolor(arena.Landmarks) + recolor(modules)} parts in the new colors`)
	say(`{lighter(arena) + lighter(modules)} floors, drifts and rims are lighter`)
	say(`{newRocks(arena.Landmarks) + newRocks(modules)} new rocks`)
	local layout = Instance.new("Model")
	layout.Name = "Layout"
	layout:SetAttribute("Sky", "Clear")
	for index, choice in read("roll") do
		local module = modules[choice[1]]:Clone()
		module.Name = string.format("Slot%02d", index)
		module:SetAttribute("Slot", index)
		module:SetAttribute("ModuleId", choice[1])
		module:SetAttribute("QuarterTurns", math.round((choice[2] - Map.turns[index]) / 90) % 4)
		module:PivotTo(CFrame.new(arena:GetAttribute("Middle") + Map.sites[index]) * CFrame.Angles(0, math.rad(choice[2]), 0))
		module.Parent = layout
	end
	layout.Parent = arena
	return check()
end

local function light()
	local Skies = tool("Skies")
	local sky = Skies.list.Clear
	local clouds = Workspace.Terrain:FindFirstChildOfClass("Clouds") or Instance.new("Clouds")
	clouds.Cover, clouds.Density, clouds.Color = sky.clouds.cover, sky.clouds.density, sky.clouds.color
	clouds.Enabled = true
	clouds.Parent = Workspace.Terrain
	for _, effect in Lighting:GetChildren() do
		if effect:IsA("PostEffect") then
			effect.Enabled = false
		elseif effect:IsA("Atmosphere") or effect:IsA("Sky") then
			effect:Destroy()
		end
	end
	Instance.new("Sky").Parent = Lighting
	local air = Instance.new("Atmosphere")
	air.Density, air.Haze, air.Glare = sky.air.density, sky.air.haze, sky.air.glare
	air.Color, air.Decay = sky.air.color, sky.air.decay
	air.Parent = Lighting
	local grade = Lighting:FindFirstChild("LookGrade") or Instance.new("ColorCorrectionEffect")
	grade.Name, grade.Enabled = "LookGrade", true
	grade.Contrast, grade.Saturation, grade.TintColor = sky.grade.contrast, sky.grade.saturation, sky.grade.tint
	grade.Parent = Lighting
	Lighting.ClockTime, Lighting.Brightness = sky.clock, sky.sun
	Lighting.GeographicLatitude = Skies.LATITUDE
	Lighting.Ambient, Lighting.OutdoorAmbient = sky.ambient, sky.outdoors
	Lighting.ExposureCompensation = Skies.EXPOSURE
	Lighting.EnvironmentDiffuseScale, Lighting.EnvironmentSpecularScale = Skies.DIFFUSE, Skies.SPECULAR
end

-- The camera as in the pictures of the trial, with the haze that the game has. The trial had more of it.
local function view(name)
	local plan = tool("views").views[name]
	if not plan then
		return { `there is no view {name}` }
	end
	light()
	local middle = Workspace.SoloYard.Arena:GetAttribute("Middle")
	local from = middle + V(plan.at[1], plan.high or 0, plan.at[2])
	if not plan.high then
		local only = RaycastParams.new()
		only.FilterType, only.IgnoreWater = Enum.RaycastFilterType.Include, true
		only.FilterDescendantsInstances = { Workspace.Terrain }
		local hit = Workspace:Raycast(from + V(0, SKY, 0), V(0, FLOOR - SKY, 0), only)
		if not hit then
			return { "there is no ground under the camera" }
		end
		from = hit.Position + V(0, plan.up, 0)
	end
	local turned, tip = math.rad(plan.turned), math.rad(plan.tip)
	local way = V(math.cos(turned) * math.cos(tip), math.sin(tip), -math.sin(turned) * math.cos(tip))
	local camera = Workspace.CurrentCamera
	local size = camera.ViewportSize
	camera.CameraType = Enum.CameraType.Scriptable
	camera.FieldOfView = math.deg(2 * math.atan(math.tan(math.rad(plan.wide / 2)) * size.Y / size.X))
	camera.CFrame = CFrame.lookAt(from, from + way * 100)
	camera.Focus = CFrame.new(from + way * 100)
	task.wait(6)
	return {}
end

local STEPS = { build = build, check = check, view = view }
local busy = false
Workspace:GetAttributeChangedSignal("MechaDryDock"):Connect(function()
	local name = Workspace:GetAttribute("MechaDryDock")
	-- Plugins load in every window. Only a copy that says it is one listens.
	if name == nil or game.PlaceId == SHARED or not Workspace:GetAttribute("MechaArenaCopy") then
		return
	end
	Workspace:SetAttribute("MechaDryDock", nil)
	local step, about = table.unpack(string.split(name, " "))
	if busy or not STEPS[step] then
		print(`DRYDOCK WRONG, {name}: {if busy then "another step still runs" else "no such step"}`)
		return
	end
	busy = true
	local began = os.clock()
	local ok, wrong = xpcall(STEPS[step], function(problem)
		return `{problem}\n{debug.traceback()}`
	end, about)
	wrong = if ok then wrong else { wrong }
	busy = false
	local seconds = math.round(os.clock() - began)
	if #wrong == 0 then
		print(`DRYDOCK OK, {name}, {seconds} s`)
	else
		print(`DRYDOCK WRONG, {name}, {seconds} s:\n{table.concat(wrong, "\n")}`)
	end
end)
print("DRYDOCK plugin is there and waits")
