--!strict
-- Keeps the hangar equally bright on every sky, on this player's device only. It goes by the camera and not by the
-- pilot, who stays in the hangar while the mech fights. The arena keeps the light of its sky.
-- Build mode has its own light, also the same on every sky.
-- The sun goes out indoors, because at low graphics quality it shines straight through the roof. The bays for mechs of 33
-- cubes get a sun of their own instead, which is meant to shine through.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local IndoorLight = require(Shared:WaitForChild("IndoorLight"))
local Skies = require(Shared:WaitForChild("Skies"))

local HangarLight = {}

-- How much of the light of the hangar is turned down, from 0 to 1, such as around a crate that opens.
local dimmed = 0
function HangarLight.dim(share: number)
	dimmed = share
end

-- The sky's haze and tint would still color the hangar and build mode. `share` is how much of them shows: 1 in the arena
-- and 0 indoors. Every new sky brings a new haze and a new tint, so what the server set is read from each once.
local lastAir: Atmosphere?, density = nil, 0
local lastGrade: ColorCorrectionEffect?, contrast, saturation, tint = nil, 0, 0, Color3.new(1, 1, 1)
local function showWeather(share: number)
	local air, grade = Lighting:FindFirstChild("YardAir"), Lighting:FindFirstChild("YardGrade")
	if air and air:IsA("Atmosphere") then
		if air ~= lastAir then
			lastAir, density = air, air.Density
		end
		air.Density = density * share
	end
	if grade and grade:IsA("ColorCorrectionEffect") then
		if grade ~= lastGrade then
			lastGrade, contrast, saturation, tint = grade, grade.Contrast, grade.Saturation, grade.TintColor
		end
		grade.Contrast = contrast * share
		grade.Saturation = saturation * share
		grade.TintColor = Color3.new(1, 1, 1):Lerp(tint, share)
	end
end

function HangarLight.start()
	local yard = assert(workspace:WaitForChild("SoloYard", math.huge)) :: Model
	local outdoorAmbient = Lighting.Ambient
	local outdoorSun = Lighting.Brightness
	local outdoorSides = Lighting.OutdoorAmbient
	local outdoorClock = Lighting.ClockTime
	local outdoorLatitude = Lighting.GeographicLatitude
	-- No sky changes this one.
	local outdoorSoftness = Lighting.ShadowSoftness
	-- What this script last wrote. Anything else is a new sky from the server.
	local writtenAmbient, writtenSun = outdoorAmbient, outdoorSun
	local writtenSides, writtenClock = outdoorSides, outdoorClock
	local writtenLatitude = outdoorLatitude
	local blend = 0
	local sunShare: number, sunOver: Vector3? = 1, nil

	RunService.RenderStepped:Connect(function(seconds)
		local camera = workspace.CurrentCamera
		-- The film of a crate has light of its own, and puts back what was there.
		if not camera or workspace:FindFirstChild("CrateFilm") then
			return
		end
		local eye, focus = camera.CFrame.Position, camera.Focus.Position
		local isIndoors, isGiant = false, false
		-- The map sets it once the whole ring has bays for mechs of 33 cubes, to the middle of the yard inside the ring.
		local yardMiddle = yard:GetAttribute("HangarMiddle")
		if typeof(yardMiddle) == "Vector3" then
			eye, focus, isGiant = eye - yardMiddle, focus - yardMiddle, true
			isIndoors = IndoorLight.isGiantView(eye, focus)
		else
			local apothem = yard:GetAttribute("ArenaApothem")
			-- The yard's own pivot is wrong here, because the part it goes by isn't loaded on this device.
			local middle = yard:GetAttribute("Middle")
			if typeof(apothem) ~= "number" or typeof(middle) ~= "Vector3" then
				return
			end
			isIndoors = IndoorLight.isIndoorView(eye - middle, focus - middle, apothem)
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
		if Lighting.GeographicLatitude ~= writtenLatitude then
			outdoorLatitude = Lighting.GeographicLatitude
		end
		blend = IndoorLight.step(blend, isIndoors, seconds)
		local isBuilding = workspace:FindFirstChild("BuilderStage") ~= nil

		local ambient, sides = outdoorAmbient, outdoorSides
		local sun, stops = outdoorSun, 0
		local clock, latitude = outdoorClock, outdoorLatitude
		local specular, softness = Skies.SPECULAR, outdoorSoftness
		if isBuilding then
			local light = IndoorLight.WORKSHOP
			ambient, sides = light.ambient, light.outdoorAmbient
			sun, stops, clock = light.sun, light.stops, light.clock
		elseif isGiant then
			local light = IndoorLight.GIANT
			local isHome = IndoorLight.isHome(focus)
			if isHome ~= (sunOver ~= nil) then
				-- The arenas are far away, so the view was cut from one place to the other and nothing needs to fade.
				blend, sunShare = if isIndoors then 1 else 0, 1
				sunOver = if isHome then IndoorLight.outward(focus) else nil
			elseif sunOver then
				local goal = if isIndoors then IndoorLight.outward(focus) else sunOver
				sunShare, sunOver = IndoorLight.moveSun(sunShare, sunOver, goal, seconds)
			end
			ambient = outdoorAmbient:Lerp(light.ambient, blend)
			sides = outdoorSides:Lerp(light.ambient, blend)
			sun = math.lerp(outdoorSun, light.sun, blend) * sunShare
			specular = math.lerp(Skies.SPECULAR, light.specular, blend)
			softness = math.lerp(outdoorSoftness, light.softness, blend)
			if sunOver then
				clock, latitude = IndoorLight.sunOver(sunOver)
			end
		else
			ambient = outdoorAmbient:Lerp(IndoorLight.AMBIENT, blend)
			sun = outdoorSun * (1 - blend)
			stops = IndoorLight.STOPS * blend
		end
		Lighting.Ambient = ambient:Lerp(Color3.new(), dimmed)
		Lighting.OutdoorAmbient = sides:Lerp(Color3.new(), dimmed)
		-- The sun is so strong that a third of it still makes the floor white, so it goes down faster than the rest.
		Lighting.Brightness = sun * (1 - dimmed) ^ 2
		Lighting.ExposureCompensation = Skies.EXPOSURE + stops
		Lighting.ClockTime = clock
		Lighting.GeographicLatitude = latitude
		Lighting.EnvironmentSpecularScale = specular
		Lighting.ShadowSoftness = softness
		showWeather(if isBuilding then 0 else 1 - blend)
		writtenAmbient, writtenSun = Lighting.Ambient, Lighting.Brightness
		writtenSides, writtenClock = Lighting.OutdoorAmbient, Lighting.ClockTime
		writtenLatitude = Lighting.GeographicLatitude
	end)
end

return HangarLight
