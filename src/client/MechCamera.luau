--!strict
-- Points the camera at a mech, for its pilot and for spectators, and back at the player's character.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local StarterPlayer = game:GetService("StarterPlayer")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local CameraBoom = require(Shared:WaitForChild("CameraBoom"))
local CameraFrame = require(Shared:WaitForChild("CameraFrame"))
local MechSize = require(Shared:WaitForChild("MechSize"))
local MouseAim = require(Shared:WaitForChild("MouseAim"))
local LiftView = require(script.Parent:WaitForChild("LiftView"))
local MouseLock = require(script.Parent:WaitForChild("MouseLock"))
local Overhead = require(script.Parent:WaitForChild("Overhead"))
local PlayerSettings = require(script.Parent:WaitForChild("PlayerSettings"))

local MechCamera = {}

local HOLD_VIEW = 0.5
-- How far it sits from the pilot when they are back on foot. StartView starts there too.
local ON_FOOT = 14
-- The server destroys a wrecked mech just before its pilot dies. How long that may take to arrive here, in seconds.
local DEATH_WAIT = 0.1
-- The new clone stands at a spawn point until the server has loaded its rig, for 5 seconds at most. How long to wait
-- for that, in seconds.
local HOME_WAIT = 6
-- How much room the camera keeps to a wall. A sphere cast misses what the sphere touches where it starts, so it stops
-- SPARE before the wall, or the next one from there would go right through it.
local WALL_GAP, SPARE = 4, 0.5
-- A clear line can come back a hair shorter than it was asked for, because a Vector3 rounds its numbers. A wall always takes
-- off at least SPARE.
local ROUNDING = 0.1
-- Roblox throws an error for a sphere cast of more than 1,024 studs.
local LONGEST_CAST = 1000
-- How close to the player's zoom a smooth way there ends, in studs.
local GLIDE_END = 0.5
-- How many seconds ahead it looks for walls.
local LOOK_AHEAD = { 0.15, 0.3, 0.45, 0.6 }

-- How often it measures the mech, which loses parts in a fight, in seconds.
local MEASURE_EVERY = 0.25

-- The mech the camera follows now, and how close and how far the camera sits from it, in studs.
local followed: BasePart? = nil
local nearest, farthest = CameraFrame.range(0)
local guarding = false
-- Which way the camera has to look until a moment on the clock.
local heading, holdUntil = Vector3.zAxis, 0
-- Whether the camera is `Track` for that. On a touch screen, Roblox's own camera goes back to the way it looked itself a frame
-- ago, so once this let go, it turned back to wherever that was. As `Track` it is the same camera without that. StartView
-- does this too.
local isHolding = false

-- TEST ONLY: a line each time what the camera does changes, in the first 4 seconds after it starts to follow a mech.
local since, said = 0, ""
local function told(camera: Camera): string
	local pitch, yaw = camera.CFrame:ToOrientation()
	return string.format("%d,%d", math.round(math.deg(yaw) / 5) * 5, math.round(math.deg(pitch)))
end
local function log(camera: Camera, came: string, isHeld: boolean, root: BasePart)
	if os.clock() - since > 4 then
		return
	end
	local pitch, own = root.CFrame:ToOrientation()
	local line = string.format(
		"held=%s type=%s loaded=%s came=%s goes=%s mech=%d,%d",
		tostring(isHeld),
		camera.CameraType.Name,
		tostring(game:IsLoaded()),
		came,
		told(camera),
		math.round(math.deg(own) / 5) * 5,
		math.round(math.deg(pitch))
	)
	if line ~= said then
		said = line
		print(string.format("CAM %.2f %s", os.clock() - since, line))
	end
end

local function hold(camera: Camera)
	-- TEST ONLY: `NoTrack` is the first try at this fix.
	if camera.CameraType == Enum.CameraType.Custom and workspace:GetAttribute("NoTrack") ~= true then
		camera.CameraType = Enum.CameraType.Track
	end
	isHolding = true
end

local function letGo(camera: Camera)
	if isHolding and camera.CameraType == Enum.CameraType.Track then
		camera.CameraType = Enum.CameraType.Custom
	end
	isHolding = false
