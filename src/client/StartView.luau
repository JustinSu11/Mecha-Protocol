--!strict
-- When the server moves a new character to its rig, the camera kept the view of the spawn point, which could leave it
-- inside the rig. This turns the camera to the clearest spot around the player instead, as StartView picks it.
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
-- What should be free around the player's head as the camera sees it, to the side and up, in studs. Otherwise a gap in
-- the rig's frame counts as a clear view.
local ASIDE, UP = { 0, -3, 3 }, { 0, -4, 3 }
-- After a match far away the rig loads a moment after the camera is back, and then it can stand in the way after all.
-- So this looks again for so many seconds, this often, whether the camera got pushed closer than `CLOSE` studs.
local AGAIN_FOR, AGAIN_EVERY, CLOSE = 8, 0.1, 9
-- After the first second, a view that differs from the one set here was turned by the player and stays. A player who
-- walked this far is left alone too.
local HOLD, SAME, WALKED = 1, 0.99, 2
-- A player this close to the rig of a dock stands at it, in studs. The next dock is hundreds of studs away.
local AT_RIG = 12

local function allDocks(): { Instance }
	local yard = workspace:FindFirstChild("SoloYard")
	local ring = yard and yard:FindFirstChild("HangarRing")
	local docks = ring and ring:FindFirstChild("Docks")
	return if docks then docks:GetChildren() else {}
end

-- Where the player's own mech stands, or nothing while their dock is still loading.
local function mechSpot(): Vector3?
	for _, dock in allDocks() do
		local prompt, spot = dock:FindFirstChild("BuildPrompt", true), dock:FindFirstChild("MechSpot")
		local isOwn = prompt ~= nil and prompt:GetAttribute("Owner") == Players.LocalPlayer.UserId
		if isOwn and spot and spot:IsA("BasePart") then
			return spot.Position
		end
	end
	return nil
end

-- Which way the player should look, level: to their mech if `toMech`, or else where their pilot faces.
local function ahead(root: BasePart, toMech: boolean?): Vector3?
	local mech = if toMech then mechSpot() else nil
	local way = (if mech then mech - root.Position else root.CFrame.LookVector) * Vector3.new(1, 0, 1)
	return if way.Magnitude < 0.01 then nil else way.Unit
end

-- The first view to try: turned to the desk of the dock the player stands at. Nothing away from the docks, or while the
-- dock is still loading.
local function toDesk(root: BasePart, facing: Vector3): number?
	for _, dock in allDocks() do
		local rig, controls = dock:FindFirstChild("Rig"), dock:FindFirstChild("BuilderControls")
		local desk = controls and controls:FindFirstChild("BuildHere")
		if
			rig
			and rig:IsA("BasePart")
			and desk
			and desk:IsA("BasePart")
			and (rig.Position - root.Position).Magnitude < AT_RIG
		then
			return StartView.toDesk(CFrame.lookAlong(root.Position, facing):PointToObjectSpace(desk.Position).X < 0)
		end
	end
	return nil
end

