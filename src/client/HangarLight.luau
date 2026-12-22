--!strict
-- Keeps the hangar equally bright on every sky, on this player's device only. It goes by the camera and not by the
-- pilot, who stays in the hangar while the mech fights. The arena keeps the light of its sky.
-- The sun goes out indoors, because at low graphics quality it shines straight through the roof.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local IndoorLight = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("IndoorLight"))

local HangarLight = {}

function HangarLight.start()
	local yard = assert(workspace:WaitForChild("SoloYard", math.huge)) :: Model
	local arena = assert(yard:WaitForChild("Arena", math.huge))
	local layout = assert(arena:WaitForChild("Layout", math.huge))
	local outdoorExposure = Lighting.ExposureCompensation
	local outdoorAmbient = Lighting.Ambient
	local outdoorSun = Lighting.Brightness
	-- What this script last wrote. Anything else is a new sky from the server.
	local writtenAmbient, writtenSun = outdoorAmbient, outdoorSun
	local blend = 0

	RunService.RenderStepped:Connect(function(seconds)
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
		local isIndoors =
			IndoorLight.isIndoorView(camera.CFrame.Position - middle, camera.Focus.Position - middle, apothem)
		blend = IndoorLight.step(blend, isIndoors, seconds)
		local sky = layout:GetAttribute("Sky")
		local stops = if typeof(sky) == "string" then IndoorLight.stops(sky) else 0
		Lighting.Ambient = outdoorAmbient:Lerp(IndoorLight.AMBIENT, blend)
		Lighting.Brightness = outdoorSun * (1 - blend)
		Lighting.ExposureCompensation = outdoorExposure + stops * blend
		writtenAmbient, writtenSun = Lighting.Ambient, Lighting.Brightness
	end)
end

return HangarLight
