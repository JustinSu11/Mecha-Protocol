--!nocheck
-- Test only, never part of the game. A plugin that puts the reworked first arena into a copy of the test arena, in Edit, with
-- meshes that are not uploaded yet: Studio builds them in its memory, and they are gone when the window closes. It uploads
-- nothing and saves nothing. The way it works is from the kit of the seven other maps (tmp/map-look). kit.py packs it. Set the
-- attribute ArenaLook of Workspace:
-- "build"              takes away the arena that stands there and builds the new one, about 15 minutes
-- "view <name>"        light, wrecks, mechs, small things, grass and the camera of one picture (critic.luau)
-- "sky <n>"            tries another light: 1 is the one in the code
-- "level <1 or 21>"    the graphics quality of the Edit window
-- Each run ends with a line ALOOK OK or ALOOK WRONG.
local AssetService = game:GetService("AssetService")
local CollectionService = game:GetService("CollectionService")
local EncodingService = game:GetService("EncodingService")
local HttpService = game:GetService("HttpService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")
local ServerStorage = game:GetService("ServerStorage")

local HERE = script.Parent
-- The game's own place, which this never touches.
local SHARED = 125952188173765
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
	print(`ALOOK {line}`)
end

-- The meshes of this map, built in memory. The same as wreck_upload.luau does before it uploads one.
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
			local face = mesh:AddTriangle(points[a], points[b], points[c])
			mesh:SetFaceNormals(face, { normals[a], normals[b], normals[c] })
			mesh:SetFaceUVs(face, { uvs[a], uvs[b], uvs[c] })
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

-- A picture that isn't uploaded.
local function painted(name)
	local packed = EncodingService:Base64Decode(buffer.fromstring(text(name)))
	local image = AssetService:CreateEditableImage({ Size = Vector2.new(1024, 1024) })
	image:WritePixelsBuffer(
		Vector2.zero,
		Vector2.new(1024, 1024),
		EncodingService:DecompressBuffer(packed, Enum.CompressionAlgorithm.Zstd)
	)
	return Content.fromObject(image)
end

-- The crushed cars have a picture sheet of their own (auto_ paints), which isn't uploaded yet. Set on the looks before wrecks.luau
-- copies them, so every car, also those in the kit of the places, has it.
local function cars(looks)
	local color, normal, count = painted("cars_color"), painted("cars_normal"), 0
	for paint, look in looks do
		if string.find(paint, "^auto_") then
			look.ColorMapContent, look.NormalMapContent = color, normal
			count += 1
		end
	end
	say(`{count} paints of cars have their new picture`)
end

-- The lifts' floor and lids and the sand on them. In the game they are twice as large.
local function plates(yard)
	local floor, sand, count = painted("plate"), { painted("sand1"), painted("sand2") }, 0
	local first = require(HERE.lift_plates)(yard, 1, { 2, 3 })
	for _, item in yard:GetDescendants() do
		if item:IsA("Decal") and item.Name == "LiftPlate" then
			item.ColorMapContent = floor
			count += 1
		elseif item:IsA("Decal") and item.Name == "Sand" and item.Parent.Name == "LiftSand" then
			item.ColorMapContent = sand[tonumber(string.match(item.Texture, "%d+$")) - 1]
		end
	end
	say(`{first} lifts and {count} plates in all have their new picture`)
end

-- The people in the stands: the new picture, or the uploaded one, which was made for smaller people.
local fans, crowdNew, crowdOld = {}, nil, nil
local function crowd(which)
	for _, look in fans do
		look.ColorMapContent = if which == "old" then crowdOld else crowdNew
	end
	say(`{#fans} stands show the {which} crowd`)
end

