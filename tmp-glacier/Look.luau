--!nocheck
-- For the test copy only: hides today's dressing, sets a bright sky, checks the lift places and stands the camera where
-- the preview pictures were taken from.
local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local ServerScriptService = game:GetService("ServerScriptService")
local ServerStorage = game:GetService("ServerStorage")

local Look = {}

-- Where the camera stands and what it looks at: across and along in studs from the middle of the yard, with the height
-- over the ground there between them, and how wide it sees in degrees.
local VIEWS = {
	hero = { from = Vector3.new(-378, 120, 3160), at = Vector3.new(-169, 307, 2182), wide = 66 },
	play = { from = Vector3.new(2225, 130, -3750), at = Vector3.new(2347, 118, -2757), wide = 68 },
	scale = { from = Vector3.new(-595, 9, 185), at = Vector3.new(345, 127, -157), wide = 68 },
	air = { from = Vector3.new(0, 6625, 11375), at = Vector3.new(0, 0, 1250), wide = 47 },
	road = { from = Vector3.new(6500, 112, -1600), at = Vector3.new(5529, -259, -1361), wide = 70 },
	edge = { from = Vector3.new(5750, 150, 750), at = Vector3.new(7700, 425, 2500), wide = 76 },
	over = { from = Vector3.new(-2875, 425, 875), at = Vector3.new(1000, 200, -625), wide = 66 },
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

-- Takes today's hangar, which stands inside the new ring, and everything around it out of the way. Nothing is deleted.
function Look.hangarAway(yard)
	local aside = Instance.new("Folder")
	aside.Name = "OldHangar"
	for _, child in yard:GetChildren() do
		if child.Name ~= "Arena" and child.Name ~= "SpawnPoints" then
			child.Parent = aside
		end
	end
	aside.Parent = ServerStorage
	print("moved aside", #aside:GetChildren(), "groups of the hangar")
end

-- Two blocks in the size of mechs, 100 and 330 studs, to judge the rocks by.
function Look.blocks(yard)
	for _, item in { { 1900, -1250, 100 }, { 2250, -1150, 330 } } do
		local block = Instance.new("Part")
		block.Name = "SizeBlock"
		block.Anchored = true
		block.Size = Vector3.one * item[3]
		block.Color = if item[3] > 200 then Color3.fromRGB(40, 90, 200) else Color3.fromRGB(200, 40, 30)
		block.Position = Look.over(yard, Vector3.new(item[1], item[3] / 2, item[2]))
		block.Parent = yard.Arena
	end
end

-- A place given as across, height over the ground and along.
function Look.over(yard, at)
	local only = RaycastParams.new()
	only.FilterType = Enum.RaycastFilterType.Include
	only.FilterDescendantsInstances = { workspace.Terrain }
	local middle = yard:GetPivot().Position
	local hit = workspace:Raycast(middle + Vector3.new(at.X, 1700, at.Z), Vector3.yAxis * -2600, only)
	return Vector3.new(middle.X + at.X, (if hit then hit.Position.Y else middle.Y) + at.Y, middle.Z + at.Z)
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
	air.Density, air.Haze, air.Glare = 0.07, 0.2, 0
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
	local shafts = yard.Arena:FindFirstChild("Shafts") or ServerStorage:FindFirstChild("Shafts")
	shafts.Parent = if isHidden then ServerStorage else yard.Arena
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
				-- The yellow arrows on the floor point to the mech's left in today's map. They should point ahead.
				local paint = platform:FindFirstChild("DeckPaint", true)
				if paint and not paint:FindFirstChild("Turned") then
					local turned = Instance.new("Frame")
					turned.Name = "Turned"
					turned.BackgroundTransparency = 1
					turned.Size = UDim2.fromScale(1, 1)
					turned.AnchorPoint = Vector2.new(0.5, 0.5)
					turned.Position = UDim2.fromScale(0.5, 0.5)
					turned.Rotation = 90
					for _, item in paint:GetChildren() do
						if item:IsA("GuiObject") then
							item.Parent = turned
						end
					end
					turned.Parent = paint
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
	{ "ShipHull", 3 },
	{ "Smelter", 3 },
	{ "ContainerYard", 3 },
	{ "CoolingTower", 0 },
	{ "TowerBlock", 1 },
	{ "TrainWreck", 0 },
	{ "RobotWreck", 3 },
	{ "BucketWheel", 2 },
	{ "CraneYard", 0 },
	{ "TankFarm", 3 },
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
		module:PivotTo(
			yard:GetPivot()
				* CFrame.new(Map.sites[index])
				* CFrame.Angles(0, math.rad(Map.turns[index]) + choice[2] * math.pi / 2, 0)
		)
		module.Parent = layout
	end
	layout.Parent = yard.Arena
end

-- Puts another module on one site, for a look at the two that a roll leaves out.
function Look.swap(yard, index, name)
	local layout = yard.Arena.Layout
	local old = layout:FindFirstChild(string.format("Slot%02d", index))
	local module = ServerStorage.ScrapyardKit.Modules[name]:Clone()
	module.Name = old.Name
	module:SetAttribute("Slot", index)
	module:SetAttribute("ModuleId", name)
	module:PivotTo(old:GetPivot())
	old:Destroy()
	module.Parent = layout
	return module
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
			local hit = workspace:Raycast(middle + Vector3.new(at.X, 1700, at.Z), Vector3.yAxis * -2600, only)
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
	for _, out in { 8030, 7990, 7700 } do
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

-- Where the camera of a view stands, what it looks at and how wide it sees: a view by its name, or site 1 to 10 from the
-- way in that the plan gives it.
function Look.view(yard, name)
	local view = VIEWS[name]
	if typeof(name) == "number" then
		local site = require(script.Parent.Map).sites[name]
		-- From the side of the arena's middle, where most mechs come from.
		local way = Vector3.new(-site.X, 0, -site.Z).Unit * 1050
		view = {
			from = Vector3.new(site.X + way.X, 100, site.Z + way.Z),
			at = Vector3.new(site.X, 240, site.Z),
			wide = 66,
		}
	end
	return Look.over(yard, view.from), Look.over(yard, view.at), view.wide
end

function Look.at(name)
	local from, at, wide = Look.view(workspace.SoloYard, name)
	local camera = workspace.CurrentCamera
	local size = camera.ViewportSize
	camera.CameraType = Enum.CameraType.Scriptable
	camera.FieldOfView = math.deg(2 * math.atan(math.tan(math.rad(wide / 2)) * size.Y / size.X))
	camera.CFrame = CFrame.lookAt(from, at)
	camera.Focus = CFrame.new(at)
	Look.sharp(workspace.SoloYard, require(script.Parent.Make)())
end

-- Gives each wreck the copy of its pictures that fits how far it is from the camera, because pictures in memory have no
-- mipmaps. `root` holds the wrecks that show, and `made` is what Make gave. Uploaded pictures won't need this.
local PIXELS_PER_STUD = { crowd = 8.9, screen = 1.5 } -- the sheet of the wrecks has 256 pixels on 35 studs
function Look.sharp(root, made)
	local camera = workspace.CurrentCamera
	local from, size = camera.CFrame.Position, camera.ViewportSize
	local atOne = size.Y / (2 * math.tan(math.rad(camera.FieldOfView / 2))) -- pixels on the screen for a stud, one stud away
	local changed = 0
	for _, part in root:GetDescendants() do
		local paint = part:IsA("MeshPart") and made.paints[part.Name]
		if paint then
			local at, half = part.CFrame:PointToObjectSpace(from), part.Size / 2
			local near = Vector3.new(
				math.max(math.abs(at.X) - half.X, 0),
				math.max(math.abs(at.Y) - half.Y, 0),
				math.max(math.abs(at.Z) - half.Z, 0)
			).Magnitude
			-- A quarter into the part, so a long wall isn't all as sharp as its nearest corner.
			local far = math.max(near + part.Size.Magnitude / 4, 1)
			local level = math.log((PIXELS_PER_STUD[paint] or 7.3) * far / atOne, 2)
			local pick = math.clamp(math.round(level) + 1, 1, #made.levels)
			if part:GetAttribute("Level") ~= pick then
				part:SetAttribute("Level", pick)
				local old = part:FindFirstChildOfClass("SurfaceAppearance")
				if old then
					old:Destroy()
				end
				made.levels[pick][paint]:Clone().Parent = part
				changed += 1
			end
		end
	end
	return changed
end

return Look
