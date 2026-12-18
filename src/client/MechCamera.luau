--!strict
-- Points the camera at a mech, for its pilot and for spectators, and back at the player's character.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local StarterPlayer = game:GetService("StarterPlayer")

local MechCamera = {}

-- How far the camera sits from the mech, in studs.
local NEAREST, FARTHEST = 140, 320
local HOLD_VIEW = 0.5
-- How much room the camera keeps to a wall.
local WALL_GAP = 4

-- The mech the camera follows now.
local followed: BasePart? = nil
local guarding = false

-- Moves a camera spot in front of any wall between it and the mech. Mechs and characters don't count as walls.
local function clearOfWalls(from: Vector3, to: Vector3): Vector3
	local ignored: { Instance } = {}
	local mechs = workspace:FindFirstChild("Mechs")
	if mechs then
		table.insert(ignored, mechs)
	end
	for _, player in Players:GetPlayers() do
		if player.Character then
			table.insert(ignored, player.Character)
		end
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignored
	params.RespectCanCollide = true
	local hit = workspace:Spherecast(from, WALL_GAP, to - from, params)
	return if hit then from + (to - from).Unit * hit.Distance else to
end

-- Runs right after Roblox's camera has moved. Its own wall check let the view end up inside a wall.
local function guard()
	guarding = true
	RunService:BindToRenderStep("MechCameraWalls", Enum.RenderPriority.Camera.Value + 1, function()
		local camera, root = workspace.CurrentCamera, followed
		if camera and root and root.Parent and camera.CameraSubject == root then
			local spot = camera.CFrame.Position
			camera.CFrame += clearOfWalls(root.Position, spot) - spot
		end
	end)
end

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
		local behind = middle - root.CFrame.LookVector * NEAREST + Vector3.yAxis * 40
		camera.CFrame = CFrame.lookAt(clearOfWalls(middle, behind), middle)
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
	followed = root
	if not guarding then
		guard()
	end
	task.spawn(MechCamera.lookAhead, mech, root)
end

function MechCamera.release()
	followed = nil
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