-- The new pictures of the big screens, which aren't uploaded either.
local function screens(arena, ids)
	local pictures, count = {}, 0
	for index = 1, 4 do
		pictures[tostring(ids[`StadiumScreen{index}`])] = painted(`screen{index}`)
	end
	crowdNew, crowdOld = painted("crowd"), Content.fromAssetId(ids.StadiumCrowd)
	table.clear(fans)
	for _, look in arena:GetDescendants() do
		if look:IsA("SurfaceAppearance") and string.match(look.ColorMap, "%d+$") == tostring(ids.StadiumCrowd) then
			table.insert(fans, look)
		end
	end
	crowd("new")
	for _, look in arena:GetDescendants() do
		local picture = look:IsA("SurfaceAppearance") and pictures[string.match(look.ColorMap, "%d+$")]
		if picture then
			local part = look.Parent
			look:Destroy()
			part.TextureContent = picture
			part.Color, part.Material = Color3.new(1, 1, 1), Enum.Material.SmoothPlastic
			count += 1
		end
	end
	say(`{count} screens show the new pictures`)
end

local function clear()
	for _, item in workspace:GetChildren() do
		if item.Name == "LookCast" or string.match(item.Name, "SmallThings$") then
			item:Destroy()
		end
	end
end

-- The wrecks of one match, as in the critic's pictures.
local rolled
local function roll(name)
	if rolled == name then
		return
	end
	local arena = workspace.SoloYard.Arena
	local old = arena:FindFirstChild("Layout")
	if old then
		old:Destroy()
	end
	local layout = Instance.new("Model")
	layout.Name = "Layout"
	layout:SetAttribute("Sky", "Clear")
	for index, choice in require(HERE.critic).rolls[name] do
		local module = ServerStorage.ScrapyardKit.Modules[choice[1]]:Clone()
		module.Name = string.format("Slot%02d", index)
		module:SetAttribute("Slot", index)
		module:SetAttribute("ModuleId", choice[1])
		module:PivotTo(
			CFrame.new(arena:GetAttribute("Middle") + require(HERE.Map).sites[index]) * CFrame.Angles(0, choice[2], 0)
		)
		module.Parent = layout
		-- What lies on the way to this wreck, as in ArenaRotation.luau.
		local ways = ServerStorage.ScrapyardKit.Trails:FindFirstChild(module.Name)
		local way = ways and ways:FindFirstChild(choice[1])
		if way then
			way:Clone().Parent = module
		end
	end
	layout.Parent = arena
	rolled = name
end

local function build()
	local yard = workspace.SoloYard
	local arena = yard.Arena
	assert(arena:GetAttribute("Middle"), "the first arena doesn't stand in this file")
	assert(not ServerStorage:FindFirstChild("ArenaBefore"), "the old arena is still kept, set MechaArena to done first")
	for _, name in { "SmallThings", "GroundCover" } do
		local old = ReplicatedStorage:FindFirstChild(name)
		if old then
			old:Destroy()
		end
	end
	local list, ids = HttpService:JSONDecode(text("list")), HttpService:JSONDecode(text("ids"))
	local meshes, looks, far = require(HERE.wreck_assets)(list, ids, nil, own())
	cars(looks)
	say("all meshes are there")
	clear()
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
	plates(yard)
	say(`ground written in {math.round(os.clock() - began)} s`)
	ground.compare(yard, 3000)
	local wrecks = require(HERE.wrecks)(list, meshes, looks, far)
	say(`{wrecks.kit()} kinds of wrecks, {wrecks.small()} small things, {wrecks.landmarks(yard)} pieces`)
	say(`{wrecks.trails(yard)} groups lie on the ways to the places`)
	screens(arena, ids)
	rolled = nil
	roll("a")
	require(HERE.CoverClient).start()
	task.spawn(require(HERE.BeamsClient).start)
end

-- The sky of the game in clear weather (ArenaRotation.luau), from the module `Skies` in this plugin, or one of the trials.
local tried = 1
local function light()
	local Skies = require(HERE.Skies)
	local sky = table.clone(Skies.list.Clear)
	sky.air, sky.grade = table.clone(sky.air), table.clone(sky.grade)
	for key, value in require(HERE.tries)[tried] do
		local group, inner = string.match(key, "^(%a+)%.(%a+)$")
		if group then
			sky[group][inner] = value
		else
			sky[key] = value
		end
	end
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
	say(`the sun stands toward {Lighting:GetSunDirection()}`)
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

