--!nocheck
-- Test only, never part of the game. A plugin that puts one of the seven new maps into a copy of the test arena, in Edit, with
-- meshes that are not uploaded yet: Studio builds them in its memory, and they are gone when the window closes. It uploads
-- nothing and saves nothing. kit.py packs it, once for each map and once for the pieces that all maps share. Set the attribute
-- MapLook of Workspace:
-- "shared build"       builds the shared pieces, once in each window and before any map
-- "<map> build"        takes away the arena that stands there and builds this map
-- "<map> view <name>"  light, mechs, small things, grass and the camera of one picture: lift0, lift4 ... lift28, hero, place, air
-- "<map> tint <material> <color>"  tries another color, such as "dry_dock tint Concrete #a8a297": of a ground, or of
--                      the rock in a piece: "dry_dock tint NeedlesEye #c9a68c"
-- "<map> lifts"        puts all lifts back that a picture didn't need
-- "<map> colors"       gives the ground its colors again, after a trial
-- Each run ends with a line MAPLOOK OK or MAPLOOK WRONG.
local AssetService = game:GetService("AssetService")
local CollectionService = game:GetService("CollectionService")
local EncodingService = game:GetService("EncodingService")
local HttpService = game:GetService("HttpService")
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")
local ServerStorage = game:GetService("ServerStorage")

local HERE = script.Parent
local MAP = string.match(HERE.Name, "^MechaMapLook_(.+)$")
-- The game's own place, which this never touches.
local SHARED = 125952188173765
-- Where the shared pieces wait for the maps.
local SHELF = "MapLookShared"
-- Where the lifts are that no picture needs.
local DOWN = "MapLookLifts"
-- How far the game shows the small things, in studs.
local NEAR = 3600
local V = Vector3.new

if RunService:IsRunning() then
	return
end

local function text(name)
	local all = {}
	for index = 1, #HERE[name]:GetChildren() do
		all[index] = HERE[name][tostring(index)].Value
	end
	return table.concat(all)
end
local function say(line)
	print(`MAPLOOK {MAP} {line}`)
end

-- The meshes in this plugin, built in memory. kit.py says how they are packed.
local kept
local function own()
	if kept then
		return kept
	end
	local packed = EncodingService:Base64Decode(buffer.fromstring(text("meshes")))
	local blob = EncodingService:DecompressBuffer(packed, Enum.CompressionAlgorithm.Zstd)
	local made, triangles = {}, 0
	for _, item in require(HERE.shapes) do
		local mesh = AssetService:CreateEditableMesh()
		local points, normals, uvs = {}, {}, {}
		local n, count = item.corners, item.triangles
		local at, size, uv = item.at, item.size, item.uv
		local start = at + n * 10
		local turned = start + count * 6
		local function share(k, index)
			return buffer.readu16(blob, at + (k * n + index) * 2) / 65535
		end
		local function small(k, index)
			return buffer.readi8(blob, turned + k * n + index)
		end
		for index = 0, n - 1 do
			points[index] =
				mesh:AddVertex((V(share(0, index), share(1, index), share(2, index)) - V(0.5, 0.5, 0.5)) * size)
			normals[index] = mesh:AddNormal(V(small(0, index), small(1, index), small(2, index)).Unit)
			uvs[index] = mesh:AddUV(Vector2.new(uv[1] + share(3, index) * uv[3], uv[2] + share(4, index) * uv[4]))
		end
		for index = 0, count - 1 do
			local function corner(k)
				return buffer.readu16(blob, start + (k * count + index) * 2)
			end
			local a, b, c = corner(0), corner(1), corner(2)
			-- A splinter smaller than the steps of kit.py has two corners in one place.
			if a ~= b and b ~= c and a ~= c then
				local face = mesh:AddTriangle(points[a], points[b], points[c])
				mesh:SetFaceNormals(face, { normals[a], normals[b], normals[c] })
				mesh:SetFaceUVs(face, { uvs[a], uvs[b], uvs[c] })
			end
		end
		made[item.name] = AssetService:CreateMeshPartAsync(Content.fromObject(mesh), {
			CollisionFidelity = Enum.CollisionFidelity.Box,
			RenderFidelity = Enum.RenderFidelity.Precise,
		})
		triangles += item.triangles
		task.wait()
	end
	say(`has {#require(HERE.shapes)} meshes of its own in memory, {triangles} triangles`)
	kept = made
	return made
