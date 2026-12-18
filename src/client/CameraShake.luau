--!strict
-- Shakes this player's view when a mech's foot lands close by.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Gait = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Gait"))

local CameraShake = {}

-- How quickly a shake dies down, and how fast it goes up and down.
local FADE = 7
local RATE = 45
-- Smaller shakes than this can't be seen, in studs.
local LEAST = 0.01
-- How strong a charging gun is compared with a step.
local RUMBLE = 0.5
-- How much room the view keeps to a floor or ceiling.
local GAP = 0.2

local strength = 0
local solid = RaycastParams.new()
solid.RespectCanCollide = true

local function shake(position: Vector3, share: number)
	local camera = workspace.CurrentCamera
	if camera and not GuiService.ReducedMotionEnabled then
		strength = math.max(strength, share * Gait.shake((position - camera.CFrame.Position).Magnitude))
	end
end

-- Call when a foot lands at `position`.
function CameraShake.footfall(position: Vector3)
	shake(position, 1)
end

-- Call again and again while something at `position` makes the ground shake.
function CameraShake.rumble(position: Vector3)
	shake(position, RUMBLE)
end

function CameraShake.start()
	-- After the mech camera has kept clear of walls.
	RunService:BindToRenderStep("GroundShake", Enum.RenderPriority.Camera.Value + 2, function(step: number)
		local camera = workspace.CurrentCamera
		local still = GuiService.ReducedMotionEnabled or strength < LEAST
		if still or not camera or camera.CameraType == Enum.CameraType.Scriptable then
			strength = 0
			return
		end
		strength *= math.exp(-FADE * step)
		-- Only moves the view. Roblox's camera keeps its angle from one frame to the next, so turning it would add up.
		local shift = strength * math.sin(os.clock() * RATE)
		local way = if shift < 0 then -Vector3.yAxis else Vector3.yAxis
		local length = math.abs(shift)
		local hit = workspace:Raycast(camera.CFrame.Position, way * (length + GAP), solid)
		if hit then
			length = math.max(hit.Distance - GAP, 0)
		end
		camera.CFrame += way * length
	end)
end

return CameraShake