-- The bot with the most different parts of those about as tall as a usual mech: a block with legs shows nothing of the game.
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
local function bodyFor()
	local folder = ServerStorage:FindFirstChild("PilotLooks")
	local look = folder and folder:GetChildren()[1]
	if look then
		return look:Clone()
	end
	local suit = Instance.new("HumanoidDescription")
	for _, name in { "Torso", "LeftArm", "RightArm", "LeftLeg", "RightLeg" } do
		suit[name .. "Color"] = Color3.fromRGB(224, 110, 30)
	end
	suit.HeadColor = Color3.fromRGB(217, 162, 124)
	return Players:CreateHumanoidModelFromDescriptionAsync(suit, Enum.HumanoidRigType.R15)
end
local function mechs(plan)
	local Server = ServerScriptService.Server
	local MechAssembly, BotBuilds = require(Server.MechAssembly), require(Server.BotBuilds)
	local cast = Instance.new("Folder")
	cast.Name = "LookCast"
	local function standing(one)
		local at = groundAt(one[1], one[2])
		return CFrame.lookAt(at, at + V(one[3], 0, one[4]))
	end
	for index, one in plan.mechs do
		local coat = BotBuilds.COATS[(index + 2) % #BotBuilds.COATS + 1]
		local mech = MechAssembly.create(
			BotBuilds.painted(BotBuilds.list[usualBot(MechAssembly, BotBuilds)], coat),
			standing(one) - V(0, 2, 0)
		)
		mech.PrimaryPart.Anchored = true
		mech.Parent = cast
		say(`a mech of {math.round(mech:GetExtentsSize().Y)} studs`)
	end
	for _, one in plan.pilots do
		local body = bodyFor()
		body.Name = "ScenePilot"
		local at = standing(one)
		body:PivotTo(at)
		local box, size = body:GetBoundingBox()
		body:PivotTo(body:GetPivot() + Vector3.yAxis * (at.Position.Y - box.Position.Y + size.Y / 2))
		body:FindFirstChild("HumanoidRootPart").Anchored = true
		body.Parent = cast
	end
	cast.Parent = workspace
end

-- In the game all lifts leave the map when the server starts, and in a match each comes up on a place of its own, turned like the
-- frame there, and the lid that lay on it goes away (Lifts.luau, ArenaLaunch.luau). In Edit they still stand where the map was
-- built, not turned, so every lid had a second plate under it. Here only the lift under a mech of the picture is up.
local taken = {}
local function lifts(plan)
	local yard = workspace.SoloYard
	local arena = yard.Arena
	local middle = arena:GetAttribute("Middle")
	for item, home in taken do
		item.Parent = home.parent
		item:PivotTo(home.at)
	end
	table.clear(taken)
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
		lid.LiftSand.Sand.Transparency = 0
	end
	local up = 0
	for _, lift in yard.SpawnPoints:GetChildren() do
		local platform = lift:FindFirstChild("Platform")
		if not platform then
			continue
		end
		local at = platform.Position
		local function flat(other)
			return Vector3.new(other.X - at.X, 0, other.Z - at.Z).Magnitude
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
		-- Worked out once: the platform is a part of the lift, so it's already turned when the shaft's turn comes.
		local from = CFrame.new(at) * platform.CFrame.Rotation
		local to = if pad then CFrame.new(at) * pad.CFrame.Rotation else from
		for _, item in { lift, shaft } do
			taken[item] = { parent = item.Parent, at = item:GetPivot() }
			if isUp and pad then
				item:PivotTo(to * from:ToObjectSpace(item:GetPivot()))
			else
				item.Parent = nil
			end
		end
		if isUp and pad then
			up += 1
			for _, lid in lids do
				if flat(lid.Position) < 60 then
					lid.Transparency = 1
					lid.LiftPlate.Transparency = 1
					lid.LiftSand.Sand.Transparency = 1
				end
			end
		end
	end
	say(`{up} lifts are up`)
end

-- The dark patches under mechs far away (src/client/FarShadows.luau), which only runs in Play.
local function shades(from)
	local FarShadow, Footprint = require(HERE.FarShadow), require(HERE.Footprint)
	local cast, sun = workspace:FindFirstChild("LookCast"), Lighting:GetSunDirection()
	local only, count = RaycastParams.new(), 0
	only.FilterDescendantsInstances = { cast }
	only.RespectCanCollide = true
	for _, mech in cast:GetChildren() do
		if mech.Name == "ScenePilot" or not mech:IsA("Model") then
			continue
		end
		local box, size = mech:GetBoundingBox()
		local strength = FarShadow.strength((box.Position - from).Magnitude, 0)
		local hit = workspace:Raycast(box.Position, -sun * 1400, only)
		if strength == 0 or not hit or workspace:Raycast(box.Position, sun * 900, only) then
			continue
		end
		local along = V(-sun.X, 0, -sun.Z).Unit
		local wide, long = FarShadow.size(size, sun)
		local function ground(way)
			local under = workspace:Raycast(hit.Position + way + V(0, 150, 0), V(0, -300, 0), only)
			return under and under.Position
		end
		local far, aside = along * long * FarShadow.CORE / 2, along:Cross(Vector3.yAxis) * wide * FarShadow.CORE / 2
		local at, up = FarShadow.lie(hit.Position, hit.Normal, ground(far), ground(-far), ground(aside), ground(-aside))
		local part, picture = Instance.new("Part"), Instance.new("Decal")
		part.Name, part.Transparency, part.Anchored, part.CastShadow = "FarShadow", 1, true, false
		part.CanCollide, part.CanTouch, part.CanQuery = false, false, false
		part.Size, part.CFrame = V(wide, long, 0.1), Footprint.frame(at, up, along)
		picture.Face, picture.Texture = Enum.NormalId.Back, require(HERE.FxImages).Ember
		picture.Color3, picture.Transparency = Color3.fromRGB(10, 12, 20), 1 - FarShadow.DARK * strength
		picture.Parent = part
		part.Parent = cast
		count += 1
	end
	say(`{count} mechs far away have a dark patch under them`)
end

-- The tool that takes the pictures leaves out signs that are always on top. So a copy of each stands right in front of the camera, at
-- the same spot of the picture.
local function signs(camera)
	local old = workspace:FindFirstChild("LookSigns")
	if old then
		old:Destroy()
	end
	local folder, count = Instance.new("Folder"), 0
	folder.Name = "LookSigns"
	for _, board in workspace:GetDescendants() do
		if not board:IsA("BillboardGui") or not board.AlwaysOnTop or not board.Enabled then
			continue
		end
		local holder = board.Adornee or board.Parent
		if not holder:IsA("BasePart") and not holder:IsA("Attachment") then
			continue
		end
		local spot = (if holder:IsA("Attachment") then holder.WorldPosition else holder.Position)
			+ board.StudsOffsetWorldSpace
			+ camera.CFrame:VectorToWorldSpace(board.StudsOffset)
		local way = spot - camera.CFrame.Position
		if way:Dot(camera.CFrame.LookVector) <= 0 or way.Magnitude > board.MaxDistance then
			continue
		end
		local part, copy = Instance.new("Part"), board:Clone()
		part.Anchored, part.CanCollide, part.CanQuery, part.Transparency = true, false, false, 1
		part.Size = V(0.05, 0.05, 0.05)
		-- The next place's sign is in front of the others, as in the game.
		part.Position = camera.CFrame.Position + way * ((8 + 0.05 * count) / way:Dot(camera.CFrame.LookVector))
		copy.StudsOffset, copy.StudsOffsetWorldSpace = Vector3.zero, Vector3.zero
		copy.AlwaysOnTop, copy.LightInfluence, copy.Adornee, copy.MaxDistance = false, 0, part, math.huge
		copy.Parent = part
		part.Parent = folder
		count += 1
	end
	folder.Parent = workspace
	say(`{count} signs have a copy in front of the camera`)
end

-- A first idea of the frame rate, long before the test in Play: this build has no simpler shapes for far away, so it's the worst case.
local function speed()
	local stats = game:GetService("Stats")
	local frames, began, gpu, cpu = 0, os.clock(), 0, 0
	while os.clock() - began < 2 do
		game:GetService("RunService").Heartbeat:Wait()
		frames += 1
		gpu += stats.RenderGPUFrameTime
		cpu += stats.RenderCPUFrameTime
	end
	say(
		string.format(
			"speed %.0f frames a second, GPU %.4f, CPU %.4f, %d draw calls, %d triangles, shadows %d calls, %d triangles",
			frames / (os.clock() - began),
			gpu / frames,
			cpu / frames,
			stats.SceneDrawcallCount,
			stats.SceneTriangleCount,
			stats.ShadowsDrawcallCount,
			stats.ShadowsTriangleCount
		)
	)
end

local function view(name)
	local plan = assert(require(HERE.critic).views[name], `there is no view {name}`)
	clear()
	light()
	roll(plan.roll)
	local middle = workspace.SoloYard.Arena:GetAttribute("Middle")
	local from, at = middle + plan.from, middle + plan.at
	from = V(from.X, math.max(from.Y, groundAt(plan.from.X, plan.from.Z).Y + 5), from.Z)
	lifts(plan)
	local count = furnish(from)
	local ok, problem = pcall(mechs, plan)
	if not ok then
		say(`the mechs or pilots can't stand up: {problem}`)
	end
	local camera = workspace.CurrentCamera
	local size = camera.ViewportSize
	camera.CameraType = Enum.CameraType.Scriptable
	camera.FieldOfView = math.deg(2 * math.atan(math.tan(math.rad(plan.wide / 2)) * size.Y / size.X))
	camera.CFrame = CFrame.lookAt(from, at)
	camera.Focus = CFrame.new(at)
	local shaded, wrong = pcall(shades, from)
	if not shaded then
		say(`no dark patches: {wrong}`)
	end
	local before = workspace:FindFirstChild("LookSigns")
	if before then
		before:Destroy()
	end
	task.wait(6)
	signs(camera)
	task.wait(0.5)
	local cover = workspace:FindFirstChild("GroundCover")
	say(
		`shows {name} with {count} small things and {if cover then #cover:GetChildren() else 0} patches, {size.X} x {size.Y}`
	)
	speed()
end

local function sky(number)
	tried = tonumber(number)
	assert(require(HERE.tries)[tried], `there is no light {number}`)
	light()
end

local function level(number)
	settings().Rendering.EditQualityLevel = Enum.QualityLevel[string.format("Level%02d", tonumber(number))]
end

local busy = false
workspace:GetAttributeChangedSignal("ArenaLook"):Connect(function()
	local words = string.split(workspace:GetAttribute("ArenaLook") or "", " ")
	-- Plugins load in every window. Only the copy that has the arena's test in it listens.
	if words[1] == "" or game.PlaceId == SHARED or not workspace:GetAttribute("ArenaTrial") then
		return
	end
	workspace:SetAttribute("ArenaLook", nil)
	if busy then
		say("is busy")
		return
	end
	busy = true
	local began = os.clock()
	local ok, problem = xpcall(function()
		local step = ({ build = build, view = view, sky = sky, level = level, crowd = crowd })[words[1]]
		assert(step, `there is no step {words[1]}`)
		step(words[2])
	end, function(problem)
		return `{problem}\n{debug.traceback()}`
	end)
	busy = false
	print(
		`ALOOK {if ok then "OK" else "WRONG"} {table.concat(words, " ")}, {math.round(os.clock() - began)} s {if ok
			then ""
			else problem}`
	)
end)
print("ALOOK is there and waits")
