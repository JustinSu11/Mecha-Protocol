--!strict
-- Keeps the hangar equally bright on every sky, on this player's device only. It goes by the camera and not by the
-- pilot, who stays in the hangar while the mech fights. The arena keeps the light of its sky.
-- Build mode has its own light, also the same on every sky.
-- The sun goes out indoors, because at low graphics quality it shines straight through the roof.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local IndoorLight = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("IndoorLight"))

local HangarLight = {}

-- The sky's haze and tint would still color the mech in build mode. This turns them off there, and back on after.
local function clearAir(thickness: { [Atmosphere]: number }, building: boolean)
	local air, grade = Lighting:FindFirstChild("YardAir"), Lighting:FindFirstChild("YardGrade")
	if grade and grade:IsA("ColorCorrectionEffect") then
		grade.Enabled = not building
	end
	if air and air:IsA("Atmosphere") then
		if building then
			thickness[air] = thickness[air] or air.Density
			air.Density = 0
		elseif thickness[air] then
			air.Density = thickness[air]
		end
	end
	if not building then
		table.clear(thickness)
	end
end

function HangarLight.start()
	local yard = assert(workspace:WaitForChild("SoloYard", math.huge)) :: Model
	local arena = assert(yard:WaitForChild("Arena", math.huge))
	local layout = assert(arena:WaitForChild("Layout", math.huge))
	local outdoorExposure = Lighting.ExposureCompensation
	local outdoorAmbient = Lighting.Ambient
	local outdoorSun = Lighting.Brightness
	local outdoorSides = Lighting.OutdoorAmbient
	local outdoorClock = Lighting.ClockTime
	-- What this script last wrote. Anything else is a new sky from the server.
	local writtenAmbient, writtenSun = outdoorAmbient, outdoorSun
	local writtenSides, writtenClock = outdoorSides, outdoorClock
	local wasBuilding = false
	local thickness: { [Atmosphere]: number } = {}
	local blend = 0

	RunService.RenderStepped:Connect(function(seconds)
		-- A crate film has its own light (FilmStage). It puts everything back before this goes on.
		if Lighting:GetAttribute("FilmStage") then
			return
		end
		local camera = workspace.CurrentCamera
		local apothem = yard:GetAttribute("ArenaApothem")
		-- The yard's own pivot is wrong here, because the part it goes by isn't loaded on this device.
		local middle = yard:GetAttribute("Middle")
		if not camera or typeof(apothem) ~= "number" or typeof(middle) ~= "Vector3" then
			return
		end
		if Lighting.Ambient ~= writtenAmbient then
			outdoorAmbient = Lighting.Ambient
		end
		if Lighting.Brightness ~= writtenSun then
			outdoorSun = Lighting.Brightness
		end
		if Lighting.OutdoorAmbient ~= writtenSides then
			outdoorSides = Lighting.OutdoorAmbient
		end
		if Lighting.ClockTime ~= writtenClock then
			outdoorClock = Lighting.ClockTime
		end
		local isIndoors =
			IndoorLight.isIndoorView(camera.CFrame.Position - middle, camera.Focus.Position - middle, apothem)
		blend = IndoorLight.step(blend, isIndoors, seconds)
		local sky = layout:GetAttribute("Sky")
		local stops = if typeof(sky) == "string" then IndoorLight.stops(sky) else 0
		Lighting.Ambient = outdoorAmbient:Lerp(IndoorLight.AMBIENT, blend)
		Lighting.Brightness = outdoorSun * (1 - blend)
		Lighting.ExposureCompensation = outdoorExposure + stops * blend
		local building = workspace:FindFirstChild("BuilderStage") ~= nil
		if building then
			local light = IndoorLight.WORKSHOP
			Lighting.Ambient = light.ambient
			Lighting.Brightness = light.sun
			Lighting.ExposureCompensation = outdoorExposure + light.stops
		end
		if building or wasBuilding then
			Lighting.OutdoorAmbient = if building then IndoorLight.WORKSHOP.outdoorAmbient else outdoorSides
			Lighting.ClockTime = if building then IndoorLight.WORKSHOP.clock else outdoorClock
			clearAir(thickness, building)
		end
		wasBuilding = building
		writtenAmbient, writtenSun = Lighting.Ambient, Lighting.Brightness
		writtenSides, writtenClock = Lighting.OutdoorAmbient, Lighting.ClockTime
	end)
end

return HangarLight
