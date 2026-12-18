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
-- A pilot feels every step of their own mech. Their view sits far behind it, so it moves by this share of the distance.
local OWN_STEP = 0.012

local strength = 0
-- When the shake that is dying down now started.
local began = 0
-- The shake of whatever rumbles right now. It has to be set again for every frame.
local rumble = 0
local solid = RaycastParams.new()
solid.RespectCanCollide = true

local function shakeAt(position: Vector3): number
	local camera = workspace.CurrentCamera
	return if camera then Gait.shake((position - camera.CFrame.Position).Magnitude) else 0
end

-- Call when a foot lands at `position`. `force` is 1 for a walking step, less for a shuffle and more for a landing.
-- `isOwn` is for the mech this player pilots.
function CameraShake.footfall(position: Vector3, force: number, isOwn: boolean)
	local camera = workspace.CurrentCamera
	if GuiService.ReducedMotionEnabled or not camera then
		return
	end
	local felt = if isOwn then OWN_STEP * (position - camera.CFrame.Position).Magnitude else 0
	local amount = force * math.max(shakeAt(position), felt)
	if amount > strength then
		strength = amount
		began = os.clock()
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
		-- A step starts with a jolt down.
		local shift = -amount * math.cos((os.clock() - began) * RATE)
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