end

local function clear()
	for _, item in workspace:GetChildren() do
		if item.Name == "LookCast" or string.match(item.Name, "SmallThings$") then
			item:Destroy()
		end
	end
end

-- In the game all lifts leave the map when the server starts, and in a match each comes up on a place of its own, turned like the
-- frame there, and the lid that lay on it goes away (Lifts.luau, ArenaLaunch.luau). In Edit they still stand where the map was
-- built, not turned, so every lid had a second plate under it. Here only the lift under a mech of the picture is up.
local function lifts(plan)
	local yard = workspace.SoloYard
	local arena = yard.Arena
	local middle = arena:GetAttribute("Middle")
	local down = ServerStorage:FindFirstChild(DOWN) or Instance.new("Folder")
	down.Name, down.Parent = DOWN, ServerStorage
	for _, item in down:GetChildren() do
		item.Parent = if item:FindFirstChild("Platform") then yard.SpawnPoints else arena.Shafts
	end
	for _, folder in { yard.SpawnPoints, arena.Shafts } do
		for _, item in folder:GetChildren() do
			local home = item:GetAttribute("LookHome")
			if home then
				item:PivotTo(home)
				item:SetAttribute("LookHome", nil)
			end
		end
	end
	if not plan then
		return
	end
	local pads = {}
	for _, pad in CollectionService:GetTagged("LiftPad") do
		if pad:IsDescendantOf(arena) then
			table.insert(pads, pad)
		end
	end
	local lids = arena.Dressing.LiftLids:GetChildren()
	for _, lid in lids do
		lid.Transparency = 0
		lid.LiftPlate.Transparency = 0
	end
	local up = 0
	for _, lift in yard.SpawnPoints:GetChildren() do
		local platform = lift:FindFirstChild("Platform")
		if not platform then
			continue
		end
		local at = platform.Position
		local function flat(other)
			return V(other.X - at.X, 0, other.Z - at.Z).Magnitude
		end
		local shaft
		for _, item in arena.Shafts:GetChildren() do
			if flat(item:GetBoundingBox().Position) < 20 then
				shaft = item
			end
		end
		local isUp = false
		for _, one in plan.mechs do
			isUp = isUp or flat(middle + V(one[1], 0, one[2])) < 180
		end
		local pad
		for _, one in pads do
			if flat(one.Position) < 60 then
				pad = one
			end
		end
		local isOn = isUp and pad
		-- Both turn by the same, from where the lift stood.
		local from = CFrame.new(at) * platform.CFrame.Rotation
		local to = CFrame.new(at) * (if pad then pad.CFrame.Rotation else CFrame.identity)
		for _, item in { lift, shaft } do
			item:SetAttribute("LookHome", item:GetPivot())
			if isOn then
				item:PivotTo(to * from:ToObjectSpace(item:GetPivot()))
			else
				item.Parent = down
			end
		end
		if isOn then
			up += 1
			for _, lid in lids do
				if flat(lid.Position) < 60 then
					lid.Transparency = 1
					lid.LiftPlate.Transparency = 1
				end
			end
		end
	end
	say(`{up} lifts are up`)
end

