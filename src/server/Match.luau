--!strict
-- Runs the match cycle on one hangar server: the break, the ready check, the launch and the fight.
-- Until squads exist, every player is a squad of one.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local ArenaLaunch = require(script.Parent.ArenaLaunch)
local ArenaRotation = require(script.Parent.ArenaRotation)
local Docks = require(script.Parent.Docks)
local Fights = require(script.Parent.Fights)
local MatchClock = require(script.Parent.MatchClock)
local MoveGuard = require(script.Parent.MoveGuard)
local PlayerData = require(script.Parent.PlayerData)
local ReadyCheck = require(script.Parent.ReadyCheck)
local Scavenging = require(script.Parent.Scavenging)
local Showcase = require(script.Parent.Showcase)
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
	-- What each fighter launched with. Pilots who are out can save a new build before the match ends.
	local launchedWith: { [Player]: BuildRules.Build } = {}
	-- How many squads were out before each one that is out now.
	local beaten: { [Player]: number } = {}
	local launched = false
	local failed = false

	local function startBreak()
		table.clear(fighters)
		table.clear(launchedWith)
		table.clear(beaten)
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
				local save = PlayerData.get(entry.squad)
				launchedWith[entry.squad] = if save then save.builds[save.selected] else nil
				mech:SetAttribute("InMatch", true)
				entry.squad:SetAttribute("EarnedScrap", nil)
				entry.squad:SetAttribute("EarnedXP", nil)
				entry.squad:SetAttribute("EarnedCrates", nil)
				entry.squad:SetAttribute("EarnedFeats", nil)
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

	-- Squads that go out in the same moment beat the same number of others.
	local function noteLosses()
		local out = 0
		local lost: { Player } = {}
		for player, mech in fighters do
			if beaten[player] then
				out += 1
			elseif Docks.piloted(player) ~= mech then
				table.insert(lost, player)
			end
		end
		for _, player in lost do
			beaten[player] = out
		end
	end

	local function payEveryone(winner: Player?)
		local out = 0
		for _ in beaten do
			out += 1
		end
		for player, mech in fighters do
			if player.Parent then
				local payout = Fights.payout(mech, beaten[player] or out, player == winner)
				local scrap = payout.scrap + Scavenging.held(mech)
				PlayerData.earn(player, scrap, payout.xp)
				player:SetAttribute("EarnedScrap", scrap)
				player:SetAttribute("EarnedXP", payout.xp)
				local feats = Fights.feats(mech, player == winner)
				local achieved = if feats then PlayerData.recordFeats(player, feats) else {}
				player:SetAttribute("EarnedFeats", table.concat(achieved, " "))
				local crates = if Fights.dealtDamage(mech) then PlayerData.finishFight(player) else {}
				player:SetAttribute("EarnedCrates", table.concat(crates, " "))
				local score, build = Fights.score(mech), launchedWith[player]
				if score > 0 and build then
					task.spawn(function()
						local ok, problem = pcall(Showcase.record, player, score, build)
						if not ok then
							warn(`The leaderboard missed {player.UserId}'s score: {problem}`)
						end
					end)
				end
			end
		end
	end

	local function announceWinner(): Player?
		local survivors: { { squad: Player, score: number } } = {}
		for player, mech in fighters do
			if Docks.piloted(player) == mech then
				table.insert(survivors, { squad = player, score = Fights.score(mech) })
			end
		end
		local winner = Standings.winner(survivors)
		published:SetAttribute("Winner", if winner then winner.DisplayName else "")
		return winner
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

		if clock.phase == "Fight" then
			noteLosses()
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
				noteLosses()
				payEveryone(announceWinner())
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
