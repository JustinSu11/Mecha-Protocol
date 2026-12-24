--!nocheck
-- Test tool for the "bright" pictures, not game code. Works in a LOCAL COPY of the place only.
-- Put this source in a ModuleScript in ReplicatedStorage and require it from execute_luau (Edit). Then:
--   local Shots = require(module)
--   Shots.mechs()                    once: puts the three test mechs in the arena
--   Shots.shot("Clear", "A")         a preset by name (or the preset folder itself), and a camera
--   Shots.shot({ base = "Clear", attributes = { Brightness = 4 }, YardAir = { Density = 0.1 },
--       YardGrade = { Contrast = 0.05 }, Lighting = { ExposureCompensation = 0.4 } }, "A")
-- shot() waits 3 seconds for the sky to settle. Take the picture with screen_capture right after it.
-- Camera E is in the hangar and needs Play, because HangarLight only runs on a player's device:
--   on the Client, once:   Shots.hangar()
--   on the Server:         Shots.applySky(game.ServerStorage.ScrapyardKit.Skies.Clear) task.wait(3)
-- The mech at the dock is the one Studio gives a new test player. The game picks a dock by itself, so the camera goes by
-- the mech. The first pictures were taken at Dock20: eye (-1888.352, 6, -3031.085), look (-1856.555, 45, -3156.521).
local Lighting = game:GetService("Lighting")
local ServerStorage = game:GetService("ServerStorage")

local Shots = {}

-- The game never sets the field of view of the mech camera, so it has Roblox's 70 degrees.
Shots.FIELD_OF_VIEW = 70
Shots.SETTLE = 3
Shots.QUALITY = Enum.QualityLevel.Level21

-- Where the middle of each mech stands on the ground. They face +X, toward camera A and away from the sun.
-- `coat` is palette numbers for Primary, Secondary, Accent, Effects. 0 is the part's own color.
Shots.spots = {
	{ name = "Unpainted", at = Vector3.new(-640, 0, -2040) },
	{ name = "RedWhite", at = Vector3.new(-640, 0, -1920), coat = { 18, 25, 18, 0 } }, -- Signal Red, Showroom White
	{ name = "NearlyBlack", at = Vector3.new(-640, 0, -2160), coat = { 26, 3, 3, 0 } }, -- Pitch Black, Soot. In the shade
}

Shots.cameras = {
	-- 70 studs over the ground, the mechs ahead, looking toward the sun
	A = CFrame.lookAt(Vector3.new(-410, 132, -2040), Vector3.new(-645, 112, -2040)),
	-- the same mechs from the other side, sun behind the camera
	B = CFrame.lookAt(Vector3.new(-870, 132, -2040), Vector3.new(-645, 112, -2040)),
	-- 70 studs over the ground, long view across the arena
	C = CFrame.lookAt(Vector3.new(-800, 323, 2400), Vector3.new(0, 250, 0)),
	-- 400 studs up, looking down 30 degrees over the yard
	D = CFrame.new(0, 400, 2900) * CFrame.Angles(math.rad(-30), 0, 0),
	-- behind the window of Airlock01, at cockpit height, looking out
	F = CFrame.lookAt(Vector3.new(0, 72, 3245), Vector3.new(0, 72, 0)),
}

-- The same steps as applySky in src/server/ArenaRotation.luau.
function Shots.applySky(preset)
	local replacements = {}
	for _, name in { "YardSky", "YardAir", "YardGrade" } do
		table.insert(replacements, preset[name]:Clone())
	end
	local cover = preset:GetAttribute("CloudCover")
	local clouds = workspace.Terrain:FindFirstChild("YardClouds") or Instance.new("Clouds")
	clouds.Name = "YardClouds"
	clouds.Cover = cover
	clouds.Density = preset:GetAttribute("CloudDensity")
	clouds.Color = preset:GetAttribute("CloudColor")
	clouds.Enabled = cover > 0
	clouds.Parent = workspace.Terrain
	for _, effect in replacements do
		local old = Lighting:FindFirstChild(effect.Name)
		if old then
			old:Destroy()
		end
		effect.Parent = Lighting
	end
	Lighting.ClockTime = preset:GetAttribute("ClockTime")
	Lighting.Brightness = preset:GetAttribute("Brightness")
	Lighting.Ambient = preset:GetAttribute("Ambient")
	Lighting.OutdoorAmbient = preset:GetAttribute("OutdoorAmbient")
	workspace.GlobalWind = preset:GetAttribute("Wind")
	-- prepareBreak does this right after applySky, and HangarLight reads it.
	workspace.SoloYard.Arena.Layout:SetAttribute("Sky", preset.Name)
