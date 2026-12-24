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
local Docks = require(script.Parent.Docks)
local Fights = require(script.Parent.Fights)
local Funnels = require(script.Parent.Funnels)
local MatchClock = require(script.Parent.MatchClock)
local MatchPay = require(script.Parent.MatchPay)
local MechHealth = require(script.Parent.MechHealth)
local MoveGuard = require(script.Parent.MoveGuard)
local PlayerData = require(script.Parent.PlayerData)
local ReadyCheck = require(script.Parent.ReadyCheck)
local Scavenging = require(script.Parent.Scavenging)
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

-- Every piloted mech that stands in an airlock, or that passes another test there.
local function findAboard(airlocks: { Model }, isThere: ((Model, Model) -> boolean)?): { Aboard }
	local test = isThere or ArenaLaunch.isAboard
	local aboard: { Aboard } = {}
	for _, player in Players:GetPlayers() do
		local mech = Docks.piloted(player)
		if mech then
			for _, airlock in airlocks do
				if test(airlock, mech) then
					table.insert(aboard, { airlock = airlock, squad = Squads.of(player), player = player, mech = mech })
				end
			end
		end
	end
	return aboard
end

-- Moves pilots on foot out of the airlocks, because the floor drops.
local function clearOnFoot(airlocks: { Model })
	for _, player in Players:GetPlayers() do
		local character = player.Character
		if character and character.PrimaryPart and not Docks.piloted(player) then
			for _, airlock in airlocks do
				if ArenaLaunch.isOver(airlock, character) then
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
		MatchPay.clear()
		Funnels.newRound()
		ArenaRotation.prepareBreak(yard)
		published:SetAttribute("Scoreboard", "")
	end

	local function startLaunch()
		launched = false
		failed = false
		MatchPay.begin(Players:GetPlayers())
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
		-- Whoever drove or walked in while the door closed isn't going, and would be left in the pit.
		local function sweep()
			local used: { Model } = {}
			for _, squad in squads do
				table.insert(used, squad.airlock)
			end
			for _, entry in findAboard(used, ArenaLaunch.isOver) do
				if entry.mech:GetAttribute("InMatch") ~= true then
					Docks.dock(entry.player)
				end
			end
			clearOnFoot(used)
		end
		task.spawn(function()
			local ok, problem = pcall(ArenaLaunch.launch, yard, squads, sweep)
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
		local fought: { number } = {}
		for player in fighters do
			local save = PlayerData.get(player)
			table.insert(fought, if save then save.feats.Fights or 0 else 0)
		end
		BotSquads.start(enemiesOf, BotPlan.isEasy(fought))
	end

	-- In Solo a pilot who is out can't win anymore. In a squad the others may still win for them.
	local isAlone = squadSize == 1

	-- Pays the fighters whose mech is gone, so they can leave without losing anything.
	local function payTheDestroyed()
		for player, mech in fighters do
			if player.Parent and Docks.piloted(player) ~= mech then
				MatchPay.out(player, mech, launchedWith[player], isAlone)
			end
		end
	end

	local function payEveryone(winner: number?)
		for player, mech in fighters do
			if player.Parent then
				MatchPay.finish(player, mech, launchedWith[player], squadOf[player] == winner, isAlone)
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
		local shutOut: { [Player]: boolean } = {}
		for _, isThere in if collecting then { ArenaLaunch.isAboard, ArenaLaunch.isAtDoor } else {} do
			for _, entry in findAboard(airlocks, isThere) do
				if claims[entry.airlock] ~= nil and claims[entry.airlock] ~= entry.squad then
					shutOut[entry.player] = true
				end
			end
		end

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
			payTheDestroyed()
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
				searching = ArenaLaunch.isSearching(),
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
		published:SetAttribute("AdminBots", adminBots)
		for _, player in Players:GetPlayers() do
			player:SetAttribute("Ready", isReady[Squads.of(player)] == true)
			-- Someone else was in this airlock first, so standing in it or at its door doesn't count.
			player:SetAttribute("AirlockTaken", if shutOut[player] then true else nil)
			player:SetAttribute("Squadmates", Squads.mates(player))
			local mech = Docks.piloted(player)
			player:SetAttribute("PowerLimit", if mech and isTooStrong(mech, limit) then limit else nil)
		end
	end
end

return Match