-- The new pictures of the big screens, which aren't uploaded either. The shared plugin has them.
local function screens(arena, ids)
	local new = {}
	for index = 1, 4 do
		new[tostring(ids[`StadiumScreen{index}`])] = ServerStorage[SHELF]:FindFirstChild(`StadiumScreen{index}`)
	end
	local count, crowd =
		0, assert(ServerStorage[SHELF]:FindFirstChild("StadiumCrowd"), "the shared pieces have no crowd")
	for _, look in arena:GetDescendants() do
		local id = look:IsA("SurfaceAppearance") and string.match(look.ColorMap, "%d+$")
		local picture = id and new[id]
		if id == tostring(ids.StadiumCrowd) then
			look.ColorMapContent = crowd.TextureContent
		elseif picture then
			local part = look.Parent
			look:Destroy()
			part.TextureContent = picture.TextureContent
			part.Color, part.Material = Color3.new(1, 1, 1), Enum.Material.SmoothPlastic
			count += 1
		end
	end
	say(`{count} screens show the new pictures`)
end

local function build()
	if MAP == "shared" then
		local shelf = Instance.new("Folder")
		shelf.Name = SHELF
		for name, part in own() do
			part.Name = name
			part.Parent = shelf
		end
		shelf.Parent = ServerStorage
		for name, picture in { screen1 = 1, screen2 = 2, screen3 = 3, screen4 = 4, crowd = "Crowd" } do
			local packed = EncodingService:Base64Decode(buffer.fromstring(text(name)))
			local size = Vector2.new(1024, 1024)
			local image = AssetService:CreateEditableImage({ Size = size })
			local pixels = EncodingService:DecompressBuffer(packed, Enum.CompressionAlgorithm.Zstd)
			image:WritePixelsBuffer(Vector2.zero, size, pixels)
			local part = Instance.new("MeshPart")
			part.Name = if picture == "Crowd" then "StadiumCrowd" else `StadiumScreen{picture}`
			part.TextureContent = Content.fromObject(image)
			part.Parent = shelf
		end
		-- It looks after the lights of every map that comes later, too.
		task.spawn(require(HERE.BeamsClient).start)
		return
	end
	local yard = workspace.SoloYard
	local arena = yard.Arena
	assert(arena:GetAttribute("Middle"), "the first arena doesn't stand in this file")
	assert(not ServerStorage:FindFirstChild("ArenaBefore"), "the old arena is still kept, set MechaArena to done first")
	local made = table.clone(own())
	for _, part in assert(ServerStorage:FindFirstChild(SHELF), "build the shared pieces first"):GetChildren() do
		assert(not made[part.Name], part.Name)
		made[part.Name] = part
	end
	-- The grass of the map before this one stops growing.
	local cover = ReplicatedStorage:FindFirstChild("GroundCover")
	if cover then
		cover:SetAttribute("Middle", nil)
	end
	local grass = workspace:FindFirstChild("GroundCover")
	if grass then
		grass:Destroy()
	end
	local list, ids = HttpService:JSONDecode(text("list")), HttpService:JSONDecode(text("ids"))
	local meshes, looks, far = require(HERE.wreck_assets)(list, ids, MAP, made)
	-- The next map doesn't have to load the uploaded ones again.
	for name, part in meshes do
		if not made[name] then
			part.Name = name
			part.Parent = ServerStorage[SHELF]
		end
	end
	say("all meshes are there")
	clear()
	lifts()
	for _, name in { "Landmarks", "Layout", "Pools", "Dressing" } do
		local old = arena:FindFirstChild(name)
		if old then
			old:Destroy()
		end
	end
	local ground = require(HERE.arena_ground)
	local began = os.clock()
	ground.write(yard)
	ground.marks(yard)
	ground.pools(yard)
	say(`{require(HERE.lift_plates)(yard, ids.LiftPlate)} lifts have their plates and lids`)
	say(`ground written in {math.round(os.clock() - began)} s`)
	ground.compare(yard, 3000)
	local wrecks = require(HERE.wrecks)(list, meshes, looks, far)
	say(`{wrecks.kit()} kinds of wrecks, {wrecks.small()} small things, {wrecks.landmarks(yard)} pieces`)
	local layout = Instance.new("Model")
	layout.Name = "Layout"
	layout:SetAttribute("Sky", "Clear")
	for index, choice in require(HERE.views).roll do
		local module = ServerStorage.ScrapyardKit.Modules[choice[1]]:Clone()
		module.Name = string.format("Slot%02d", index)
		module:SetAttribute("Slot", index)
		module:SetAttribute("ModuleId", choice[1])
		local at = arena:GetAttribute("Middle") + require(HERE.Map).sites[index]
		module:PivotTo(CFrame.new(at) * CFrame.Angles(0, math.rad(choice[2]), 0))
		module.Parent = layout
	end
	layout.Parent = arena
	local ok, problem = pcall(screens, arena, ids)
	if not ok then
		say(`the screens keep their old pictures: {problem}`)
	end
	-- A module runs once, but each map needs its own grass.
	local grower = HERE.CoverClient:Clone()
	grower.Parent = HERE
	require(grower).start()