end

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
	for part in Overhead.away do
		table.insert(ignored, part)
	end
	if LiftView.walls then
		table.insert(ignored, LiftView.walls)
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
	return if hit then math.max(hit.Distance - SPARE, 0) else line.Magnitude
end

-- How high the mech reaches above its root, how tall it is, and how far it reaches to the side.
local function measure(root: BasePart): (number, number, number)
	local mech = root.Parent
	if not mech or not mech:IsA("Model") then
		return 0, 0, 0
	end
	local box, size = mech:GetBoundingBox()
	-- The box leans with the mech.
	local half = (
		math.abs(box.RightVector.Y) * size.X
		+ math.abs(box.UpVector.Y) * size.Y
		+ math.abs(box.LookVector.Y) * size.Z
	) / 2
	return box.Position.Y + half - root.Position.Y, 2 * half, math.max(size.X, size.Z) / 2
end

-- Takes away the roof if the view of a mech this tall doesn't fit under it, and the back of its dock if that is in the way.
-- The camera wants to be `distance` away in the direction `way`.
local function openBay(middle: Vector3, top: number, tall: number, wide: number, way: Vector3, distance: number)
	local start = CameraFrame.start(tall, nearest, farthest)
	Overhead.update(middle, middle.Y + top - tall, wide, way * distance, middle.Y + CameraFrame.eye(top, start))
end

-- Which way the mouse has turned the view, or nothing while the mouse is free.
local view: { pitch: number, yaw: number }? = nil
-- The view of the last frame, for the look speed of a stick or a touch. Nothing when this frame doesn't follow it.
local shown: CFrame? = nil

-- Turns the camera with the mouse while MouseLock holds it. It turns the view of the last frame and not what Roblox's
-- camera made of it, so the two never add up. Otherwise Roblox's camera turns it, and the player's look speed applies to
-- how far it turned since the last frame. Returns whether it set which way the camera looks.
local function steer(camera: Camera): boolean
	local speed = PlayerSettings.lookSpeed()
	local pitch: number, yaw: number
	if MouseLock.isHeld() then
		pitch, yaw = camera.CFrame:ToOrientation()
		if view then
			local moved = UserInputService:GetMouseDelta() * speed
			-- A setting in Roblox's own menu. The player's mouse sensitivity is already in the pixels.
			local flip = UserSettings():GetService("UserGameSettings"):GetCameraYInvertValue()
			pitch, yaw = MouseAim.turn(view.pitch, view.yaw, moved.X, moved.Y * flip)
		end
		view = { pitch = pitch, yaw = yaw }
	else
		view = nil
		if not shown or speed == 1 then
			return false
		end
		local fromPitch, fromYaw = shown:ToOrientation()
		local toPitch, toYaw = camera.CFrame:ToOrientation()
		pitch, yaw = MouseAim.paced(fromPitch, fromYaw, toPitch, toYaw, speed)
	end
	camera.CFrame = CFrame.new(camera.CFrame.Position) * CFrame.fromOrientation(pitch, yaw, 0)
	return true
end

