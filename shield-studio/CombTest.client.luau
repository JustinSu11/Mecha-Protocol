--!strict
-- For a local copy only. Stops the effects of a shield at one age, for a still each. Set the attribute CombShow on
-- Workspace (client) to "Hit 0.1" (seconds after a hit), "Break 0.4" (seconds after the shield broke), "Big Break 0.4",
-- "Bot1" (follows that bot), "Far" (own hits 2,000 studs away), "Far other", or "" to go on. With the attribute CombPhone = true they look as on a phone.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Client = script.Parent:WaitForChild("Client")
local Bursts = require(Client:WaitForChild("Bursts")) :: any
local Shells = require(Client:WaitForChild("Shells")) :: any
local Shields = require(Client:WaitForChild("Shields")) :: any
local Tracers = require(Client:WaitForChild("Tracers")) :: any
local Parts = require(Shared:WaitForChild("Parts")) :: any
local ShotFx = require(Shared:WaitForChild("ShotFx")) :: any
local Skies = require(Shared:WaitForChild("Skies")) :: any
local mechs = workspace:WaitForChild("Mechs", math.huge) :: Instance
local shared = _G :: any

local STAGE, BIG = CFrame.new(0, 4000, 14000), CFrame.new(0, 4000, 17000)
local folder = Instance.new("Folder")
folder.Name = "CombStage"
folder.Parent = workspace
local holding: { RBXScriptConnection } = {}
local frozen: { ParticleEmitter } = {}
local run = 0

local function box(size: Vector3, at: CFrame, color: Color3, material: Enum.Material)
	local part = Instance.new("Part")
	part.Anchored = true
	part.Size, part.CFrame, part.Color, part.Material = size, at, color, material
	part.Parent = folder
end
for _, stage in { STAGE, BIG } do
	local wide = if stage == BIG then 3 else 1
	local sand, dark = Color3.fromRGB(150, 112, 82), Color3.fromRGB(58, 62, 70)
	box(Vector3.new(700 * wide, 4, 420 * wide), stage * CFrame.new(0, -2, -60 * wide), sand, Enum.Material.Sand)
	-- Dark metal behind the left half, open sky behind the right half.
	box(
		Vector3.new(400 * wide, 300 * wide, 4),
		stage * CFrame.new(-200 * wide, 150 * wide, -110 * wide),
		dark,
		Enum.Material.Metal
	)
end

-- The light of the arena, on this device only, the way ArenaRotation sets it.
local function setSky()
	local sky = Skies.list.Clear
	local function swap(effect: Instance, known: string)
		local old = Lighting:FindFirstChild(known)
		if old then
			old:Destroy()
		end
		effect.Name = known
		effect.Parent = Lighting
	end
	local clouds = workspace.Terrain:FindFirstChildOfClass("Clouds") or Instance.new("Clouds")
	clouds.Cover, clouds.Density, clouds.Color = sky.clouds.cover, sky.clouds.density, sky.clouds.color
	clouds.Enabled = true
	clouds.Parent = workspace.Terrain
	local dome = Instance.new("Sky")
	dome.SkyboxBk, dome.SkyboxDn, dome.SkyboxFt = "", "", ""
	dome.SkyboxLf, dome.SkyboxRt, dome.SkyboxUp = "", "", ""
	swap(dome, "YardSky")
	local air = Instance.new("Atmosphere")
	air.Density, air.Haze, air.Glare = sky.air.density, sky.air.haze, sky.air.glare
	air.Color, air.Decay = sky.air.color, sky.air.decay
	swap(air, "YardAir")
	local grade = Instance.new("ColorCorrectionEffect")
	grade.Contrast, grade.Saturation, grade.TintColor = sky.grade.contrast, sky.grade.saturation, sky.grade.tint
	swap(grade, "YardGrade")
	Lighting.ClockTime, Lighting.Brightness = sky.clock, sky.sun
	Lighting.Ambient, Lighting.OutdoorAmbient = sky.ambient, sky.outdoors
	Lighting.ExposureCompensation = Skies.EXPOSURE
	Lighting.EnvironmentDiffuseScale, Lighting.EnvironmentSpecularScale = Skies.DIFFUSE, Skies.SPECULAR