end

-- The sky of the game in clear weather (ArenaRotation.luau), from the module `Skies` in this plugin.
local function light()
	local Skies = require(HERE.Skies)
	local sky = Skies.list.Clear
	local clouds = workspace.Terrain:FindFirstChildOfClass("Clouds") or Instance.new("Clouds")
	clouds.Cover, clouds.Density, clouds.Color = sky.clouds.cover, sky.clouds.density, sky.clouds.color
	clouds.Enabled = true
	clouds.Parent = workspace.Terrain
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

-- What a player's side puts up (src/client/SmallThings.luau), which doesn't run in Edit.
local function furnish(from)
	local Rules = require(ReplicatedStorage.Shared.SmallThings)
	local templates = ReplicatedStorage.SmallThings
	local folder, count = Instance.new("Folder"), 0
	folder.Name = "LookSmallThings"
	for _, value in CollectionService:GetTagged("SmallThings") do
		local model = value.Parent
		if not value:IsDescendantOf(workspace.SoloYard) or (model:GetPivot().Position - from).Magnitude > NEAR then
			continue
		end
		for _, entry in HttpService:JSONDecode(value.Value) do
			local thing = Rules.read(entry, model:GetPivot())
			local template = templates:FindFirstChild(thing.piece)
			if not template then
				say(`knows no small thing {thing.piece}`)
				continue
			end
			for _, original in template:GetChildren() do
				local part = original:Clone()
				if part:GetAttribute("Painted") then
					local look = templates.Looks:FindFirstChild(thing.paint)
					if look then
						look:Clone().Parent = part
					elseif string.sub(thing.paint or "", 1, 1) == "#" then
						part.Material, part.Color = Enum.Material.Neon, Color3.fromHex(thing.paint)
					end
				end
				part.Size = original.Size * thing.scale
				part.CFrame = thing.at * CFrame.new(original.Position * thing.scale)
				part.Parent = folder
			end
			count += 1
			if count % 400 == 0 then
				task.wait()
			end
		end
	end
	folder.Parent = workspace
	return count
end

local function groundAt(x, z)
	local only = RaycastParams.new()
	only.FilterType = Enum.RaycastFilterType.Include
	only.FilterDescendantsInstances = { workspace.Terrain }
	local middle = workspace.SoloYard.Arena:GetAttribute("Middle")
	local hit = workspace:Raycast(middle + V(x, 1700, z), Vector3.yAxis * -2600, only)
	return assert(hit, `no ground at {x}, {z}`).Position
end

local usual
local function usualBot(MechAssembly, BotBuilds)
	if not usual then
		local most = 0
		for index, plan in BotBuilds.list do
			local kinds, count = {}, 0
			for _, part in plan do
				if not kinds[part.id] then
					kinds[part.id] = true
					count += 1
				end
			end
			local mech = MechAssembly.create(plan, CFrame.identity)
			local tall = mech:GetExtentsSize().Y
			mech:Destroy()
			if tall > 85 and tall < 125 and count > most then
				most, usual = count, index
			end
		end
		say(`the mech is bot {usual} with {most} different parts`)
	end
	return usual
