--!strict
-- Runs the match cycle on one hangar server: the break, the ready check, the launch and the fight.
-- Until squads exist, every player is a squad of one.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ArenaLaunch = require(script.Parent.ArenaLaunch)
local ArenaRotation = require(script.Parent.ArenaRotation)
local Docks = require(script.Parent.Docks)
local Fights = require(script.Parent.Fights)
local MatchClock = require(script.Parent.MatchClock)
local MoveGuard = require(script.Parent.MoveGuard)
local ReadyCheck = require(script.Parent.ReadyCheck)
local Scavenging = require(script.Parent.Scavenging)
local Standings = require(script.Parent.Standings)

local Match = {}

-- Seconds between updates.
local TICK = 0.25

type Aboard = { airlock: Model, squad: Player }

-- Every piloted mech that stands in an airlock.
local function findAboard(airlocks: { Model }): { Aboard }
	local aboard: { Aboard } = {}
	for _, player in Players:GetPlayers() do
		local mech = Docks.piloted(player)
		if mech then
			for _, airlock in airlocks do
				if ArenaLaunch.isAboard(airlock, mech) then
					table.insert(aboard, { airlock = airlock, squad = player })
				end
			end
		end
	end
	return aboard
end

-- Moves pilots on foot out of the airlocks, because the floor is about to drop.
local function clearOnFoot(airlocks: { Model })
	for _, player in Players:GetPlayers() do
		local character = player.Character
		if character and character.PrimaryPart and not Docks.piloted(player) then
			for _, airlock in airlocks do
				if ArenaLaunch.isAboard(airlock, character) then
					Docks.bringHome(player)
					break
				end
			end
		end
	end
end

-- Runs forever. `needed` is the fewest ready squads that can start a match.
function Match.run(yard: Model, needed: number)
	local ring = yard:FindFirstChild("HangarRing")
	local folder = ring and ring:FindFirstChild("Airlocks")
	assert(folder, "Missing SoloYard.HangarRing.Airlocks")
	local airlocks: { Model } = {}
	for _, airlock in folder:GetChildren() do
		assert(airlock:IsA("Model"), `Expected a model for {airlock.Name}`)
		table.insert(airlocks, airlock)
	end

	-- Attributes replicate to every client, so the HUD needs no remotes.
	local published = Instance.new("Folder")
	published.Name = "MatchState"
	published.Parent = ReplicatedStorage

	local clock = MatchClock.new()
	local claims: { [Model]: Player } = {}
	local fighters: { [Player]: Model } = {}
	local launched = false
	local failed = false

	local function startBreak()
		table.clear(fighters)
		Fights.clear()
		ArenaRotation.prepareBreak(yard)
	end

	local function startLaunch()
		launched = false
		failed = false
		local squads: { ArenaLaunch.Squad } = {}
		for _, entry in findAboard(airlocks) do
			local mech = Docks.piloted(entry.squad)
			if claims[entry.airlock] == entry.squad and mech then
				fighters[entry.squad] = mech
				mech:SetAttribute("InMatch", true)
				MoveGuard.pause(mech)
				local rider: ArenaLaunch.Rider = { model = mech, player = entry.squad }
				table.insert(squads, { airlock = entry.airlock, riders = { rider } })
			else
				-- Another squad holds this airlock, and its floor is about to drop.
				Docks.dock(entry.squad)
			end
		end
		clearOnFoot(airlocks)
		task.spawn(function()
			local ok, problem = pcall(ArenaLaunch.launch, yard, squads)
			if ok then
				launched = true
			else
				warn(`The launch failed: {problem}`)
				failed = true
			end
		end)
	end

	local function returnFighters()
		for player, mech in fighters do
			if Docks.piloted(player) == mech then
				Docks.dock(player)
			end
		end
	end

	local function startFight()
		local mechs: { Model } = {}
		for player, mech in fighters do
			if Docks.piloted(player) == mech then
				Docks.handOver(player, mech)
				Fights.begin(mech)
				mech:SetAttribute("Armed", true)
				table.insert(mechs, mech)
			end
		end
		Scavenging.begin(yard, mechs)
	end

	local function announceWinner()
		local survivors: { { squad: Player, score: number } } = {}
		for player, mech in fighters do
			if Docks.piloted(player) == mech then
				table.insert(survivors, { squad = player, score = Fights.score(mech) })
			end
		end
		local winner = Standings.winner(survivors)
		published:SetAttribute("Winner", if winner then winner.DisplayName else "")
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
		for player, mech in fighters do
			if Docks.piloted(player) == mech then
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
				startFight()
			elseif entered == "End" then
				announceWinner()
				Scavenging.finish()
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