end

-- Settings of Lighting that no preset has. shot() puts them back before each picture.
local usual = {
	ExposureCompensation = 0.18,
	EnvironmentDiffuseScale = 0.35,
	EnvironmentSpecularScale = 0.52,
	ShadowSoftness = 0.28,
}

local function presetOf(sky)
	local skies = ServerStorage.ScrapyardKit.Skies
	if typeof(sky) == "Instance" then
		return sky
	elseif typeof(sky) == "string" then
		return skies[sky]
	end
	local preset = skies[sky.base]:Clone()
	for name, value in sky.attributes or {} do
		preset:SetAttribute(name, value)
	end
	for _, child in { "YardSky", "YardAir", "YardGrade" } do
		for name, value in sky[child] or {} do
			preset[child][name] = value
		end
	end
	return preset
end

function Shots.aim(cameraName)
	local camera = workspace.CurrentCamera
	camera.CameraType = Enum.CameraType.Scriptable
	camera.FieldOfView = Shots.FIELD_OF_VIEW
	camera.CFrame = Shots.cameras[cameraName]
	camera.Focus = camera.CFrame * CFrame.new(0, 0, -200)
end

function Shots.shot(sky, cameraName)
	settings().Rendering.QualityLevel = Shots.QUALITY
	settings().Rendering.EditQualityLevel = Shots.QUALITY
	for name, value in usual do
		Lighting[name] = value
	end
	Shots.applySky(presetOf(sky))
	if typeof(sky) == "table" then
		for name, value in sky.Lighting or {} do
			Lighting[name] = value
		end
	end
	Shots.aim(cameraName)
	task.wait(Shots.SETTLE)
	return `{if typeof(sky) == "table" then sky.base else tostring(sky)} {cameraName} ready`
end

-- Camera E, on the Client in Play. Pilot's eye height, 91 studs beside the player's own mech and 92 toward the arena.
function Shots.hangar()
	local mech = workspace.Mechs:FindFirstChild(tostring(game.Players.LocalPlayer.UserId))
	local at = mech:GetPivot().Position
	local floor = Vector3.new(at.X, 0, at.Z)
	local out = floor.Unit
	local side = Vector3.yAxis:Cross(out)
	local look = floor + Vector3.new(0, 45, 0)
	local view = CFrame.lookAt(floor + side * 91 - out * 92 + Vector3.new(0, 6, 0), look)
	settings().Rendering.QualityLevel = Shots.QUALITY
	-- Every frame, because the game's own camera would take it back.
	game:GetService("RunService"):BindToRenderStep("BrightE", Enum.RenderPriority.Last.Value, function()
		local camera = workspace.CurrentCamera
		camera.CameraType = Enum.CameraType.Scriptable
		camera.FieldOfView = Shots.FIELD_OF_VIEW
		camera.CFrame = view
		camera.Focus = CFrame.new(look)
	end)
	return view
end

-- Bot build 2: legs, cannon, machine gun and two fists, 91 studs tall, real part models only.
function Shots.mechs()
	local old = workspace:FindFirstChild("BrightMechs")
	if old then
		old:Destroy()
	end
	local MechAssembly = require(game.ServerScriptService.Server.MechAssembly)
	local list = require(game.ServerScriptService.Server.BotBuilds).list
	local folder = Instance.new("Folder")
	folder.Name = "BrightMechs"
	for _, spot in Shots.spots do
		local build = {}
		for index, part in list[2] do
			build[index] = table.clone(part)
			build[index].paint = spot.coat
		end
		local from = Vector3.new(spot.at.X, 900, spot.at.Z)
		local ground = assert(workspace:Raycast(from, Vector3.new(0, -1300, 0)), "No ground").Position
		local mech = MechAssembly.create(build, CFrame.lookAt(ground, ground + Vector3.xAxis))
		mech.Name = spot.name
		mech:PivotTo(mech:GetPivot() - Vector3.new(0, 2, 0))
		for _, item in mech:GetDescendants() do
			if item:IsA("BasePart") then
				item.Anchored = true
			end
		end
		mech.Parent = folder
	end
	folder.Parent = workspace
	return folder
end

return Shots