end
local function mechs(places)
	local Server = ServerScriptService.Server
	local MechAssembly, BotBuilds = require(Server.MechAssembly), require(Server.BotBuilds)
	local cast = Instance.new("Folder")
	cast.Name = "LookCast"
	for index, one in places do
		local at = groundAt(one[1], one[2])
		local way = V(math.cos(math.rad(one[3])), 0, -math.sin(math.rad(one[3])))
		local coat = BotBuilds.COATS[(index + 1) % #BotBuilds.COATS + 1]
		local mech = MechAssembly.create(
			BotBuilds.painted(BotBuilds.list[usualBot(MechAssembly, BotBuilds)], coat),
			CFrame.lookAt(at, at + way) - V(0, 2, 0)
		)
		mech.PrimaryPart.Anchored = true
		mech.Parent = cast
	end
	cast.Parent = workspace
end

local function view(name)
	local plan = assert(require(HERE.views).views[name], `there is no view {name}`)
	clear()
	light()
	lifts(plan)
	local from = groundAt(plan.at[1], plan.at[2]) + V(0, plan.up, 0)
	if plan.high then
		from = workspace.SoloYard.Arena:GetAttribute("Middle") + V(plan.at[1], plan.high, plan.at[2])
	end
	local count = furnish(if plan.high then V(0, 1e6, 0) else from)
	local ok, problem = pcall(mechs, plan.mechs)
	if not ok then
		say(`the mechs can't stand up: {problem}`)
	end
	local turned, tip = math.rad(plan.turned), math.rad(plan.tip)
	local way = V(math.cos(turned) * math.cos(tip), math.sin(tip), -math.sin(turned) * math.cos(tip))
	local camera = workspace.CurrentCamera
	local size = camera.ViewportSize
	camera.CameraType = Enum.CameraType.Scriptable
	camera.FieldOfView = math.deg(2 * math.atan(math.tan(math.rad(plan.wide / 2)) * size.Y / size.X))
	camera.CFrame = CFrame.lookAt(from, from + way * 100)
	camera.Focus = CFrame.new(from + way * 100)
	task.wait(6)
	local cover = workspace:FindFirstChild("GroundCover")
	local patches = if cover then #cover:GetChildren() else 0
	say(
		`shows {name} with {count} small things, {patches} patches of grass and {#plan.mechs} mechs, {size.X} x {size.Y}`
	)
end

local function colors()
	for _, kind in require(HERE.Map).kinds do
		workspace.Terrain:SetMaterialColor(kind.material, kind.color)
	end
end

local function tint(name, code)
	local color = Color3.fromHex(code)
	local count = 0
	for _, model in workspace.SoloYard.Arena.Landmarks:GetChildren() do
		if model.Name == name then
			for _, part in model:GetDescendants() do
				if part:IsA("MeshPart") and part.Material == Enum.Material.Rock then
					part.Color = color
					count += 1
				end
			end
		end
	end
	if count == 0 then
		workspace.Terrain:SetMaterialColor(Enum.Material[name], color)
	end
	say(`{name} is {code}, {count} pieces`)
end

local busy = false
workspace:GetAttributeChangedSignal("MapLook"):Connect(function()
	local words = string.split(workspace:GetAttribute("MapLook") or "", " ")
	-- Plugins load in every window. Only the copy that has the arena's test in it listens.
	if words[1] ~= MAP or game.PlaceId == SHARED or not workspace:GetAttribute("ArenaTrial") then
		return
	end
	workspace:SetAttribute("MapLook", nil)
	if busy then
		say("is busy")
		return
	end
	busy = true
	local began = os.clock()
	local ok, problem = xpcall(function()
		local back = function()
			lifts()
		end
		local step = ({ build = build, view = view, colors = colors, tint = tint, lifts = back })[words[2]]
		assert(step, `there is no step {words[2]}`)
		step(words[3], words[4])
	end, function(problem)
		return `{problem}\n{debug.traceback()}`
	end)
	busy = false
	print(
		`MAPLOOK {if ok then "OK" else "WRONG"} {table.concat(words, " ")}, {math.round(os.clock() - began)} s {if ok
			then ""
			else problem}`
	)
end)
print(`MAPLOOK {MAP} is there and waits`)
