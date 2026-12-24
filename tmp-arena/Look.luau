--!nocheck
-- For the test copy only: hides today's dressing, sets a bright sky, checks the lift places and stands the camera where
-- the preview pictures were taken from.
local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local ServerScriptService = game:GetService("ServerScriptService")
local ServerStorage = game:GetService("ServerStorage")

local Look = {}

-- Where the camera stands and what it looks at, in studs from the middle of the yard, and how wide it sees in degrees.
local VIEWS = {
	air = { from = Vector3.new(-1500, 2500, 3900), at = Vector3.new(150, 0, -100), wide = 50 },
	over = { from = Vector3.new(-1150, 470, 330), at = Vector3.new(400, 90, -230), wide = 66 },
	low = { from = Vector3.new(-640, 102, 640), at = Vector3.new(0, 130, 0), wide = 70 },
	giant = { from = Vector3.new(-900, 900, 900), at = Vector3.new(0, 120, 0), wide = 60 },
	gully = { from = Vector3.new(-420, 60, 40), at = Vector3.new(0, 70, 30), wide = 72 },
	road = { from = Vector3.new(-690, 118, -930), at = Vector3.new(-690, 270, -1700), wide = 70 },
	flats = { from = Vector3.new(-330, 109, 2420), at = Vector3.new(-930, 150, 1900), wide = 70 },
	ring = { from = Vector3.new(2660, 91, 1100), at = Vector3.new(2560, 150, -300), wide = 66 },
	pit = { from = Vector3.new(1430, 155, -1330), at = Vector3.new(900, -190, -1990), wide = 74 },
}

