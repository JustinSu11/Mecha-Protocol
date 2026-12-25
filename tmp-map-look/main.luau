--!nocheck
-- Test only, never part of the game. A plugin that puts one of the seven new maps into a copy of the test arena, in Edit, with
-- meshes that are not uploaded yet: Studio builds them in its memory, and they are gone when the window closes. It uploads
-- nothing and saves nothing. kit.py packs it. Set the attribute MapLook of Workspace:
-- "<map> build"        takes away the arena that stands there and builds this map, about 15 minutes
-- "<map> view <name>"  light, mechs, small things and the camera of one picture: lift0, lift4 ... lift28, hero, place, air
-- "<map> tint <material> <color>"  tries another color, such as "dry_dock tint Concrete #a8a297": of a ground, or of
--                      the rock in a piece: "dry_dock tint NeedlesEye #c9a68c"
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
local CORNER = 24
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
		for index = 1, item.corners do
			local at = item.at + (index - 1) * CORNER
			local function float(k)
				return buffer.readf32(blob, at + k)
			end
			local function small(k)
				return buffer.readi8(blob, at + k)
			end
			points[index] = mesh:AddVertex(V(float(0), float(4), float(8)))
			normals[index] = mesh:AddNormal(V(small(12), small(13), small(14)).Unit)
			uvs[index] = mesh:AddUV(Vector2.new(float(16), float(20)))
		end
		local start = item.at + item.corners * CORNER
		for index = 0, item.triangles - 1 do
			local function corner(k)
				return buffer.readu16(blob, start + index * 6 + k * 2) + 1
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

local function clear()
	for _, item in workspace:GetChildren() do
		if item.Name == "LookCast" or string.match(item.Name, "SmallThings$") then
			item:Destroy()
		end
	end
end

local function build()
	local yard = workspace.SoloYard
	local arena = yard.Arena
	assert(arena:GetAttribute("Middle"), "the first arena doesn't stand in this file")
	assert(not ServerStorage:FindFirstChild("ArenaBefore"), "the old arena is still kept, set MechaArena to done first")
	local list, ids = HttpService:JSONDecode(text("list")), HttpService:JSONDecode(text("ids"))
	local meshes, looks, far = require(HERE.wreck_assets)(list, ids, MAP, own())
	say("all meshes are there")
	clear()
	for _, name in { "Landmarks", "Layout", "Pools" } do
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
local function mechs(places)
	local Server = ServerScriptService.Server
	local MechAssembly, BotBuilds = require(Server.MechAssembly), require(Server.BotBuilds)
	if not usual then
		-- The bot closest to 100 studs, the usual size.
		local closest = math.huge
		for index, plan in BotBuilds.list do
			local mech = MechAssembly.create(plan, CFrame.identity)
			local off = math.abs(mech:GetExtentsSize().Y - 100)
			mech:Destroy()
			if off < closest then
				closest, usual = off, index
			end
		end
	end
	local cast = Instance.new("Folder")
	cast.Name = "LookCast"
	for index, one in places do
		local at = groundAt(one[1], one[2])
		local way = V(math.cos(math.rad(one[3])), 0, -math.sin(math.rad(one[3])))
		local coat = BotBuilds.COATS[(index + 1) % #BotBuilds.COATS + 1]
		local mech = MechAssembly.create(
			BotBuilds.painted(BotBuilds.list[usual], coat),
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
	task.wait(4)
	say(`shows {name} with {count} small things and {#plan.mechs} mechs, {size.X} x {size.Y}`)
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
		local step = ({ build = build, view = view, colors = colors, tint = tint })[words[2]]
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
