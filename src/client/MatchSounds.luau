--!strict
-- The sounds of a match around the player: the background of the hangar and the arena, the last seconds before the
-- launch, the ride up, the end, and a new level.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local IndoorLight = require(Shared:WaitForChild("IndoorLight"))
local Levels = require(Shared:WaitForChild("Levels"))
local Loading = require(Shared:WaitForChild("Loading"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))

local MatchSounds = {}

-- How many of the last seconds before a launch are heard.
local COUNTS = 10
-- The hangar door takes 2 seconds to shut (src/server/ArenaLaunch.luau), and its sound slams after 0.82.
local DOOR_SHUTS, DOOR_SLAMS = 2, 0.82
-- The server says who won a moment after it ends the match, in seconds. A new level waits for the music of the end.
local RESULT_AFTER, LEVEL_AFTER = 0.3, 4
-- A wreck groans somewhere in the arena, this many seconds after the last one and this many studs from the camera.
local CREAK_SOONEST, CREAK_LATEST = 15, 40
local CREAK_NEAR, CREAK_FAR = 200, 700

local random = Random.new()

-- The background of where the camera is. The arena is only heard from the launch to the end of a fight, so a pilot who
-- waits in an airlock and one who builds high above the map still hear the hangar.
local function place(yard: Instance, state: Instance): string?
	local phase = state:GetAttribute("Phase")
	if (phase ~= "Launch" and phase ~= "Fight") or workspace:FindFirstChild("BuilderStage") then
		return "Hangar"
	end
	local camera = workspace.CurrentCamera
	-- The hangar with a yard is a place of its own, far from the arenas.
	local yardMiddle = yard:GetAttribute("HangarMiddle")
	if camera and typeof(yardMiddle) == "Vector3" then
		return if IndoorLight.isHome(camera.Focus.Position - yardMiddle) then "Hangar" else "Arena"
	end
	local apothem, middle = yard:GetAttribute("ArenaApothem"), yard:GetAttribute("Middle")
	if not camera or typeof(apothem) ~= "number" or typeof(middle) ~= "Vector3" then
		return nil
	end
	local isIndoors = IndoorLight.isIndoorView(camera.CFrame.Position - middle, camera.Focus.Position - middle, apothem)
	return if isIndoors then "Hangar" else "Arena"
end

local function creak()
	local camera = workspace.CurrentCamera
	if camera then
		local turn, far = random:NextNumber(0, 2 * math.pi), random:NextNumber(CREAK_NEAR, CREAK_FAR)
		GameSounds.play("Creak", camera.CFrame.Position + Vector3.new(math.cos(turn), 0, math.sin(turn)) * far)
	end
end

function MatchSounds.start()
	local player = Players.LocalPlayer
	local yard = assert(workspace:WaitForChild("SoloYard", math.huge))
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local state = assert(ReplicatedStorage:WaitForChild("MatchState", math.huge))
	local function isFighter(): boolean
		local mech = mechs:FindFirstChild(tostring(player.UserId))
		return mech ~= nil and mech:GetAttribute("InMatch") == true
	end

	state:GetAttributeChangedSignal("TimeLeft"):Connect(function()
		local left = state:GetAttribute("TimeLeft")
		-- The break only has a clock while somebody waits, so it ends in a launch.
		local isReady = player:GetAttribute("Ready") == true and state:GetAttribute("Phase") == "Break"
		if isReady and typeof(left) == "number" and left >= 1 and left <= COUNTS then
			GameSounds.play("Countdown")
		end
	end)
	state:GetAttributeChangedSignal("Phase"):Connect(function()
		if state:GetAttribute("Phase") ~= "End" then
			return
		end
		task.wait(RESULT_AFTER)
		-- Only for who fought, also when their mech didn't make it to the end.
		if player:GetAttribute("EarnedScrap") ~= nil then
			GameSounds.play(if player:GetAttribute("Won") == true then "Win" else "Lose")
		end
	end)

	local ridesFrom: number? = nil
	-- Someone who joins late has a lift of their own, so both can change what counts for them.
	local function readLift(): unknown
		return Loading.lift(player:GetAttribute("Lift"), yard:GetAttribute("LiftState"))
	end
	local lastLift = readLift()
	local function onLift()
		local lift = readLift()
		if lift == lastLift then
			return
		end
		lastLift = lift
		if lift == "Launching" and isFighter() then
			if state:GetAttribute("HasYard") == true then
				-- No airlock, so no door. The lift is all there is.
				ridesFrom = os.clock()
				return
			end
			ridesFrom = os.clock() + DOOR_SHUTS
			task.wait(DOOR_SHUTS - DOOR_SLAMS)
			if ridesFrom then
				GameSounds.play("DoorShut")
			end
		elseif lift ~= "Launching" and ridesFrom then
			ridesFrom = nil
			if lift == "Raised" then
				GameSounds.play("FightStart")
			end
		end
	end
	yard:GetAttributeChangedSignal("LiftState"):Connect(onLift)
	player:GetAttributeChangedSignal("Lift"):Connect(onLift)

	local xp = player:GetAttribute("XP")
	player:GetAttributeChangedSignal("XP"):Connect(function()
		local was, now = xp, player:GetAttribute("XP")
		xp = now
		-- The first number is what they had saved.
		if typeof(was) ~= "number" or typeof(now) ~= "number" or Levels.at(now) <= Levels.at(was) then
			return
		end
		-- The rest of the pay arrives right after the XP.
		task.wait(RESULT_AFTER)
		if player:GetAttribute("EarnedScrap") ~= nil then
			task.wait(LEVEL_AFTER)
		end
		GameSounds.play("LevelUp")
	end)

	local creaksAt = os.clock() + CREAK_LATEST
	RunService.Heartbeat:Connect(function()
		local now = os.clock()
		if ridesFrom and not isFighter() then
			ridesFrom = nil
		end
		local background: string? = nil
		if not ridesFrom then
			background = place(yard, state)
		elseif now >= ridesFrom then
			-- In the shaft, only the lift is heard.
			background = "Lift"
		end
		if background then
			GameSounds.keep(background, background)
		end
		if background ~= "Arena" then
			creaksAt = now + random:NextNumber(CREAK_SOONEST, CREAK_LATEST)
		elseif now >= creaksAt then
			creaksAt = now + random:NextNumber(CREAK_SOONEST, CREAK_LATEST)
			creak()
		end
	end)
end

return MatchSounds
