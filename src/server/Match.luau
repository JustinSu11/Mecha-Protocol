--!strict
-- Runs the match cycle on one hangar server: the break, the ready check, the launch and the fight.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Brackets = require(ReplicatedStorage.Shared.Brackets)
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local Levels = require(ReplicatedStorage.Shared.Levels)
local Scoreboard = require(ReplicatedStorage.Shared.Scoreboard)
local ArenaLaunch = require(script.Parent.ArenaLaunch)
local ArenaRotation = require(script.Parent.ArenaRotation)
local BotPlan = require(script.Parent.BotPlan)
local BotSquads = require(script.Parent.BotSquads)
local ClanHall = require(script.Parent.ClanHall)
local Docks = require(script.Parent.Docks)
local Fights = require(script.Parent.Fights)
local Funnels = require(script.Parent.Funnels)
local MatchClock = require(script.Parent.MatchClock)
local MechHealth = require(script.Parent.MechHealth)
local MoveGuard = require(script.Parent.MoveGuard)
local PlayerData = require(script.Parent.PlayerData)
local ReadyCheck = require(script.Parent.ReadyCheck)
local Scavenging = require(script.Parent.Scavenging)
local ServerBoosts = require(script.Parent.ServerBoosts)
local Showcase = require(script.Parent.Showcase)
local Squads = require(script.Parent.Squads)
local Standings = require(script.Parent.Standings)

local Match = {}

-- Seconds between updates.
local TICK = 0.25

type Aboard = { airlock: Model, squad: number, player: Player, mech: Model }

-- The highest Power that may play on this server. The Bracket attribute on Workspace sets it, such as "Rookie".
local function readLimit(): number
	local name = workspace:GetAttribute("Bracket")
	if name == nil then
		return math.huge
	end
	local limit = if typeof(name) == "string" then Brackets.limit(name) else nil
	assert(limit, `There is no bracket {name}`)
	return limit
end

-- What an admin asked for from the panel, done on the next update.
local pending: MatchClock.Step? = nil
-- How many squads of bots an admin wants in each match. Nothing leaves it to the bracket.
local adminBots: number? = nil

-- How many squads of bots join these players: enough for a match, and more for rookies, unless an admin picked a number.
local function countBots(players: { Player }, squads: number, airlocks: number, needed: number): number
	if adminBots and squads > 0 then
		return math.clamp(airlocks - math.max(Squads.count(), squads), 0, adminBots)
	end
	if workspace:GetAttribute("Bracket") ~= "Rookie" then
		return BotPlan.count(squads, Squads.count(), nil, airlocks, needed)
	end
	-- Players whose save is still loading don't count.
	local lowest = math.huge
	for _, player in players do
		local save = PlayerData.get(player)
		lowest = math.min(lowest, if save then Levels.at(save.xp) else math.huge)
	end
	return BotPlan.count(squads, Squads.count(), lowest, airlocks, needed)
end

local function isTooStrong(mech: Model, limit: number): boolean
	local power = mech:GetAttribute("Power")
	return typeof(power) == "number" and power > limit
end

-- Every piloted mech that stands in an airlock.
local function findAboard(airlocks: { Model }): { Aboard }
	local aboard: { Aboard } = {}
	for _, player in Players:GetPlayers() do
		local mech = Docks.piloted(player)
		if mech then
			for _, airlock in airlocks do
				if ArenaLaunch.isAboard(airlock, mech) then
					table.insert(aboard, { airlock = airlock, squad = Squads.of(player), player = player, mech = mech })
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

-- Runs forever. `needed` is the fewest ready squads that can start a match, and `squadSize` how many bots share one.
-- An admin starts the match now, skips the break, or ends the fight.
function Match.command(step: MatchClock.Step)
	pending = step
end

-- An admin sets how many squads of bots join each match, or nothing to leave it to the bracket.
function Match.setBots(squads: number?)
	adminBots = squads
end

