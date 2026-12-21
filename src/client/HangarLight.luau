--!strict
-- Keeps the hangar equally bright on every sky, on this player's device only. It goes by the camera and not by the
-- pilot, who stays in the hangar while the mech fights. The arena keeps the light of its sky.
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
	-- What this script last wrote. Anything else is a new sky from the server.
	local written = outdoorAmbient
	local blend = 0

	RunService.RenderStepped:Connect(function(seconds)
		local camera = workspace.CurrentCamera
		local apothem = yard:GetAttribute("ArenaApothem")
		if not camera or typeof(apothem) ~= "number" then
			return
		end
		if Lighting.Ambient ~= written then
			outdoorAmbient = Lighting.Ambient
		end
		local offset = camera.CFrame.Position - yard:GetPivot().Position
		blend = IndoorLight.step(blend, IndoorLight.isInside(offset, apothem), seconds)
		local sky = layout:GetAttribute("Sky")
		local stops = if typeof(sky) == "string" then IndoorLight.stops(sky) else 0
		Lighting.Ambient = outdoorAmbient:Lerp(IndoorLight.AMBIENT, blend)
		Lighting.ExposureCompensation = outdoorExposure + stops * blend
		written = Lighting.Ambient
	end)
end

return HangarLight
