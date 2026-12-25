--!nocheck
-- For the test copy only: sets a bright sky and stands the camera where the preview pictures were taken from.
local Lighting = game:GetService("Lighting")
local ServerStorage = game:GetService("ServerStorage")

local Look = {}

-- The middle of the arena, which stands beside the hangar.
local function middleOf(yard)
	return yard.Arena:GetAttribute("Middle")
end

-- Where the camera stands and what it looks at: across and along in studs from the middle of the arena, with the height
-- over the ground there between them, and how wide it sees in degrees.
local VIEWS = {
	air = { from = Vector3.new(-3750, 6200, 9750), at = Vector3.new(375, 0, -250), wide = 50 },
	over = { from = Vector3.new(-2875, 420, 825), at = Vector3.new(1000, 200, -575), wide = 66 },
	low = { from = Vector3.new(-1600, 100, 1600), at = Vector3.new(0, 300, 0), wide = 70 },
	giant = { from = Vector3.new(-2250, 1700, 2250), at = Vector3.new(0, 300, 0), wide = 60 },
	gully = { from = Vector3.new(-1050, 100, 100), at = Vector3.new(0, 200, 75), wide = 72 },
	road = { from = Vector3.new(-1725, 100, -2325), at = Vector3.new(-1725, 200, -4250), wide = 70 },
	flats = { from = Vector3.new(-825, 100, 6050), at = Vector3.new(-2325, 200, 4750), wide = 70 },
	ring = { from = Vector3.new(6650, 100, 2750), at = Vector3.new(6400, 200, -750), wide = 66 },
	pit = { from = Vector3.new(3575, 250, -3325), at = Vector3.new(2250, 60, -4975), wide = 74 },
	rock = { from = Vector3.new(1500, 95, -1350), at = Vector3.new(2900, 300, -1550), wide = 70 },
	edge = { from = Vector3.new(5600, 160, 900), at = Vector3.new(7760, 420, 2600), wide = 76 },
	mechs = { from = Vector3.new(1300, 330, -150), at = Vector3.new(2900, 200, -1500), wide = 70 },
}

-- A place given as across, height over the ground and along.
function Look.over(yard, at)
	local only = RaycastParams.new()
	only.FilterType = Enum.RaycastFilterType.Include
	only.FilterDescendantsInstances = { workspace.Terrain }
	local middle = middleOf(yard)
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

-- Stands one roll of the wrecks on the ten sites, the way ArenaRotation does it: the module and its quarter turns.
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
local function put(yard, list, turn)
	local Map = require(script.Parent.Map)
	local old = yard.Arena:FindFirstChild("Layout")
	if old then
		old:Destroy()
	end
	local layout = Instance.new("Model")
	layout.Name = "Layout"
	layout:SetAttribute("Sky", "Clear")
	for index, choice in list do
		local module = ServerStorage.ScrapyardKit.Modules[choice[1]]:Clone()
		module.Name = string.format("Slot%02d", index)
		module:SetAttribute("Slot", index)
		module:SetAttribute("ModuleId", choice[1])
		if turn == math.pi / 2 then
			module:SetAttribute("QuarterTurns", choice[2])
		end
		module:PivotTo(CFrame.new(middleOf(yard) + Map.sites[index]) * CFrame.Angles(0, choice[2] * turn, 0))
		module.Parent = layout
	end
	layout.Parent = yard.Arena
end
function Look.roll(yard)
	put(yard, ROLL, math.pi / 2)
end
-- The wrecks as in the critic's drawings, turned by any angle.
function Look.critic(yard, list)
	put(yard, list, 1)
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
end

return Look
