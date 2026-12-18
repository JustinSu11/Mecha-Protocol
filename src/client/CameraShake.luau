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
-- The shake of whatever rumbles right now. It has to be set again for every frame.
local rumble = 0
local solid = RaycastParams.new()
solid.RespectCanCollide = true

local function shakeAt(position: Vector3): number
	local camera = workspace.CurrentCamera
	return if camera then Gait.shake((position - camera.CFrame.Position).Magnitude) else 0
end

-- Call when a foot lands at `position`.
function CameraShake.footfall(position: Vector3)
	if not GuiService.ReducedMotionEnabled then
		strength = math.max(strength, shakeAt(position))
	end
end

-- Call in every frame while something at `position` makes the ground shake. It stops as soon as the calls do.
function CameraShake.rumble(position: Vector3)
	rumble = math.max(rumble, RUMBLE * shakeAt(position))
end

function CameraShake.start()
	-- After the mech camera has kept clear of walls.
	RunService:BindToRenderStep("GroundShake", Enum.RenderPriority.Camera.Value + 2, function(step: number)
		local camera = workspace.CurrentCamera
		local amount = math.max(strength * math.exp(-FADE * step), rumble)
		rumble = 0
		local still = GuiService.ReducedMotionEnabled or amount < LEAST
		if still or not camera or camera.CameraType == Enum.CameraType.Scriptable then
			strength = 0
			return
		end
		strength *= math.exp(-FADE * step)
		-- Only moves the view. Roblox's camera keeps its angle from one frame to the next, so turning it would add up.
		local shift = amount * math.sin(os.clock() * RATE)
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