function Match.run(yard: Model, needed: number, squadSize: number)
	local ring = yard:FindFirstChild("HangarRing")
	local folder = ring and ring:FindFirstChild("Airlocks")
	assert(folder, "Missing SoloYard.HangarRing.Airlocks")
	local airlocks: { Model } = {}
	for _, airlock in folder:GetChildren() do
		assert(airlock:IsA("Model"), `Expected a model for {airlock.Name}`)
		table.insert(airlocks, airlock)
	end

	local limit = readLimit()

	-- Attributes replicate to every client, so the HUD needs no remotes.
	local published = Instance.new("Folder")
	published.Name = "MatchState"
	published.Parent = ReplicatedStorage

	local clock = MatchClock.new()
	local claims: { [Model]: number } = {}
	-- Only the levels for squads have it.
	local spacing = yard:GetAttribute("LaneSpacing")
	local function hangar(): BotSquads.Hangar
		local piloted: { Model } = {}
		local homes: { Vector3 } = {}
		for _, player in Players:GetPlayers() do
			local mech, home = Docks.piloted(player), Docks.homeOf(player)
			if home then
				table.insert(homes, home)
			end
			if mech then
				table.insert(piloted, mech)
			end
		end
		return {
			airlocks = airlocks,
			claims = claims,
			piloted = piloted,
			homes = homes,
			size = squadSize,
			spacing = if typeof(spacing) == "number" then spacing else 0,
		}
	end
	local fighters: { [Player]: Model } = {}
	-- The squad each fighter launched with.
	local squadOf: { [Player]: number } = {}
	-- What each fighter launched with. Pilots who are out can save a new build before the match ends.
	local launchedWith: { [Player]: BuildRules.Build } = {}
	local launched = false
	local failed = false

	local function startBreak()
		table.clear(fighters)
		table.clear(squadOf)
		table.clear(launchedWith)
		BotSquads.clear()
		Fights.clear()
		Funnels.newRound()
		ArenaRotation.prepareBreak(yard)
		published:SetAttribute("Scoreboard", "")
	end

	local function startLaunch()
		launched = false
		failed = false
		local squads: { ArenaLaunch.Squad } = {}
		local riders: { [Model]: { ArenaLaunch.Rider } } = {}
		for _, entry in findAboard(airlocks) do
			local player, mech = entry.player, entry.mech
			if claims[entry.airlock] ~= entry.squad or isTooStrong(mech, limit) then
				-- It can't come along, and the floor is about to drop.
				Docks.dock(player)
				continue
			end
			fighters[player], squadOf[player] = mech, entry.squad
			local save = PlayerData.get(player)
			launchedWith[player] = if save then save.builds[save.selected] else nil
			mech:SetAttribute("InMatch", true)
			player:SetAttribute("EarnedScrap", nil)
			player:SetAttribute("EarnedOvertime", nil)
			player:SetAttribute("EarnedXP", nil)
			player:SetAttribute("EarnedCrates", nil)
			player:SetAttribute("EarnedFeats", nil)
			player:SetAttribute("EarnedContracts", nil)
			player:SetAttribute("EarnedMatchRewards", nil)
			player:SetAttribute("Won", nil)
			MoveGuard.pause(mech)
			local together = riders[entry.airlock]
			if not together then
				together = {}
				riders[entry.airlock] = together
				table.insert(squads, { airlock = entry.airlock, riders = together })
			end
			table.insert(together, { model = mech, player = player })
		end
		clearOnFoot(airlocks)
		Funnels.launched(squadOf)
		local players: { Player } = {}
		for player in fighters do
			table.insert(players, player)
		end
		for _, squad in BotSquads.board(countBots(players, #squads, #airlocks, needed), hangar()) do
			local together: { ArenaLaunch.Rider } = {}
			for _, mech in squad.mechs do
				table.insert(together, { model = mech })
			end
			table.insert(squads, { airlock = squad.airlock, riders = together })
		end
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
		BotSquads.remove()
	end

	-- The working mechs that a squad of bots fights.
	local function enemiesOf(squad: number): { Model }
		local enemies: { Model } = {}
		for player, mech in fighters do
			if squadOf[player] ~= squad and Docks.piloted(player) == mech then
				table.insert(enemies, mech)
			end
		end
		for mech, bot in BotSquads.list() do
			if bot.squad ~= squad and mech.Parent then
				table.insert(enemies, mech)
			end
		end
		return enemies
	end

	local function startFight()
		local mechs: { Model } = {}
		for player, mech in fighters do
			if Docks.piloted(player) == mech then
				Docks.handOver(player, mech)
				Fights.begin(mech)
				MechHealth.newFight(mech)
				mech:SetAttribute("Armed", true)
				table.insert(mechs, mech)
			end
		end
		for mech in BotSquads.list() do
			if mech.Parent then
				Fights.begin(mech)
				MechHealth.newFight(mech)
				mech:SetAttribute("Armed", true)
				table.insert(mechs, mech)
			end
		end
		Scavenging.begin(yard, mechs)
		BotSquads.start(enemiesOf)
	end

	local function payEveryone(winner: number?)
		for player, mech in fighters do
			if player.Parent then
				-- Server boosts and Overtime add to the normal pay, never to the Scrap still held from the arena.
				local normal = Fights.payout(mech, squadOf[player] == winner)
				local payout = ServerBoosts.apply(normal)
				local overtime = PlayerData.useOvertime(player, normal.scrap)
				local scrap = payout.scrap + overtime + Scavenging.held(mech)
				PlayerData.earn(player, scrap, payout.xp)
				player:SetAttribute("EarnedScrap", scrap)
				player:SetAttribute("EarnedOvertime", overtime)
				player:SetAttribute("EarnedXP", payout.xp)
				-- Only for the results card. The server already paid the win out.
				player:SetAttribute("Won", squadOf[player] == winner)
				local feats = Fights.feats(mech, squadOf[player] == winner)
				local achieved = if feats then PlayerData.recordFeats(player, feats) else {}
				player:SetAttribute("EarnedFeats", table.concat(achieved, " "))
				local contracts = if feats then PlayerData.recordContracts(player, feats) else {}
				player:SetAttribute("EarnedContracts", table.concat(contracts, " "))
				local rewards = if feats then PlayerData.recordMatchRewards(player, feats) else {}
				player:SetAttribute("EarnedMatchRewards", table.concat(rewards, " "))
				-- As with crates, only a match with damage dealt counts as a day played.
				player:SetAttribute("EarnedRank", if Fights.dealtDamage(mech) then PlayerData.countDay(player) else "")
				Funnels.finished(player, feats, squadOf[player] == winner, scrap)
				local crates = PlayerData.finishFirstMatch(player)
				if Fights.dealtDamage(mech) then
					for _, id in PlayerData.finishFight(player) do
						table.insert(crates, id)
					end
				end
				player:SetAttribute("EarnedCrates", table.concat(crates, " "))
				local score, build = Fights.rankedScore(mech), launchedWith[player]
				if score > 0 and build then
					task.spawn(function()
						local ok, problem = pcall(Showcase.record, player, score, build)
						if not ok then
							warn(`The leaderboard missed {player.UserId}'s score: {problem}`)
						end
						ok, problem = pcall(ClanHall.addScore, player, score)
						if not ok then
							warn(`The clan board missed {player.UserId}'s score: {problem}`)
						end
					end)
				end
			end
		end
	end

	-- The total score of each squad, which ones still have a working mech, and whether any of those are players.
	local function tally(): ({ [number]: number }, { [number]: boolean }, boolean)
		local scores: { [number]: number } = {}
		local alive: { [number]: boolean } = {}
		local hasPlayers = false
		for player, mech in fighters do
			local squad = squadOf[player]
			scores[squad] = (scores[squad] or 0) + Fights.score(mech)
			if Docks.piloted(player) == mech then
				alive[squad] = true
				hasPlayers = true
			end
		end
		for mech, bot in BotSquads.list() do
			scores[bot.squad] = (scores[bot.squad] or 0) + Fights.score(mech)
			if mech.Parent then
				alive[bot.squad] = true
			end
		end
		return scores, alive, hasPlayers
	end

	-- Every fighter's score for the HUD. It shows only what the players' mechs already show to their pilots.
	local function board(): { Scoreboard.Row }
		local rows: { Scoreboard.Row } = {}
		local function dealt(mech: Model): number
			local value = mech:GetAttribute("Dealt")
			return if typeof(value) == "number" then value else 0
		end
		for player, mech in fighters do
			table.insert(rows, {
				squad = squadOf[player],
				id = player.UserId,
				score = Fights.score(mech),
				dealt = dealt(mech),
				alive = Docks.piloted(player) == mech,
				name = player.DisplayName,
			})
		end
		for mech, bot in BotSquads.list() do
			table.insert(rows, {
				squad = bot.squad,
				id = 0,
				score = Fights.score(mech),
				dealt = dealt(mech),
				alive = mech.Parent ~= nil,
				name = bot.name,
			})
		end
		return rows
	end

	local function announceWinner(): number?
		local survivors: { { squad: number, score: number } } = {}
		local scores, alive = tally()
		for squad in alive do
			table.insert(survivors, { squad = squad, score = scores[squad] })
		end
		local winner = Standings.winner(survivors)
		local names: { string } = {}
		for player, squad in squadOf do
			if squad == winner then
				table.insert(names, player.DisplayName)
			end
		end
		for _, bot in BotSquads.list() do
			if bot.squad == winner then
				table.insert(names, bot.name)
			end
		end
		table.sort(names)
		published:SetAttribute("Winner", table.concat(names, " + "))
		return winner
	end

	Players.PlayerRemoving:Connect(function(player)
		if fighters[player] then
			Funnels.leftMatch(player, clock.phase)
		end
	end)

	startBreak()
	-- An admin pressed Start now, so this break launches with the squads that are ready, however few.
	local forced = false
	while true do
		local seconds = task.wait(TICK)
		if pending == "start" or pending == "skip" then
			MatchClock.skip(clock)
			forced = forced or pending == "start"
		elseif pending == "end" then
			MatchClock.finish(clock)
		end
		pending = nil
		local collecting = clock.phase == "Break" or clock.phase == "Waiting" or clock.phase == "Countdown"
		local standing: { { airlock: Model, squad: number } } = {}
		local waiting: { Player } = {}
		for _, entry in if collecting then findAboard(airlocks) else {} do
			if not isTooStrong(entry.mech, limit) then
				table.insert(standing, { airlock = entry.airlock, squad = entry.squad })
				table.insert(waiting, entry.player)
				Funnels.inAirlock(entry.player)
			end
		end
		claims = ReadyCheck.update(claims, standing)

		local ready = 0
		local isReady: { [number]: boolean } = {}
		for _, squad in claims do
			ready += 1
			isReady[squad] = true
		end
		local bots = countBots(waiting, ready, #airlocks, needed)
		local shown = ready + bots
		if collecting then
			-- Enough bots for now and for one more squad of players, so they are there by the time it gets ready.
			local squads = math.min(ready + 1, Squads.count())
			local later = countBots(Players:GetPlayers(), squads, #airlocks, needed)
			BotSquads.gather(math.max(bots, later), hangar(), os.clock())
			shown = BotPlan.shown(ready, bots, BotSquads.arrived(), needed)
		end
		local alive = 0
		local scores, working, hasPlayers = tally()
		for _ in working do
			alive += 1
		end
		for player, mech in fighters do
			mech:SetAttribute("SquadScore", scores[squadOf[player]])
		end
		if clock.phase == "Fight" then
			published:SetAttribute("Scoreboard", Scoreboard.encode(board()))
		end

		if failed then
			failed = false
			returnFighters()
			MatchClock.restart(clock)
			startBreak()
		else
			local entered = MatchClock.step(clock, seconds, {
				all = Squads.count(),
				ready = ready,
				bots = bots,
				needed = if forced then math.min(needed, math.max(ready, 1)) else needed,
				-- Nobody has to wait for bots that fight on among themselves.
				alive = if hasPlayers then alive else 0,
				launched = launched,
			})
			if entered == "Launch" or entered == "Break" then
				forced = false
			end
			if entered == "Launch" then
				startLaunch()
			elseif entered == "Fight" then
				launched = false
				startFight()
			elseif entered == "End" then
				-- The final scores, for the results table.
				published:SetAttribute("Scoreboard", Scoreboard.encode(board()))
				payEveryone(announceWinner())
				Scavenging.finish()
				returnFighters()
			elseif entered == "Break" then
				startBreak()
			end
		end

		if clock.phase == "Break" or clock.phase == "Waiting" then
			-- Players who teamed up, or whose friend's squad was full, get a squad together, now that nobody fights.
			for _, player in Squads.regroup() do
				Docks.refreshSquad(player)
			end
		end

		published:SetAttribute("Phase", clock.phase)
		published:SetAttribute("TimeLeft", math.ceil(clock.timeLeft))
		published:SetAttribute("Ready", shown)
		published:SetAttribute("Needed", needed)
		published:SetAttribute("Alive", alive)
		for _, player in Players:GetPlayers() do
			player:SetAttribute("Ready", isReady[Squads.of(player)] == true)
			player:SetAttribute("Squadmates", Squads.mates(player))
			local mech = Docks.piloted(player)
			player:SetAttribute("PowerLimit", if mech and isTooStrong(mech, limit) then limit else nil)
		end
	end
end

return Match
