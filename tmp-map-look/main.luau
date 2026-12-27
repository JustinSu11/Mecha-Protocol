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
-- "<map> swap <material> <material> <piece> ..."  makes pieces of another material: "crevasse swap Plastic Slate Shards TreeCrystal"
--                      changes every piece whose name starts like that
-- "fairground water <material> <color> <how clear the ripples are>"  another water, such as "fairground water Neon #123a46 0.55"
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
					lid.LiftSand.Sand.Transparency = 1
				end
			end
		end
	end
	say(`{up} lifts are up`)
end

-- The new pictures of the big screens, which aren't uploaded either. The shared plugin has them.
local function screens(arena, ids, calm)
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
			look.ColorMapContent = calm or crowd.TextureContent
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

-- A picture that waits in the shared pieces.
local function painted(name)
	return assert(ServerStorage[SHELF]:FindFirstChild(name), `the shared pieces have no {name}`).TextureContent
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

-- The lifts' floor and lids and the sand on them.
local function plates(yard, dust)
	local floor, sand, count = painted("plate"), { painted("sand1"), painted("sand2") }, 0
	local first = require(HERE.lift_plates)(yard, 1, { 2, 3 }, dust)
	for _, item in yard:GetDescendants() do
		if item:IsA("Decal") and item.Name == "LiftPlate" then
			item.ColorMapContent = floor
			count += 1
		elseif item:IsA("Decal") and (item.Name == "LiftSand" or item.Parent.Name == "LiftSand") then
			item.ColorMapContent = sand[tonumber(string.match(item.Texture, "%d+$")) - 1]
		end
	end
	say(`{first} lifts and {count} plates in all have their new picture`)
end

-- A picture of 1024 x 1024 from one of the long texts, for as long as the file is open.
local function picture(name)
	local size = Vector2.new(1024, 1024)
	local image = AssetService:CreateEditableImage({ Size = size })
	local packed = EncodingService:Base64Decode(buffer.fromstring(text(name)))
	image:WritePixelsBuffer(
		Vector2.zero,
		size,
		EncodingService:DecompressBuffer(packed, Enum.CompressionAlgorithm.Zstd)
	)
	return Content.fromObject(image)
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
		for name, part in
			{
				screen1 = "StadiumScreen1",
				screen2 = "StadiumScreen2",
				screen3 = "StadiumScreen3",
				screen4 = "StadiumScreen4",
				crowd = "StadiumCrowd",
				cars_color = "cars_color",
				cars_normal = "cars_normal",
				plate = "plate",
				sand1 = "sand1",
				sand2 = "sand2",
			}
		do
			local holder = Instance.new("MeshPart")
			holder.Name, holder.TextureContent, holder.Parent = part, picture(name), shelf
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
	if HERE:FindFirstChild("crust") then
		local crust = picture("crust")
		for _, item in arena.Pools:GetDescendants() do
			if item.Name == "Crust" then
				item.ColorMapContent = crust
			end
		end
	end
	plates(yard, Color3.fromHex(list.colors.dust))
	say(`ground written in {math.round(os.clock() - began)} s`)
	ground.compare(yard, 3000)
	local wrecks = require(HERE.wrecks)(list, meshes, looks, far)
	cars(looks)
	say(`{wrecks.kit()} kinds of wrecks, {wrecks.small()} small things, {wrecks.landmarks(yard)} pieces`)
	wrecks.trails(yard) -- takes those of the first arena away: these maps have stops of their own on the ways
	if HERE:FindFirstChild("dry_dock_horizon") then
		say(require(HERE.dry_dock_horizon)(arena, meshes.HorizonTalus))
	end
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
	-- The crowd in blocks of one color, which only maps 2 to 8 have.
	local calm = if HERE:FindFirstChild("crowd") then picture("crowd") else nil
	local ok, problem = pcall(screens, arena, ids, calm)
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
	local isShaded, wrong = pcall(shades, from)
	if not isShaded then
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

local function swap(from, to, ...)
	local count = 0
	for _, item in workspace.SoloYard.Arena:GetDescendants() do
		if item:IsA("MeshPart") and item.Material == Enum.Material[from] then
			for _, name in { ... } do
				if string.find(item.Name, name, 1, true) == 1 or string.find(item.Parent.Name, name, 1, true) == 1 then
					item.Material = Enum.Material[to]
					count += 1
					break
				end
			end
		end
	end
	assert(count > 0, `no piece of {from} has such a name`)
	say(`{count} pieces are {to} now`)
end

local function water(material, code, clear)
	local ripples, count = picture("ripples"), 0
	for _, tile in workspace.SoloYard.Arena.Pools:GetChildren() do
		if not tile:IsA("BasePart") then
			continue
		end
		if tile:FindFirstChild("Crust") then
			tile.Crust:Destroy()
		end
		tile.Material, tile.Color = Enum.Material[material], Color3.fromHex(code)
		tile.MaterialVariant = if material == "Metal" then "ArenaPool" else ""
		local look, at = Instance.new("Texture"), tile.Position
		look.Name, look.Face, look.ColorMapContent = "Crust", Enum.NormalId.Top, ripples
		look.Color3, look.Transparency = Color3.fromRGB(170, 215, 220), tonumber(clear)
		look.StudsPerTileU, look.StudsPerTileV = 240, 240
		look.OffsetStudsU = (tile.Size.X / 2 - at.X) % 240
		look.OffsetStudsV = (tile.Size.Z / 2 - at.Z) % 240
		look.Parent = tile
		count += 1
	end
	say(`{count} tiles of water are {material} {code}`)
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
		local step = ({
			build = build,
			view = view,
			colors = colors,
			tint = tint,
			lifts = back,
			swap = swap,
			water = water,
		})[words[2]]
		assert(step, `there is no step {words[2]}`)
		step(table.unpack(words, 3))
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
