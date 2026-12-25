--!nocheck
-- Test only, in the Edit session, after setup: `edit.mechs()` puts four mechs into bay 1 and the yard, for the scale, and
-- `edit.view("gate")` puts the camera there with the light that the game would have, under the sky "Clear" or the one named second.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Trial = script.Parent
local Shared = ReplicatedStorage.Shared
local Plan = require(Trial.giant_plan)
local Skies = require(Shared.Skies)
local IndoorLight = require(Shared.IndoorLight)
local V = Vector3.new

local edit = {}

-- As applySky in ArenaRotation.luau.
local function sky(name)
	local wanted = Skies.list[name]
	for _, effect in Lighting:GetChildren() do
		if effect:IsA("Sky") or effect:IsA("Atmosphere") or effect:IsA("ColorCorrectionEffect") then
			effect:Destroy()
		end
	end
	local clouds = workspace.Terrain:FindFirstChildOfClass("Clouds") or Instance.new("Clouds")
	clouds.Cover, clouds.Density, clouds.Color = wanted.clouds.cover, wanted.clouds.density, wanted.clouds.color
	clouds.Enabled, clouds.Parent = wanted.clouds.cover > 0, workspace.Terrain
	local dome = Instance.new("Sky")
	for _, side in { "Bk", "Dn", "Ft", "Lf", "Rt", "Up" } do
		dome[`Skybox{side}`] = ""
	end
	dome.Parent = Lighting
	local air = Instance.new("Atmosphere")
	air.Haze, air.Glare, air.Color, air.Decay = wanted.air.haze, wanted.air.glare, wanted.air.color, wanted.air.decay
	air.Density, air.Parent = wanted.air.density, Lighting
	local grade = Instance.new("ColorCorrectionEffect")
	grade.Contrast, grade.Saturation, grade.TintColor =
		wanted.grade.contrast, wanted.grade.saturation, wanted.grade.tint
	grade.Parent = Lighting
	Lighting.EnvironmentDiffuseScale = Skies.DIFFUSE
	Lighting.GlobalShadows = true
	return wanted, air, grade
end

function edit.view(name, skyName)
	local view = assert(require(Trial.views)(1)[name], "no such view")
	local wanted, air, grade = sky(skyName or "Clear")
	local yard = workspace.SoloYard
	local middle = yard:GetAttribute("HangarMiddle")
	local axes = Plan.axes(yard, 1, view[1] - 1)
	local eye, focus = axes * view[2], axes * view[3]
	-- As HangarLight.luau, for a player who came out of the bay that this view belongs to.
	local giant = IndoorLight.GIANT
	local inside = IndoorLight.isGiantView(eye - middle, focus - middle)
	Lighting.Ambient = if inside then giant.ambient else wanted.ambient
	Lighting.OutdoorAmbient = if inside then giant.ambient else wanted.outdoors
	Lighting.Brightness = if inside then giant.sun else wanted.sun
	Lighting.EnvironmentSpecularScale = if inside then giant.specular else Skies.SPECULAR
	Lighting.ShadowSoftness = if inside then giant.softness else 0.2
	Lighting.ExposureCompensation = Skies.EXPOSURE
	if inside then
		air.Density = 0
		grade.Enabled = false
	end
	Lighting.ClockTime, Lighting.GeographicLatitude = IndoorLight.sunOver(axes.LookVector * -1)
	local camera = workspace.CurrentCamera
	camera.CameraType = Enum.CameraType.Fixed
	camera.FieldOfView = 70
	camera.CFrame = CFrame.lookAt(eye, focus)
	camera.Focus = CFrame.new(focus)
	return `{name}: {if inside then "the bay's light" else "the yard's light"}, sun toward {Lighting:GetSunDirection()}`
end

function edit.mechs()
	local old = workspace:FindFirstChild("PlayMechs")
	if old then
		old:Destroy()
	end
	local stage = Instance.new("Model")
	stage.Name = "PlayMechs"
	stage.Parent = workspace
	local Assembly = require(game:GetService("ServerScriptService").Server.MechAssembly)
	local yard, said = workspace.SoloYard, {}
	for _, item in
		{
			{ "small", 1, 0, Plan.DOCK, 0 },
			{ "giant", 1, 250, 2300, 160 },
			{ "small", 1, -260, 1900, 200 },
			{ "small", 2, 0, 600, 20 },
			-- In its gate, where the biggest mech has the least room.
			{ "giant", 3, 0, Plan.ARENA + 190, 180 },
		}
	do
		local ok, problem = pcall(function()
			local spot = Plan.axes(yard, item[2]) * CFrame.new(item[3], 0, item[4])
			if item[4] == Plan.DOCK then
				spot = yard.HangarRing.Docks.Dock01.MechSpot.CFrame
			end
			local mech = Assembly.create(require(Trial.builds)[item[1]], spot * CFrame.Angles(0, math.rad(item[5]), 0))
			for _, part in mech:GetDescendants() do
				if part:IsA("BasePart") then
					part.Anchored = true
				end
			end
			mech.Parent = stage
			local box, size = mech:GetBoundingBox()
			table.insert(said, `{item[1]} {size}, feet at {box.Position.Y - size.Y / 2}`)
		end)
		if not ok then
			table.insert(said, `{item[1]} failed: {problem}`)
		end
	end
	return table.concat(said, "\n")
end

return edit
