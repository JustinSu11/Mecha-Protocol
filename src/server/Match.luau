--!strict
-- Runs the match cycle on one hangar server: the break, the ready check, the launch and the fight.
-- Until squads and mechs exist, every player is a squad of one and their character is their mech.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ArenaRotation = require(script.Parent.ArenaRotation)
local Launch = require(script.Parent.Launch)
local MatchClock = require(script.Parent.MatchClock)
local ReadyCheck = require(script.Parent.ReadyCheck)

local Match = {}

-- Seconds between updates.
local TICK = 0.25

type Aboard = { airlock: Instance, squad: Player }

local function livingCharacter(player: Player): Model?
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if character and character.PrimaryPart and humanoid and humanoid.Health > 0 then
		return character
	end
	return nil
end

local function findAboard(airlocks: { Instance }): { Aboard }
	local aboard: { Aboard } = {}
	for _, player in Players:GetPlayers() do
		local character = livingCharacter(player)
		if character then
			for _, airlock in airlocks do
				if Launch.isAboard(airlock, character:GetPivot().Position) then
					table.insert(aboard, { airlock = airlock, squad = player })
				end
			end
		end
	end
	return aboard
end

-- Puts a player back in the hangar with a fresh character.
local function sendToHangar(player: Player)
	task.spawn(function()
		local ok, problem = pcall(function()
			player:LoadCharacterAsync()
		end)
		if not ok then
			warn(`Could not return a player to the hangar: {problem}`)
		end
	end)
end

-- Runs forever. `needed` is the fewest ready squads that can start a match.
function Match.run(yard: Model, needed: number)
	local ring = yard:FindFirstChild("HangarRing")
	local folder = ring and ring:FindFirstChild("Airlocks")
	assert(folder, "Missing SoloYard.HangarRing.Airlocks")
	local airlocks = folder:GetChildren()

	-- Attributes replicate to every client, so the HUD needs no remotes.
	local published = Instance.new("Folder")
	published.Name = "MatchState"
	published.Parent = ReplicatedStorage

	local clock = MatchClock.new()
	local claims: { [Instance]: Player } = {}
	local fighters: { [Player]: Model } = {}
	local launched = false
	local failed = false

	local function setDoors(open: boolean)
		for _, airlock in airlocks do
			Launch.setDoor(airlock, open)
		end
	end

	local function startBreak()
		table.clear(fighters)
		ArenaRotation.prepareBreak(yard)
		Launch.stow(yard)
		setDoors(true)
	end

	local function startLaunch()
		setDoors(false)
		launched = false
		failed = false
		local squads: { Launch.Squad } = {}
		for _, entry in findAboard(airlocks) do
			local character = livingCharacter(entry.squad)
			if claims[entry.airlock] == entry.squad and character then
				fighters[entry.squad] = character
				table.insert(squads, { airlock = entry.airlock, mechs = { character }, players = { entry.squad } })
			else
				-- Another squad holds this airlock, and its floor is about to drop.
				sendToHangar(entry.squad)
			end
		end
		task.spawn(function()
			local ok, problem = pcall(Launch.run, yard, squads)
			if ok then
				launched = true
			else
				warn(`The launch failed: {problem}`)
				failed = true
			end
		end)
	end

	local function returnFighters()
		for player, character in fighters do
			if player.Parent and player.Character == character then
				sendToHangar(player)
			end
		end
	end

	startBreak()
	while true do
		local seconds = task.wait(TICK)
		local collecting = clock.phase == "Break" or clock.phase == "Waiting" or clock.phase == "Countdown"
		claims = if collecting then ReadyCheck.update(claims, findAboard(airlocks)) else {}

		local ready = 0
		local isReady: { [Player]: boolean } = {}
		for _, squad in claims do
			ready += 1
			isReady[squad] = true
		end
		local alive = 0
		for player, character in fighters do
			if player.Parent and livingCharacter(player) == character then
				alive += 1
			end
		end

		if failed then
			failed = false
			returnFighters()
			MatchClock.restart(clock)
			startBreak()
		else
			local entered = MatchClock.step(clock, seconds, {
				all = #Players:GetPlayers(),
				ready = ready,
				needed = needed,
				alive = alive,
				launched = launched,
			})
			if entered == "Launch" then
				startLaunch()
			elseif entered == "Fight" then
				launched = false
				-- The platforms are back up, so the airlocks work as viewing rooms.
				setDoors(true)
			elseif entered == "End" then
				returnFighters()
			elseif entered == "Break" then
				startBreak()
			end
		end

		published:SetAttribute("Phase", clock.phase)
		published:SetAttribute("TimeLeft", math.ceil(clock.timeLeft))
		published:SetAttribute("Ready", ready)
		published:SetAttribute("Needed", needed)
		published:SetAttribute("Alive", alive)
		for _, player in Players:GetPlayers() do
			player:SetAttribute("Ready", isReady[player] == true)
		end
	end
end

return Match