end

local function look(at: CFrame, view: number)
	local camera = workspace.CurrentCamera
	table.insert(
		holding,
		RunService.PreRender:Connect(function()
			camera.CameraType = Enum.CameraType.Scriptable
			camera.FieldOfView = view
			camera.CFrame = at
		end)
	)
end

local function clear()
	shared.CombAt, shared.CombHold = nil, nil
	for _, connection in holding do
		connection:Disconnect()
	end
	table.clear(holding)
	for _, emitter in frozen do
		emitter.TimeScale = 1
		emitter:Clear()
	end
	table.clear(frozen)
	for _, item in folder:GetChildren() do
		if item.Name ~= "Part" then
			item:Destroy()
		end
	end
end

local function bubbleNear(middle: Vector3): BasePart?
	local nearest: BasePart?, least = nil, 400
	for _, item in workspace:GetChildren() do
		if item:IsA("BasePart") and item.Name == "ShieldBubble" then
			local away = (item.Position - middle).Magnitude
			if away < least then
				nearest, least = item, away
			end
		end
	end
	return nearest
end

-- A hit on the side of the bubble that faces the camera, the way Hits.luau shows it.
local function hit(mech: Instance, from: Vector3, isSmall: boolean)
	local bubble = bubbleNear((mech :: Model):GetPivot().Position)
	if not bubble then
		warn(`COMB PROBLEM: {mech.Name} has no bubble`)
		return
	end
	local normal = (from - bubble.Position).Unit
	local wave = { at = bubble.Position + normal * bubble.Size.X / 2, normal = normal }
	Bursts.play("Ripple", Bursts.facing(wave.at, normal), if isSmall then 0.55 else 1, { on = bubble })
	Shields.light(mech, wave, isSmall, true)
end

local function freeze(stage: CFrame, reach: number)
	shared.CombAt = os.clock()
	for _, root in { workspace.Terrain :: Instance, mechs, workspace } do
		local items = if root == workspace then root:GetChildren() else root:GetDescendants()
		for _, item in items do
			local inside = if root == workspace and item.Name == "ShieldBubble" then item:GetChildren() else { item }
			for _, thing in inside do
				if thing:IsA("ParticleEmitter") and thing.Parent then
					local spot = thing.Parent :: any
					local at = if spot:IsA("Attachment") then spot.WorldPosition else spot.Position
					if (at - stage.Position).Magnitude <= reach then
						thing.TimeScale = 0
						table.insert(frozen, thing)
					end
				end
			end
		end
	end
	local lamps: { [PointLight]: number } = {}
	for _, item in workspace.Terrain:GetDescendants() do
		if item:IsA("PointLight") and item.Enabled then
			lamps[item] = item.Brightness
		end
	end
	table.insert(
		holding,
		RunService.PreRender:Connect(function()
			for lamp, brightness in lamps do
				lamp.Enabled, lamp.Brightness = true, brightness
			end
		end)
	)
	for _, item in workspace:GetChildren() do
		if item.Name == "EffectRing" then
			local copy = item:Clone()
			item:Destroy()
			copy.Parent = folder
		end
	end
end

local function count(names: { string }): string
	local found = {}
	for _, name in names do
		local mech = mechs:FindFirstChild(name) :: Model?
		local bubble = mech and bubbleNear(mech:GetPivot().Position)
		local tiles = 0
		for _, item in workspace:GetChildren() do
			local shows = bubble and item.Name == "ShieldTile" and (item :: any).Transparency < 1
			tiles += if shows and ((item :: any).Position - (bubble :: any).Position).Magnitude < 300 then 1 else 0
		end
		table.insert(found, `{name} {tiles} tiles, bubble {if bubble then math.round(bubble.Size.X) else 0} studs`)
	end
	return table.concat(found, ", ")
end

