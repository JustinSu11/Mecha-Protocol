--!nocheck
-- Test tool, not game code: how much of a mech's contrast is left behind the skies' haze at each distance.
-- For Edit in haze/haze.rbxl, an empty place. Put this source in a ModuleScript in ReplicatedStorage, then:
--   local Haze = require(module)
--   Haze.build()                            once: the boards
--   print(Haze.shot("Clear", 0.08))         a sky from src/shared/Skies.luau and its haze density, or nil for today's
-- Take the picture with screen_capture right after shot(). Each board is black on its left half and white on its right
-- half, and all of them look equally big. shot() returns where to measure, as shares of the picture's width and height:
-- one line per distance with the middle of the black half and the middle of the white half.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Skies = require(ReplicatedStorage.Skies)

local Haze = {}
Haze.DISTANCES = { 100, 800, 1600, 3200, 6400, 16000 }
local EYE = Vector3.new(0, 200, 0)
local HALF = 0.04

local function place(distance, index)
	local angle = math.rad((index - (#Haze.DISTANCES + 1) / 2) * 11)
	return EYE + Vector3.new(math.tan(angle) * distance, 0, -distance)
end

function Haze.build()
	local folder = Instance.new("Folder")
	folder.Name = "HazeBoards"
	for index, distance in Haze.DISTANCES do
		for side, color in { [-1] = Color3.new(0.05, 0.05, 0.05), [1] = Color3.new(0.95, 0.95, 0.95) } do
			local board = Instance.new("Part")
			board.Anchored, board.CastShadow = true, false
			board.Material, board.Color = Enum.Material.SmoothPlastic, color
			local size = distance * HALF
			board.Size = Vector3.new(size, size * 2, math.max(size / 50, 0.2))
			board.CFrame = CFrame.new(place(distance, index) + Vector3.new(side * size / 2, 0, 0))
			board.Parent = folder
		end
	end
	folder.Parent = workspace
end

local function only(class, parent)
	for _, old in parent:GetChildren() do
		if old:IsA(class) then
			old:Destroy()
		end
	end
	local new = Instance.new(class)
	new.Parent = parent
	return new
end

function Haze.shot(name, density)
	local sky = Skies.list[name]
	Lighting.ClockTime, Lighting.GeographicLatitude = sky.clock, 29
	Lighting.Brightness, Lighting.ExposureCompensation = sky.sun, Skies.EXPOSURE
	Lighting.Ambient, Lighting.OutdoorAmbient = sky.ambient, sky.outdoors
	Lighting.EnvironmentDiffuseScale, Lighting.EnvironmentSpecularScale = Skies.DIFFUSE, Skies.SPECULAR
	local air = only("Atmosphere", Lighting)
	air.Density, air.Haze, air.Glare = density or sky.air.density, sky.air.haze, sky.air.glare
	air.Color, air.Decay = sky.air.color, sky.air.decay
	local grade = only("ColorCorrectionEffect", Lighting)
	grade.Contrast, grade.Saturation, grade.TintColor = sky.grade.contrast, sky.grade.saturation, sky.grade.tint
	local clouds = only("Clouds", workspace.Terrain)
	clouds.Cover, clouds.Density, clouds.Color = sky.clouds.cover, sky.clouds.density, sky.clouds.color
	settings().Rendering.EditQualityLevel = Enum.QualityLevel.Level21
	local camera = workspace.CurrentCamera
	camera.FieldOfView = 70
	camera.CFrame = CFrame.lookAt(EYE, EYE - Vector3.zAxis)
	task.wait(3)
	local lines = {}
	for index, distance in Haze.DISTANCES do
		local side = Vector3.new(distance * HALF / 2, 0, 0)
		local black = camera:WorldToViewportPoint(place(distance, index) - side)
		local white = camera:WorldToViewportPoint(place(distance, index) + side)
		local view = camera.ViewportSize
		table.insert(
			lines,
			string.format(
				"%d studs: black %.4f %.4f, white %.4f %.4f",
				distance,
				black.X / view.X,
				black.Y / view.Y,
				white.X / view.X,
				white.Y / view.Y
			)
		)
	end
	return table.concat(lines, "\n")
end

return Haze