-- Turns the camera to the clearest direction, unless that is still the one it was turned to `before`. Returns the
-- direction, or nothing if the camera had to stay as it was.
local function aim(character: Model, root: BasePart, toMech: boolean?, before: number?): number?
	local camera = workspace.CurrentCamera
	if not camera then
		return nil
	end
	local head = root.Position + Vector3.new(0, 2, 0)
	local facing = ahead(root, toMech)
	if not facing then
		return nil
	end
	local behind = -facing
	local ray = RaycastParams.new()
	ray.FilterType = Enum.RaycastFilterType.Exclude
	ray.FilterDescendantsInstances = { character }
	local overlap = OverlapParams.new()
	overlap.FilterType = Enum.RaycastFilterType.Exclude
	overlap.FilterDescendantsInstances = { character }
	local function spotAt(step: number): Vector3
		local turn = CFrame.Angles(0, step * 2 * math.pi / StartView.DIRECTIONS, 0)
		return head + turn:VectorToWorldSpace(behind) * DISTANCE + Vector3.new(0, RISE, 0)
	end
	local best = StartView.pick(function(step)
		local spot = spotAt(step)
		if workspace:Raycast(head, spot - head, ray) or #workspace:GetPartBoundsInRadius(spot, ROOM, overlap) > 0 then
			return 0
		end
		local look, free = CFrame.lookAt(spot, head), 0
		for _, aside in ASIDE do
			for _, up in UP do
				if not workspace:Raycast(spot, head + look.RightVector * aside + look.UpVector * up - spot, ray) then
					free += 1
				end
			end
		end
		return free / (#ASIDE * #UP)
	end, toDesk(root, facing) or (if toMech then 0 else nil))
	if best and best ~= before then
		camera.CFrame = CFrame.lookAt(spotAt(best), head)
	end
	return best
end

-- Turns the camera to a clear spot, and again if something that loads late gets in its way, or if the desk loads late.
local function turn(character: Model, root: BasePart, toMech: boolean?)
	local function deskNow(): number?
		local facing = ahead(root, toMech)
		return if facing then toDesk(root, facing) else nil
	end
	local first = deskNow()
	local turned, from, began = aim(character, root, toMech), root.Position, os.clock()
	local looks = workspace.CurrentCamera.CFrame.LookVector
	while os.clock() < began + AGAIN_FOR do
		task.wait(AGAIN_EVERY)
		local camera = workspace.CurrentCamera
		local subject = camera and camera.CameraSubject
		if not camera or not subject or not subject:IsDescendantOf(character) then
			return
		elseif (root.Position - from).Magnitude > WALKED or camera.CameraType ~= Enum.CameraType.Track then
			return
		elseif turned and os.clock() > began + HOLD and camera.CFrame.LookVector:Dot(looks) < SAME then
			return
		end
		local desk = deskNow()
		if desk ~= first or (camera.CFrame.Position - root.Position).Magnitude < CLOSE then
			first = desk
			-- A player who zoomed in is this close too. Turned back to the same direction every time, they could never
			-- turn the view slowly.
			local now = aim(character, root, toMech, turned)
			if now and now ~= turned then
				turned, looks = now, camera.CFrame.LookVector
			end
		end
	end
end

-- Whether the camera follows this character now, and not a mech, a wreck or a crate.
local function follows(character: Model): boolean
	local camera = workspace.CurrentCamera
	local subject = camera and camera.CameraSubject
	return subject ~= nil and subject:IsDescendantOf(character) and camera.CameraType ~= Enum.CameraType.Scriptable
end

-- How often the camera was turned so far. A new clone can be moved to its rig while the last turn still runs.
local turns = 0

-- On a touch screen, Roblox's own camera turns by itself: it goes back to where it was a frame ago, and undid every turn
-- made here. As `Track` it is the same camera without that.
local function settle(character: Model, root: BasePart, toMech: boolean?)
	if not follows(character) then
		return
	end
	local camera = workspace.CurrentCamera
	turns += 1
	local this = turns
	camera.CameraType = Enum.CameraType.Track
	turn(character, root, toMech)
	if turns == this and camera.CameraType == Enum.CameraType.Track then
		camera.CameraType = Enum.CameraType.Custom
	end
end

-- Turns the camera once it follows a new character, and again when the server puts them at their rig. They can already
-- stand there the first time this looks.
local function watch(character: Model)
	local root = character:WaitForChild("HumanoidRootPart", 10)
	if not root or not root:IsA("BasePart") then
		return
	end
	local last, isTurned = root.Position, false
	local ends = os.clock() + WATCH_FOR
	while character.Parent and os.clock() < ends do
		local here = root.Position
		if (not isTurned or (here - last).Magnitude > JUMP) and follows(character) then
			isTurned = true
			-- One more frame, so the camera has followed the character to its new place.
			RunService.RenderStepped:Wait()
			settle(character, root)
		end
		last = here
		RunService.Heartbeat:Wait()
	end
end

-- Call once the camera is back at the player after piloting. It still looks where it did around the mech, which can leave
-- it against the rig's seat, or in front of a new clone. A player who already watches or pilots another mech keeps that
-- view. `toMech` turns it to the player's mech, wherever they stand and face.
function StartViewClient.clear(toMech: boolean?)
	RunService.RenderStepped:Wait()
	local character = Players.LocalPlayer.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if character and root and root:IsA("BasePart") then
		settle(character, root, toMech)
	end
end

-- Call when the player stops watching a fight and the camera is back at them. The server may bring them from the seat to
-- their rig a moment later.
function StartViewClient.back()
	local character = Players.LocalPlayer.Character
	if character then
		watch(character)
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