local function still(name: string, isBreak: boolean, isBig: boolean, isCalm: boolean, age: number, mine: number)
	local stage, names = STAGE, { "CombLeft", "CombRight" }
	if isBig then
		stage, names = BIG, { "CombBig" }
		look(stage * CFrame.lookAt(Vector3.new(60, 190, 560), Vector3.new(0, 130, 0)), 60)
	else
		look(stage * CFrame.lookAt(Vector3.new(0, 62, 260), Vector3.new(0, 44, 0)), 50)
	end
	for _, one in names do
		local mech = mechs:WaitForChild(one, 20)
		if not mech then
			warn(`COMB PROBLEM: {one} isn't here`)
			return
		end
		mech:SetAttribute("Shield", 300)
	end
	-- Whatever the last still left is gone by then.
	task.wait(2.5)
	if run ~= mine then
		return
	end
	shared.CombHold = 60
	for i, one in if isCalm then {} else names do
		local mech = mechs:FindFirstChild(one) :: Model
		local middle = mech:GetPivot().Position
		-- From the side of the camera, a little from the left and from above.
		hit(mech, middle + stage:VectorToWorldSpace(Vector3.new(-90, 110, 260)), i == 1 and not isBig)
	end
	if isBreak then
		task.wait(0.05)
		for _, one in names do
			(mechs:FindFirstChild(one) :: Instance):SetAttribute("Shield", 0)
		end
	end
	local start = os.clock()
	repeat
		RunService.PreRender:Wait()
	until os.clock() - start >= age
	local real = os.clock() - start
	freeze(stage, if isBig then 900 else 400)
	RunService.PreRender:Wait()
	print(string.format("COMB READY %s: real age %.3f, %s", name, real, count(names)))
end

-- Shots of the player's own mech that hit the stage from 2,000 studs away, again and again: a cannon's, a railgun's, a
-- blast and a mortar shell. The camera stands where a pilot's would. With `other`, a bot fires them, so nothing shows.
local function far(other: boolean, mine: number)
	local at = STAGE * CFrame.lookAt(Vector3.new(0, 130, 2000), Vector3.new(0, 60, 0))
	look(at, 70)
	local name = if other then "Bot1" else tostring(game:GetService("Players").LocalPlayer.UserId)
	local mech = mechs:FindFirstChild(name)
	local gun: BasePart? = nil
	for _, item in if mech then mech:GetChildren() else {} do
		if item:IsA("BasePart") and (Parts.jobs[item.Name] == "Cannon" or Parts.jobs[item.Name] == "MachineGun") then
			gun = item
		end
	end
	if not gun then
		warn(`COMB PROBLEM: {name} has no gun`)
		return
	end
	print(`COMB READY Far: hits 2,000 studs away, own: {Bursts.isOwn(gun)}`)
	local always = Bursts.isOwn(gun)
	while run == mine do
		local from = (at * CFrame.new(20, -40, -40)).Position
		for i, hit in { "Slug", "Rail", "Burst" } do
			local spot = (STAGE * CFrame.new(-260 + i * 130, 0, 40)).Position
			Tracers.show({ { from = from, to = spot, gun = gun } })
			local floor = Bursts.facing(spot, Vector3.yAxis)
			Bursts.show(ShotFx.hits[hit], floor, 1, { floor = floor, always = always })
		end
		local left = mechs:FindFirstChild("CombLeft")
		local bubble = left and bubbleNear((left :: Model):GetPivot().Position)
		if left and bubble then
			local normal = (at.Position - bubble.Position).Unit
			Shields.light(left, { at = bubble.Position + normal * bubble.Size.X / 2, normal = normal }, false, always)
		end
		Shells.show({ gun = gun, from = from, to = (STAGE * CFrame.new(240, 0, 60)).Position, lands = 3 }, 3)
		task.wait(1.5)
	end
end

