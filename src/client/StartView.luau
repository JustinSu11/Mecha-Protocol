--!strict
-- When the server moves a new character to its rig, the camera kept the view of the spawn point, which could leave it
-- inside the rig. This turns the camera to a clear spot around the player instead: behind them if nothing is in the
-- way, as StartView orders the directions.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local StartView = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("StartView"))

local StartViewClient = {}

-- How far from the player's head the camera starts, and how much higher, in studs.
local DISTANCE, RISE = 14, 4
-- A move longer than this in one frame is the server putting the character at its rig.
local JUMP = 30
-- How long after spawning to watch for that move, in seconds.
local WATCH_FOR = 20
-- How much room the camera needs around it, in studs.
local ROOM = 1.5

local function aim(character: Model, root: BasePart)
	local camera = workspace.CurrentCamera
	if not camera or camera.CameraType ~= Enum.CameraType.Custom then
		return
	end
	local head = root.Position + Vector3.new(0, 2, 0)
	local facing = root.CFrame.LookVector * Vector3.new(1, 0, 1)
	if facing.Magnitude < 0.01 then
		return
	end
	local behind = -facing.Unit
	local ray = RaycastParams.new()
	ray.FilterType = Enum.RaycastFilterType.Exclude
	ray.FilterDescendantsInstances = { character }
	local overlap = OverlapParams.new()
	overlap.FilterType = Enum.RaycastFilterType.Exclude
	overlap.FilterDescendantsInstances = { character }
	for _, step in StartView.order() do
		local turn = CFrame.Angles(0, step * 2 * math.pi / StartView.DIRECTIONS, 0)
		local spot = head + turn:VectorToWorldSpace(behind) * DISTANCE + Vector3.new(0, RISE, 0)
		if
			not workspace:Raycast(head, spot - head, ray)
			and #workspace:GetPartBoundsInRadius(spot, ROOM, overlap) == 0
		then
			camera.CFrame = CFrame.lookAt(spot, head)
			return
		end
	end
end

local function watch(character: Model)
	local root = character:WaitForChild("HumanoidRootPart", 10)
	if not root or not root:IsA("BasePart") then
		return
	end
	local last = root.Position
	local ends = os.clock() + WATCH_FOR
	while character.Parent and os.clock() < ends do
		RunService.Heartbeat:Wait()
		if (root.Position - last).Magnitude > JUMP then
			-- One more frame, so the camera has followed the character to its new place.
			RunService.RenderStepped:Wait()
			aim(character, root)
			return
		end
		last = root.Position
	end
end

-- Call once the camera is back at the player after piloting. It still looks where it did around the mech, which can leave
-- it against the rig's seat.
function StartViewClient.clear()
	RunService.RenderStepped:Wait()
	local character = Players.LocalPlayer.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if character and root and root:IsA("BasePart") then
		aim(character, root)
	end
end

function StartViewClient.start()
	local player = Players.LocalPlayer
	player.CharacterAdded:Connect(watch)
	if player.Character then
		task.spawn(watch, player.Character)
	end
end

return StartViewClient
