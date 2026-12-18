--!strict
-- Points the camera at a mech, for its pilot and for spectators, and back at the player's character.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local StarterPlayer = game:GetService("StarterPlayer")

local MechCamera = {}

-- How far the camera sits from the mech, in studs.
local NEAREST, FARTHEST = 140, 320
local HOLD_VIEW = 0.5

-- Puts the camera behind the mech, looking the way it faces. Roblox's camera can still be starting up and turn it
-- back, so this holds for a moment.
function MechCamera.lookAhead(mech: Model, root: BasePart)
	local camera = workspace.CurrentCamera
	if not game:IsLoaded() then
		game.Loaded:Wait()
	end
	local holdUntil = os.clock() + HOLD_VIEW
	while mech.Parent and camera and camera.CameraSubject == root and os.clock() < holdUntil do
		local middle = root.Position
		camera.CFrame = CFrame.lookAt(middle - root.CFrame.LookVector * NEAREST + Vector3.yAxis * 40, middle)
		RunService.PreRender:Wait()
	end
end

function MechCamera.follow(mech: Model, root: BasePart)
	local player, camera = Players.LocalPlayer, workspace.CurrentCamera
	if not camera then
		return
	end
	-- Raise the far limit first, because the near one can't go above it.
	player.CameraMaxZoomDistance = FARTHEST
	player.CameraMinZoomDistance = NEAREST
	camera.CameraSubject = root
	task.spawn(MechCamera.lookAhead, mech, root)
end

function MechCamera.release()
	local player, camera = Players.LocalPlayer, workspace.CurrentCamera
	player.CameraMinZoomDistance = StarterPlayer.CameraMinZoomDistance
	player.CameraMaxZoomDistance = StarterPlayer.CameraMaxZoomDistance
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if camera and humanoid then
		camera.CameraSubject = humanoid
	end
end

return MechCamera