-- Runs right after Roblox's camera has moved, and lifts it so the mech is in the lower half of the screen. Roblox's own
-- wall check snaps the view in, and let it end up inside walls.
local function guard()
	guarding = true
	local subject: BasePart? = nil
	-- How far out the player zoomed, and how far out the camera was in the last frame.
	local wanted, length = 0, 0
	-- Whether the zoom was held and is still on its way to where the player has it now.
	local gliding = false
	-- How far out it may go. That is less than the player zoomed when the roof is away, because the view would leave the
	-- hangar over its walls.
	local reach = 0
	-- How high the mech reaches, what the camera makes of that so far, when it was measured, and how high above its middle
	-- the camera turns.
	local reaches, tall, top, measuredAt, lift = 0, 0, 0, 0, 0
	-- The view of the last frame.
	local last: CFrame? = nil
	RunService:BindToRenderStep("MechCameraWalls", Enum.RenderPriority.Camera.Value + 1, function(step: number)
		local camera, root = workspace.CurrentCamera, followed
		if not camera or not root then
			if camera then
				letGo(camera)
			end
			subject, view, shown = nil, nil, nil
			Overhead.clear()
			return
		end
		if camera.CameraType == Enum.CameraType.Scriptable then
			view, shown = nil, nil
			Overhead.clear()
			return
		end
		-- The mech was destroyed, and the next one to watch isn't here yet. Roblox's camera would zoom into the wreck.
		if not root:IsDescendantOf(workspace) then
			view, shown = nil, nil
			if subject == root and last then
				camera.CFrame = last
			end
			return
		end
		if camera.CameraSubject ~= root then
			subject, view, shown = nil, nil, nil
			Overhead.clear()
			return
		end
		local came = told(camera)
		local middle = root.Position
		local offset = camera.CFrame.Position - middle
		local distance = offset.Magnitude
		-- Roblox's camera can snap all the way into the mech. It still looks the right way then.
		local way = if distance < 1 then -camera.CFrame.LookVector else offset.Unit
		if os.clock() < holdUntil then
			hold(camera)
			way = -heading
			camera.CFrame = CFrame.lookAlong(camera.CFrame.Position, heading)
			view = nil
		else
			letGo(camera)
			-- A new mech starts from where Roblox's camera has it.
			if subject ~= root then
				shown = nil
			end
			if steer(camera) then
				way = -camera.CFrame.LookVector
			end
		end
		local isNew = subject ~= root
		if isNew or os.clock() - measuredAt > MEASURE_EVERY then
			local wide
			reaches, tall, wide = measure(root)
			openBay(
				middle,
				reaches,
				tall,
				wide,
				way,
				if isNew then CameraFrame.start(tall, nearest, farthest) else wanted
			)
			measuredAt = os.clock()
		end
		if isNew then
			-- The first frame starts as high as there is room.
			subject, wanted, length, lift, top = root, distance, distance, math.huge, reaches
			gliding = false
		end
		top = CameraBoom.settle(top, reaches, step)
		-- Right after it starts to follow a mech, the camera can still be far away.
		wanted = math.min(math.max(wanted, distance), farthest)
		local params = wallParams()
		if next(Overhead.away) then
			local flat = Vector3.new(way.X, 0, way.Z)
			local room = clearLength(middle + Vector3.yAxis * top, flat * wanted, params)
			local inside = math.min(wanted, room / math.max(flat.Magnitude, 0.01))
			reach = if isNew then inside else CameraBoom.settle(math.min(reach, wanted), inside, step)
		else
			reach = wanted
		end
		local line = way * reach
		-- A roof or a crane over the mech keeps the camera below it.
		local rise = Vector3.yAxis * CameraFrame.lift(top, reach)
		local over = clearLength(middle, rise, params)
		local lifts: { CameraBoom.Ahead } = {}
		-- Roblox checks for walls from the mech's middle, so that line decides whether its camera can have snapped in.
		local blocked = clearLength(middle, way * wanted, params) < wanted - ROUNDING
		-- Where the mech will be soon, as far as it can drive before it reaches a wall itself.
		local velocity = root.AssemblyLinearVelocity
		local speed = velocity.Magnitude
		local ahead: { CameraBoom.Ahead } = {}
		if speed > 1 then
			local road = clearLength(middle, velocity * LOOK_AHEAD[#LOOK_AHEAD], params)
			for _, time in LOOK_AHEAD do
				local later = middle + velocity.Unit * math.min(speed * time, road)
				local room = clearLength(later, rise, params)
				local free = clearLength(later + Vector3.yAxis * math.min(room, lift), line, params)
				blocked = blocked or free < reach - ROUNDING
				table.insert(lifts, { time = time, clear = room })
				table.insert(ahead, { time = time, clear = free })
			end
		end
		lift = CameraBoom.next(lift, rise.Y, over, lifts, step)
		local pivot = middle + Vector3.yAxis * lift
		local clear = clearLength(pivot, line, params)
		blocked = blocked or clear < reach - ROUNDING
		-- On a lift, the ground closes again below the camera and Roblox's camera snaps in, though the shaft is clear.
		local held = blocked or next(LiftView.ground) ~= nil
		local zoom = math.min(CameraBoom.zoom(wanted, distance, nearest, held), farthest)
		-- A player can zoom in while it is held. Afterwards the camera goes there smoothly instead of in one jump, and
		-- straight from where it is.
		gliding = held or (gliding and wanted - zoom > GLIDE_END)
		if gliding and zoom < wanted then
			wanted = CameraBoom.settle(wanted, zoom, step)
			length = math.min(length, CameraBoom.settle(length, zoom, step))
			length = CameraBoom.next(length, math.min(reach, math.max(length, zoom)), clear, ahead, step)
		else
			wanted = zoom
			length = CameraBoom.next(length, math.min(reach, wanted), clear, ahead, step)
		end
		camera.CFrame += pivot + way * length - camera.CFrame.Position
		last, shown = camera.CFrame, camera.CFrame
		log(camera, came, isHolding, root)
	end)
end

-- Puts the camera behind the mech, looking the way it faces now. Roblox's camera can still be starting up and turn it
-- back, so this holds until the game has loaded and a moment longer. The mech already turns with the view meanwhile, and
-- the camera must not follow that, or the two turn each other around.
function MechCamera.lookAhead(mech: Model, root: BasePart)
	if followed ~= root then
		return
	end
	local level = CFrame.lookAlong(Vector3.zero, root.CFrame.LookVector)
	heading = (level * CFrame.Angles(-CameraFrame.TILT, 0, 0)).LookVector
	if not game:IsLoaded() then
		holdUntil = math.huge
		game.Loaded:Wait()
	end
	if mech.Parent and followed == root then
		holdUntil = os.clock() + HOLD_VIEW
	end
end

function MechCamera.follow(mech: Model, root: BasePart)
	local player, camera = Players.LocalPlayer, workspace.CurrentCamera
	if not camera then
		return
	end
	nearest, farthest = CameraFrame.range(MechSize.beyond(mech))
	-- Raise the far limit first, because the near one can't go above it.
	player.CameraMaxZoomDistance = farthest
	-- The near limit pushes the camera out to where it starts, and then goes back so the player can zoom in.
	local _, tall = measure(root)
	player.CameraMinZoomDistance = CameraFrame.start(tall, nearest, farthest)
	task.delay(HOLD_VIEW, function()
		if followed == root then
			player.CameraMinZoomDistance = nearest
		end
	end)
	camera.CameraSubject = root
	since = os.clock()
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

-- Call when the player's own mech is gone. It returns once the camera is back at the pilot. If the mech was wrecked, the
-- pilot died with it, and the camera would sit inside the body in the rig. So it stays at the wreck then, until they
-- wake up as a new clone and the server has brought them to their rig.
function MechCamera.leave()
	followed = nil
	local player, camera = Players.LocalPlayer, workspace.CurrentCamera
	-- Every frame, because Roblox's camera would zoom into the wreck, and can come back by itself when the clone spawns.
	local last = camera.CFrame
	RunService:BindToRenderStep("LastView", Enum.RenderPriority.Last.Value, function()
		camera.CameraType, camera.CFrame = Enum.CameraType.Scriptable, last
	end)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local ends = os.clock() + DEATH_WAIT
	while humanoid and humanoid.Health > 0 and os.clock() < ends do
		RunService.Heartbeat:Wait()
	end
	if humanoid and humanoid.Health <= 0 then
		local clone = if player.Character == character then player.CharacterAdded:Wait() else player.Character
		-- They can arrive later than the clone itself, and the camera has nothing to follow without them.
		for _, name in { "Humanoid", "HumanoidRootPart", "Head" } do
			if clone then
				clone:WaitForChild(name, 10)
			end
		end
		ends = os.clock() + HOME_WAIT
		while clone and not clone:GetAttribute("Home") and not followed and os.clock() < ends do
			RunService.Heartbeat:Wait()
		end
	end
	RunService:UnbindFromRenderStep("LastView")
	camera.CameraType = Enum.CameraType.Custom
	-- They can already watch or pilot another mech by now, and then the camera belongs there.
	if not followed then
		MechCamera.release()
	end
end

return MechCamera
