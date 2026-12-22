--!strict
-- Points the camera at a mech, for its pilot and for spectators, and back at the player's character.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local StarterPlayer = game:GetService("StarterPlayer")
local CameraBoom = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("CameraBoom"))
local LiftView = require(script.Parent:WaitForChild("LiftView"))

local MechCamera = {}

-- How far the camera sits from the mech, in studs.
local NEAREST, FARTHEST = 140, 320
local HOLD_VIEW = 0.5
-- How far it sits from the pilot when they are back on foot. StartView starts there too.
local ON_FOOT = 14
-- How much room the camera keeps to a wall.
local WALL_GAP = 4
-- Roblox throws an error for a sphere cast of more than 1,024 studs.
local LONGEST_CAST = 1000
-- How many seconds ahead it looks for walls.
local LOOK_AHEAD = { 0.15, 0.3, 0.45, 0.6 }

-- The mech the camera follows now.
local followed: BasePart? = nil
local guarding = false

-- Mechs and characters don't count as walls.
local function wallParams(): RaycastParams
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
	local pilots = workspace:FindFirstChild("Pilots")
	if pilots then
		table.insert(ignored, pilots)
	end
	-- The ground a lift comes up through isn't cut open.
	for ground in LiftView.ground do
		table.insert(ignored, ground)
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignored
	params.RespectCanCollide = true
	return params
end

-- How far along `line` the way is clear of walls. It looks at most `LONGEST_CAST` far.
local function clearLength(from: Vector3, line: Vector3, params: RaycastParams): number
	if line.Magnitude > LONGEST_CAST then
		line = line.Unit * LONGEST_CAST
	end
	local hit = workspace:Spherecast(from, WALL_GAP, line, params)
	return if hit then hit.Distance else line.Magnitude
end

-- Runs right after Roblox's camera has moved. Its own wall check snaps the view in, and let it end up inside walls.
local function guard()
	guarding = true
	local subject: BasePart? = nil
	-- How far out the player zoomed, and how far out the camera was in the last frame.
	local wanted, length = 0, 0
	RunService:BindToRenderStep("MechCameraWalls", Enum.RenderPriority.Camera.Value + 1, function(step: number)
		local camera, root = workspace.CurrentCamera, followed
		if not camera or not root or not root.Parent or camera.CameraSubject ~= root then
			subject = nil
			return
		end
		if camera.CameraType == Enum.CameraType.Scriptable then
			return
		end
		local middle = root.Position
		local offset = camera.CFrame.Position - middle
		local distance = offset.Magnitude
		-- Roblox's camera can snap all the way into the mech. It still looks the right way then.
		local way = if distance < 1 then -camera.CFrame.LookVector else offset.Unit
		if subject ~= root then
			subject, wanted, length = root, distance, distance
		end
		-- Right after it starts to follow a mech, the camera can still be far away.
		wanted = math.min(math.max(wanted, distance), FARTHEST)
		local line, params = way * wanted, wallParams()
		local clear = clearLength(middle, line, params)
		local blocked = clear < wanted
		-- Where the mech will be soon, as far as it can drive before it reaches a wall itself.
		local velocity = root.AssemblyLinearVelocity
		local speed = velocity.Magnitude
		local ahead: { CameraBoom.Ahead } = {}
		if speed > 1 then
			local road = clearLength(middle, velocity * LOOK_AHEAD[#LOOK_AHEAD], params)
			for _, time in LOOK_AHEAD do
				local later = middle + velocity.Unit * math.min(speed * time, road)
				local free = clearLength(later, line, params)
				blocked = blocked or free < wanted
				table.insert(ahead, { time = time, clear = free })
			end
		end
		-- On a lift, the ground closes again below the camera and Roblox's camera snaps in, though the shaft is clear.
		local held = blocked or next(LiftView.ground) ~= nil
		wanted = math.min(CameraBoom.zoom(wanted, distance, NEAREST, held), FARTHEST)
		length = CameraBoom.next(length, wanted, clear, ahead, step)
		camera.CFrame += way * length - offset
	end)
end

-- Puts the camera behind the mech, looking the way it faces now. Roblox's camera can still be starting up and turn it
-- back, so this holds for a moment. The mech already turns to the pointer meanwhile, and the camera must not follow
-- that, or the two turn each other around.
function MechCamera.lookAhead(mech: Model, root: BasePart)
	local camera = workspace.CurrentCamera
	if not game:IsLoaded() then
		game.Loaded:Wait()
	end
	local holdUntil = os.clock() + HOLD_VIEW
	local ahead = root.CFrame.LookVector
	while mech.Parent and camera and camera.CameraSubject == root and os.clock() < holdUntil do
		local middle = root.Position
		local behind = middle - ahead * NEAREST + Vector3.yAxis * 40
		local line = behind - middle
		local spot = middle + line.Unit * clearLength(middle, line, wallParams())
		camera.CFrame = CFrame.lookAt(spot, middle)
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
	-- Roblox's camera stays as far out as it was for the mech, and the pilot would be a speck. The limit pulls it in,
	-- and then goes back so the player can zoom out again.
	player.CameraMaxZoomDistance = ON_FOOT
	task.delay(HOLD_VIEW, function()
		if not followed then
			player.CameraMaxZoomDistance = StarterPlayer.CameraMaxZoomDistance
		end
	end)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if camera and humanoid then
		camera.CameraSubject = humanoid
	end
end

return MechCamera