-- Moves what stands in the arena today out of the way. Nothing is deleted.
function Look.clear(yard)
	local aside = Instance.new("Folder")
	aside.Name = "OldDressing"
	for _, child in yard.Arena:GetChildren() do
		if child.Name ~= "Shafts" and child.Name ~= "ModuleSlots" and child.Name ~= "LiftPads" then
			child.Parent = aside
		end
	end
	aside.Parent = ServerStorage
	print("moved aside", #aside:GetChildren(), "groups")
end

-- The Clear sky of src/shared/Skies.luau on the branch feat/bright-skies (83cb068).
function Look.light()
	Lighting.ClockTime = 13.6
	Lighting.Brightness = 3.6
	Lighting.Ambient = Color3.fromRGB(200, 194, 188)
	Lighting.OutdoorAmbient = Color3.fromRGB(222, 216, 210)
	Lighting.ExposureCompensation = 0.5
	Lighting.EnvironmentDiffuseScale = 0.6
	Lighting.EnvironmentSpecularScale = 0.4
	for _, effect in Lighting:GetChildren() do
		if effect:IsA("PostEffect") then
			effect.Enabled = false
		elseif effect:IsA("Atmosphere") then
			effect:Destroy()
		end
	end
	local air = Instance.new("Atmosphere")
	air.Name = "TestAir"
	air.Density, air.Haze, air.Glare = 0.16, 0.5, 0
	air.Color, air.Decay = Color3.fromRGB(242, 228, 210), Color3.fromRGB(200, 184, 170)
	air.Parent = Lighting
	local grade = Instance.new("ColorCorrectionEffect")
	grade.Name = "TestGrade"
	grade.Contrast, grade.Saturation, grade.TintColor = -0.05, 0.16, Color3.fromRGB(255, 250, 248)
	grade.Parent = Lighting
end

-- Hides or shows today's lifts, which the game takes off the map when it starts. Pictures should not show them.
function Look.hideLifts(yard, isHidden)
	local spawns = yard:FindFirstChild("SpawnPoints") or ServerStorage:FindFirstChild("SpawnPoints")
	spawns.Parent = if isHidden then ServerStorage else yard
end

-- Makes the 32 lifts and their shafts twice as wide, for mechs of up to 330 studs.
function Look.bigLifts(yard)
	assert(not yard:GetAttribute("BigLifts"), "the lifts are big already")
	local done = 0
	for _, lift in yard.SpawnPoints:GetChildren() do
		local platform = lift.Platform
		local top = platform.Position + Vector3.yAxis * platform.Size.Y / 2
		for _, shaft in yard.Arena.Shafts:GetChildren() do
			local gap = shaft:GetBoundingBox().Position - platform.Position
			if Vector3.new(gap.X, 0, gap.Z).Magnitude < 20 then
				for _, model in { lift, shaft } do
					local from = model:GetPivot()
					model:ScaleTo(model:GetScale() * 2)
					model:PivotTo(from.Rotation + top + (from.Position - top) * 2)
				end
				done += 1
				break
			end
		end
	end
	yard:SetAttribute("LiftDepth", 352)
	yard:SetAttribute("BigLifts", true)
	local one = yard.SpawnPoints:GetChildren()[1].Platform
	print(`{done} lifts are twice as wide now: {one.Size}, top at {one.Position.Y + one.Size.Y / 2}`)
end

-- Stands one roll of the wrecks on the ten sites, the way ArenaRotation does it: the module and its quarter turns.
local ROLL = {
	{ "CoolingTower", 3 },
	{ "ContainerYard", 0 },
	{ "CrushedCars", 0 },
	{ "BucketWheel", 0 },
	{ "Smelter", 0 },
	{ "TowerBlock", 3 },
	{ "TankFarm", 3 },
	{ "ShipHull", 2 },
	{ "CraneYard", 0 },
	{ "RadarDish", 0 },
}
function Look.roll(yard)
	local Map = require(script.Parent.Map)
	local old = yard.Arena:FindFirstChild("Layout")
	if old then
		old:Destroy()
	end
	local layout = Instance.new("Folder")
	layout.Name = "Layout"
	layout:SetAttribute("Sky", "Clear")
	for index, choice in ROLL do
		local module = ServerStorage.ScrapyardKit.Modules[choice[1]]:Clone()
		module.Name = string.format("Slot%02d", index)
		module:SetAttribute("Slot", index)
		module:SetAttribute("ModuleId", choice[1])
		module:SetAttribute("QuarterTurns", choice[2])
		module:PivotTo(yard:GetPivot() * CFrame.new(Map.sites[index]) * CFrame.Angles(0, choice[2] * math.pi / 2, 0))
		module.Parent = layout
	end
	layout.Parent = yard.Arena
end

-- How much stands in the arena.
function Look.count(yard)
	local meshes, solids = 0, 0
	for _, part in yard.Arena:GetDescendants() do
		if part:IsA("MeshPart") then
			meshes += 1
		elseif part:IsA("BasePart") and part.CanCollide then
			solids += 1
		end
	end
	print(`in the arena: {meshes} meshes, {solids} solid shapes`)
end

-- How many of the 32 pads the game's own code takes for a lift of today's size and one of 360 studs.
function Look.lifts(yard)
	local LiftSites = require(ServerScriptService.Server.LiftSites)
	Look.hideLifts(yard, true)
	for _, half in { Vector3.new(90, 96, 90), Vector3.new(180, 176, 180) } do
		local sites = LiftSites.find(yard, half)
		local pads = 0
		for _, pad in CollectionService:GetTagged("LiftPad") do
			for _, site in sites do
				local gap = site.Position - pad.Position
				if pad:IsDescendantOf(yard) and Vector3.new(gap.X, 0, gap.Z).Magnitude < 2 then
					pads += 1
					break
				end
			end
		end
		print(`lift {half.X * 2} studs wide: {#sites} places, {pads} of them on the 32 pads`)
	end
	Look.hideLifts(yard, false)
end

-- Compares the ground at the pads and the wreck sites with the plan, and looks for parts that lie over the pit.
function Look.measure(yard)
	local Map = require(script.Parent.Map)
	local middle = yard:GetPivot().Position
	local only = RaycastParams.new()
	only.FilterType = Enum.RaycastFilterType.Include
	only.FilterDescendantsInstances = { workspace.Terrain }
	require(script.Parent.Ground).compare(yard, 5000)
	local worst = 0
	for _, list in { Map.lifts, Map.sites } do
		for _, at in list do
			local hit = workspace:Raycast(middle + Vector3.new(at.X, 900, at.Z), Vector3.yAxis * -1300, only)
			local off = if hit then hit.Position.Y - middle.Y - at.Y else math.huge
			if math.abs(off) > 1 then
				print(`off by {off} at {at}`)
			end
			worst = math.max(worst, math.abs(off))
		end
	end
	print("worst height error at pads and sites", worst)
	local pit = Map.sites[4]
	for _, part in
		workspace:GetPartBoundsInBox(CFrame.new(middle + Vector3.new(pit.X, -90, pit.Z)), Vector3.new(400, 170, 400))
	do
		print("in the pit:", part:GetFullName(), part.Position, part.Size)
	end
	-- Just outside and just inside an opening.
	for _, out in { 3230, 3190, 3000 } do
		local hit = workspace:Raycast(middle + Vector3.new(60, 100, out), Vector3.yAxis * -300)
		print(
			"ground at the first opening,",
			out,
			"from the middle:",
			hit and hit.Position.Y,
			hit and hit.Instance:GetFullName()
		)
	end
end

-- A view by its name, or site 1 to 10 from the way in that the plan gives it.
function Look.at(name)
	local view = VIEWS[name]
	if typeof(name) == "number" then
		local Map = require(script.Parent.Map)
		local site = Map.sites[name]
		local out = Map.views[name]
		view = { from = site + out, at = site + Vector3.new(0, 95, 0), wide = 66 }
	end
	local camera = workspace.CurrentCamera
	local size = camera.ViewportSize
	camera.CameraType = Enum.CameraType.Scriptable
	camera.FieldOfView = math.deg(2 * math.atan(math.tan(math.rad(view.wide / 2)) * size.Y / size.X))
	camera.CFrame = CFrame.lookAt(view.from, view.at)
	camera.Focus = CFrame.new(view.at)
end

return Look