-- Single tiles in four builds, each at three strengths, half in front of dark metal and half in front of the sky: glass
-- that is partly clear, the same glass all solid, only the edge, and the edge around a plate of Roblox's own glass.
local function tiles()
	local meshes = ReplicatedStorage:WaitForChild("ShieldMeshes") :: any
	look(STAGE * CFrame.lookAt(Vector3.new(0, 62, 130), Vector3.new(0, 60, 0)), 50)
	local colors = { Color3.fromRGB(215, 246, 255), Color3.fromRGB(60, 165, 255), Color3.fromRGB(70, 230, 235) }
	local function put(name: string, at: CFrame, size: number, color: Color3, clear: number, material: Enum.Material)
		local part = meshes[name]:Clone()
		part.Name = "Look"
		part.Anchored = true
		part.Size *= size
		part.CFrame, part.Color, part.Transparency, part.Material = at, color, clear, material
		part.Parent = folder
	end
	local neon = Enum.Material.Neon
	for row, name in { "ShieldTile", "TileSolid", "TileEdge", "Both" } do
		for side = 0, 1 do
			for i, clear in { 0.05, 0.35, 0.65 } do
				local at = STAGE
					* CFrame.new(-78 + 25 * (i - 1) + 82 * side, 108 - row * 21, 0)
					* CFrame.Angles(0.15 * i, 0.3 * i - 0.5, 0)
				if name == "Both" then
					put("TileGlass", at, 9, colors[2], math.max(clear, 0.35), Enum.Material.Glass)
					put("TileEdge", at, 9, colors[i], clear, neon)
				else
					put(name, at, 9, colors[i], clear, neon)
				end
			end
		end
	end
	print("COMB READY Tiles")
end

local function follow(name: string)
	local camera = workspace.CurrentCamera
	table.insert(
		holding,
		RunService.PreRender:Connect(function()
			local mech = mechs:FindFirstChild(name)
			local root = mech and (mech :: Model).PrimaryPart
			if not root then
				return
			end
			local nearest, best = nil :: Vector3?, math.huge
			for _, other in mechs:GetChildren() do
				local spot = other:IsA("Model") and other.PrimaryPart
				if other ~= mech and spot and (spot.Position - root.Position).Magnitude < best then
					nearest, best = spot.Position, (spot.Position - root.Position).Magnitude
				end
			end
			local target = nearest or root.Position + root.CFrame.LookVector * 100
			local way = (target - root.Position) * Vector3.new(1, 0, 1)
			way = if way.Magnitude > 1 then way.Unit else Vector3.zAxis
			local side = way:Cross(Vector3.yAxis)
			camera.CameraType = Enum.CameraType.Scriptable
			camera.FieldOfView = 70
			local from = root.Position - way * 190 + side * 70 + Vector3.yAxis * 80
			camera.CFrame = CFrame.lookAt(from, target:Lerp(root.Position, 0.5))
		end)
	)
	print(`COMB READY {name}: follows it until CombShow changes`)
end

workspace:GetAttributeChangedSignal("CombShow"):Connect(function()
	run += 1
	local mine = run
	clear()
	local wanted: any = workspace:GetAttribute("CombShow")
	if typeof(wanted) ~= "string" or wanted == "" then
		return
	end
	setSky()
	if wanted:sub(1, 3) == "Bot" then
		follow(wanted)
		return
	end
	if wanted == "Tiles" then
		tiles()
		return
	end
	if wanted == "Far" or wanted == "Far other" then
		far(wanted ~= "Far", mine)
		return
	end
	local age = tonumber(wanted:match("[%d%.]+$"))
	if not age then
		warn(`COMB PROBLEM: no age in {wanted}`)
		return
	end
	still(wanted, wanted:find("Break") ~= nil, wanted:sub(1, 3) == "Big", wanted:find("Calm") ~= nil, age, mine)
end)
-- "TileSolid" or "TileEdge" gives the tiles of the game that shape, and "ShieldTile" the first one again.
workspace:GetAttributeChangedSignal("CombTile"):Connect(function()
	local name = workspace:GetAttribute("CombTile")
	local mesh = typeof(name) == "string"
		and (ReplicatedStorage:WaitForChild("ShieldMeshes") :: any):FindFirstChild(name)
	if not mesh then
		return
	end
	local count = 0
	local loaded: any = shared.CombMeshes.ShieldTile
	loaded:ApplyMesh(mesh)
	for _, item in workspace:GetChildren() do
		if item.Name == "ShieldTile" then
			(item :: any):ApplyMesh(mesh)
			count += 1
		end
	end
	print(`COMB tiles are {name} now, {count} changed`)
end)
print("COMB ready")
