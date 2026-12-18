--!strict
-- Lets the player drive their mech. The server names each mech after its pilot's user ID.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local MechDrive = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("MechDrive"))

local Trigger = require(script.Parent:WaitForChild("Trigger"))

local Pilot = {}

-- How far the camera sits from the mech, in studs.
local NEAREST, FARTHEST = 140, 320

local function pilot(mech: Model)
	local player = Players.LocalPlayer
	local root = mech:WaitForChild("Root")
	local camera = workspace.CurrentCamera
	if not root:IsA("BasePart") or not camera then
		return
	end
	local near, far, subject = player.CameraMinZoomDistance, player.CameraMaxZoomDistance, camera.CameraSubject
	-- Raise the far limit first, because the near one can't go above it.
	player.CameraMaxZoomDistance = FARTHEST
	player.CameraMinZoomDistance = NEAREST
	camera.CameraSubject = root
	-- Start behind the mech, looking the way it faces.
	local middle = root.Position
	camera.CFrame = CFrame.lookAt(middle - root.CFrame.LookVector * NEAREST + Vector3.yAxis * 40, middle)
	task.spawn(Trigger.arm, mech)

	local stepping = RunService.PreSimulation:Connect(function()
		-- The default controls turn keys, sticks and touch into this, even while the pilot stands still.
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		MechDrive.step(mech, if humanoid then humanoid.MoveDirection else Vector3.zero)
	end)
	mech.Destroying:Once(function()
		stepping:Disconnect()
		player.CameraMinZoomDistance = near
		player.CameraMaxZoomDistance = far
		local character = player.Character
		camera.CameraSubject = character and character:FindFirstChildOfClass("Humanoid") or subject
	end)
end

function Pilot.start()
	local name = tostring(Players.LocalPlayer.UserId)
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local function check(item: Instance)
		if item.Name == name and item:IsA("Model") then
			pilot(item)
		end
	end
	mechs.ChildAdded:Connect(check)
	for _, item in mechs:GetChildren() do
		task.spawn(check, item)
	end
end

return Pilot
