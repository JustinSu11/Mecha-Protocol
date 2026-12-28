--!strict
-- Runs the match cycle on one hangar server: the break, the queue, the launch and the fight. A match's own server runs
-- just one of them, and squads can still join it while it is young. See "Matches on their own servers" in docs/DESIGN.md.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Brackets = require(ReplicatedStorage.Shared.Brackets)
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local Scoreboard = require(ReplicatedStorage.Shared.Scoreboard)
local ArenaLaunch = require(script.Parent.ArenaLaunch)
local ArenaRotation = require(script.Parent.ArenaRotation)
local ArenaStorm = require(script.Parent.ArenaStorm)
local Arrivals = require(script.Parent.Arrivals)
local BotPlan = require(script.Parent.BotPlan)
local BotSquads = require(script.Parent.BotSquads)
local Docks = require(script.Parent.Docks)
local Dome = require(script.Parent.Dome)
local Fights = require(script.Parent.Fights)
local Funnels = require(script.Parent.Funnels)
local MatchClock = require(script.Parent.MatchClock)
local MatchFinder = require(script.Parent.MatchFinder)
local MatchPay = require(script.Parent.MatchPay)
local MatchServers = require(script.Parent.MatchServers)
local MatchTravel = require(script.Parent.MatchTravel)
local MechHealth = require(script.Parent.MechHealth)
local MoveGuard = require(script.Parent.MoveGuard)
local Muster = require(script.Parent.Muster)
local PlayerData = require(script.Parent.PlayerData)
local Queue = require(script.Parent.Queue)
local ReadyCheck = require(script.Parent.ReadyCheck)
local Squads = require(script.Parent.Squads)
local TicketStore = require(script.Parent.TicketStore)
local TryDrive = require(script.Parent.TryDrive)
local Standings = require(script.Parent.Standings)

local Match = {}

-- Seconds between updates.
local TICK = 0.25
-- Seconds before a match launches: queued players' screens save and close what is open, and then they get into their
-- mechs, which takes up to a second (Claude's choice).
local CALL_AHEAD, SEAT_AHEAD = 3, 2
-- Seconds from the start of the fight. A match on a server of its own gets late squads this long, and those who are still
-- on their way then may come up until the second one.
local OPEN_FOR, LATEST = 45, 90
-- Seconds between two tries to bring those who stayed on a match's server back to a hangar server.
local HOME_EVERY = 30
-- Seconds between two squads of bots that get built while nobody fights. A player who skips the first fight is in a match 25
-- seconds after a new server started, and at the usual pace only half of the bots were built by then.
local BREAK_BUILD = 1
-- How many seconds before the end of a fight the hangar starts to load for those still in it. A decided fight has 2.5 left.
local HOME_AHEAD = 5

type Aboard = { airlock: Model, squad: number, player: Player, mech: Model }

-- Runs one step, such as the pay of one player. An error is logged and the rest goes on, or one broken player or mech
-- would stop every match on the server for good. Returns whether it worked.
local function guard(what: string, run: () -> ()): boolean
	return (xpcall(run, function(problem)
		warn(`{what} failed: {debug.traceback(tostring(problem))}`)
	end))
end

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

-- How many squads of bots join the `squads` of players who go up in `mechs` mechs, unless an admin picked a number.
local function countBots(mechs: number, squads: number, size: number, airlocks: number, needed: number): number
	if adminBots and squads > 0 then
		return math.clamp(airlocks - math.max(Squads.count(), squads), 0, adminBots)
	end
	return BotPlan.count(mechs, squads, size, Squads.count(), airlocks, needed)
end

-- Whether one of these players is still new, so the bots go easy on everyone.
local function isEasy(players: { Player }): boolean
	local fought: { number } = {}
	for _, player in players do
		guard(`Reading the fights of {player.UserId}`, function()
			local save = PlayerData.get(player)
			table.insert(fought, if save then save.feats.Fights or 0 else 0)
		end)
	end
	return BotPlan.isEasy(fought)
end

local function isTooStrong(mech: Model, limit: number): boolean
	local power = mech:GetAttribute("Power")
	return typeof(power) == "number" and power > limit
end

local function dealtBy(mech: Model): number
	local value = mech:GetAttribute("Dealt")
	return if typeof(value) == "number" then value else 0
end

-- Every piloted mech that stands in an airlock, or that passes another test there.
local function findAboard(airlocks: { Model }, isThere: ((Model, Model) -> boolean)?): { Aboard }
	local test = isThere or ArenaLaunch.isAboard
	local aboard: { Aboard } = {}
	for _, player in Players:GetPlayers() do
		guard(`Looking for {player.UserId} in the airlocks`, function()
			local mech = Docks.piloted(player)
			if mech then
				for _, airlock in airlocks do
					if test(airlock, mech) then
						table.insert(
							aboard,
							{ airlock = airlock, squad = Squads.of(player), player = player, mech = mech }
						)
					end
				end
			end
		end)
	end
	return aboard
end

-- Moves pilots on foot out of the airlocks, because the floor drops.
local function clearOnFoot(airlocks: { Model })
	for _, player in Players:GetPlayers() do
		guard(`Moving {player.UserId} out of an airlock`, function()
			local character = player.Character
			if character and character.PrimaryPart and not Docks.piloted(player) then
				for _, airlock in airlocks do
					if ArenaLaunch.isOver(airlock, character) then
						Docks.bringHome(player)
						break
					end
				end
			end
		end)
	end
end

-- Runs forever. `needed` is the fewest squads that can start a match, and `squadSize` how many bots share one.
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
	-- A hangar with a yard has no airlocks to stand in. There the FIGHT button queues players, as Justin decided on
	-- 2026-12-24. On a map with airlocks, standing in one still does.
	local hasYard = ArenaLaunch.isInYard(airlocks[1])
	if hasYard then
		Queue.open(limit)
	else
		MatchServers.stop()
	end

	-- Attributes replicate to every client, so the HUD needs no remotes.
	local published = Instance.new("Folder")
	published.Name = "MatchState"
	published:SetAttribute("HasYard", hasYard)
	published.Parent = ReplicatedStorage

	local clock = MatchClock.new()
	local claims: { [Model]: number } = {}
	-- Only the levels for squads have it.
	local spacing = yard:GetAttribute("LaneSpacing")
	local function hangar(): BotSquads.Hangar
		local piloted: { Model } = {}
		local homes: { Vector3 } = {}
		local docked: { Player } = {}
		for _, player in Players:GetPlayers() do
			local mech, home = Docks.piloted(player), Docks.homeOf(player)
			if home then
				table.insert(homes, home)
				table.insert(docked, player)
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
			isEasy = isEasy(docked),
		}
	end
	local fighters: { [Player]: Model } = {}
	-- The squad each fighter launched with.
	local squadOf: { [Player]: number } = {}
	-- What each fighter launched with. Pilots who are out can save a new build before the match ends.
	local launchedWith: { [Player]: BuildRules.Build } = {}
	local launched = false
	local failed = false
	-- How many squads went up, bots too.
	local boarded = 0
	-- Who is getting into their mech right now.
	local seating: { [Player]: boolean } = {}
	-- The match that this server is for, if it is a match's own server, and whether that one is over.
	local match: string? = nil
	local isDone = false
	-- When its fight started, as given by os.clock.
	local fightSince = 0
	-- Everyone who fought in it, by user id. They have one life.
	local fought: { [number]: boolean } = {}
	-- The squads that are on their way up after the launch.
	local late: { [Player]: { Player } } = {}
	local homeAt = 0
	-- Whether the hangar already loads for those who still fight.
	local isHomeLoading = false

	local function startBreak()
		for _, player in Players:GetPlayers() do
			player:SetAttribute("Riding", nil)
		end
		table.clear(fighters)
		table.clear(squadOf)
		table.clear(launchedWith)
		BotSquads.clear()
		Fights.clear()
		ArenaStorm.stop()
		MatchPay.clear()
		Funnels.newRound()
		-- Nobody fights here anymore once the match of this server is over.
		if not isDone then
			ArenaRotation.prepareBreak(yard)
		end
		published:SetAttribute("Scoreboard", "")
	end

	-- Puts a player on the list of fighters, before the ride.
	local function enter(player: Player, mech: Model, squad: number)
		fighters[player], squadOf[player] = mech, squad
		local save = PlayerData.get(player)
		launchedWith[player] = if save then save.builds[save.selected] else nil
		mech:SetAttribute("InMatch", true)
		mech:SetAttribute("Ceiling", Dome.ceiling())
		-- Their mech may not be on another player's device, so the loading screen reads this off the player.
		player:SetAttribute("Riding", true)
		MoveGuard.pause(mech)
	end
	-- Whoever didn't make it sits this match out, away from the floor that drops.
	local function leaveOut(player: Player)
		fighters[player], squadOf[player], launchedWith[player] = nil, nil, nil
		player:SetAttribute("Riding", nil)
		guard(`Docking {player.UserId}`, function()
			Docks.dock(player)
		end)
	end

	-- Takes along everyone who waits, and the bots that fill the match. Returns false if no player could come.
	local function startLaunch(): boolean
		launched = false
		failed = false
		local squads: { ArenaLaunch.Squad } = {}
		local riders: { [number]: { ArenaLaunch.Rider } } = {}
		local function ride(player: Player, mech: Model, squad: number, airlock: Model)
			enter(player, mech, squad)
			local together = riders[squad]
			if not together then
				together = {}
				riders[squad] = together
				table.insert(squads, { airlock = airlock, riders = together })
			end
			table.insert(together, { model = mech, player = player })
		end
		if hasYard then
			for _, player in Queue.players() do
				local isIn = guard(`Boarding {player.UserId}`, function()
					local why = Queue.refusal(player)
					if why then
						Queue.keep(player, why)
						return
					end
					-- They started a test drive after they were seated. It never goes into a match.
					if TryDrive.stop(player) then
						Muster.seat(player)
					end
					-- They got into it just before the countdown ended.
					local mech = Docks.piloted(player)
					if mech then
						ride(player, mech, Squads.of(player), airlocks[1])
					else
						Queue.keep(player, "You weren't in your mech when the match started")
					end
				end)
				if not isIn then
					leaveOut(player)
				end
			end
			-- Bots alone never start a match, and nothing has to be changed for the next try.
			if next(fighters) == nil then
				return false
			end
		else
			for _, entry in findAboard(airlocks) do
				local player, mech = entry.player, entry.mech
				local isIn = guard(`Boarding {player.UserId}`, function()
					if claims[entry.airlock] ~= entry.squad or isTooStrong(mech, limit) then
						-- It can't come along, and the floor is about to drop.
						Docks.dock(player)
						return
					end
					ride(player, mech, entry.squad, entry.airlock)
				end)
				if not isIn then
					leaveOut(player)
				end
			end
			clearOnFoot(airlocks)
		end
		MatchPay.begin(Players:GetPlayers())
		Funnels.launched(squadOf)
		local players: { Player } = {}
		for player in fighters do
			table.insert(players, player)
		end
		local bots = countBots(#players, #squads, squadSize, #airlocks, needed)
		if not adminBots then
			bots = BotPlan.boarding(bots, BotSquads.ready(), needed - #squads)
		end
		for _, squad in BotSquads.board(bots, hangar()) do
			local together: { ArenaLaunch.Rider } = {}
			for _, mech in squad.mechs do
				table.insert(together, { model = mech })
			end
			table.insert(squads, { airlock = squad.airlock, riders = together })
		end
		boarded = #squads
		Queue.board(players)
		-- Whoever drove or walked in while the door closed isn't going, and would be left in the pit. The yard has no pits.
		local function sweep()
			if hasYard then
				return
			end
			local used: { Model } = {}
			for _, squad in squads do
				table.insert(used, squad.airlock)
			end
			for _, entry in findAboard(used, ArenaLaunch.isOver) do
				if entry.mech:GetAttribute("InMatch") ~= true then
					guard(`Docking {entry.player.UserId}`, function()
						Docks.dock(entry.player)
					end)
				end
			end
			clearOnFoot(used)
		end
		task.spawn(function()
			local ok, problem = pcall(ArenaLaunch.launch, yard, squads, sweep)
			if ok then
				launched = true
				Queue.launched(players)
			else
				warn(`The launch failed: {problem}`)
				failed = true
			end
		end)
		if match then
			-- From here on, the state of the lifts keeps their loading screen up.
			for player in fighters do
				player:SetAttribute("Arriving", nil)
			end
			Squads.close()
		end
		return true
	end

	local function returnFighters()
		for player, mech in fighters do
			guard(`Docking {player.UserId}`, function()
				if Docks.piloted(player) == mech then
					Docks.dock(player)
				end
			end)
		end
		guard("Removing the bots", BotSquads.remove)
	end

	-- The working mechs that a squad of bots fights. A late squad isn't among them before it is up.
	local function enemiesOf(squad: number): { Model }
		local enemies: { Model } = {}
		for player, mech in fighters do
			if squadOf[player] ~= squad and not late[player] and Docks.piloted(player) == mech then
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

	-- Lets a player's mech fight, once its lift is up.
	local function arm(player: Player, mech: Model, isLate: boolean)
		Docks.handOver(player, mech)
		Fights.begin(mech, isLate)
		MechHealth.newFight(mech)
		mech:SetAttribute("Armed", true)
		if match then
			fought[player.UserId] = true
			MatchTravel.landed(player)
		end
	end

	local function startFight()
		isHomeLoading = false
		if match then
			fightSince = os.clock()
			task.spawn(TicketStore.keepOpen, match, OPEN_FOR)
		end
		guard("Readying the closing circle", function()
			ArenaStorm.start(yard, published)
		end)
		for player, mech in fighters do
			guard(`Starting the fight for {player.UserId}`, function()
				if Docks.piloted(player) == mech then
					arm(player, mech, false)
				end
			end)
		end
		for mech, bot in BotSquads.list() do
			guard(`Starting the fight for {bot.name}`, function()
				if mech.Parent then
					Fights.begin(mech)
					MechHealth.newFight(mech)
					mech:SetAttribute("Armed", true)
				end
			end)
		end
		local players: { Player } = {}
		for player in fighters do
			table.insert(players, player)
		end
		guard("Starting the bots", function()
			BotSquads.start(enemiesOf, isEasy(players))
		end)
	end

	-- Whoever is on the way up when their ride ends early waits for another match.
	local function sendOn(player: Player, why: string)
		late[player] = nil
		player:SetAttribute("Lift", nil)
		if player.Parent then
			leaveOut(player)
			Arrivals.requeue(player, why)
		end
	end

	-- Brings a squad up that came after the launch, on a lift of its own. A squad of bots leaves for it.
	local function bringUp(squad: number, group: { Player })
		for _, player in group do
			late[player] = group
		end
		local riders: { ArenaLaunch.Rider } = {}
		for _, player in group do
			guard(`Boarding {player.UserId} late`, function()
				TryDrive.stop(player)
				Muster.seat(player)
				-- One that began while they got out of a seat never goes into a match either.
				if TryDrive.stop(player) then
					Muster.seat(player)
				end
				local mech, why = Docks.piloted(player), Queue.refusal(player)
				if mech and not why and clock.phase == "Fight" then
					enter(player, mech, squad)
					MatchPay.join(player)
					table.insert(riders, { model = mech, player = player })
				end
			end)
		end
		local isUp = #riders > 0
			and guard("Bringing up a late squad", function()
				ArenaLaunch.join(yard, riders, enemiesOf(0), function(state: string?)
					for _, player in group do
						if late[player] == group and fighters[player] then
							player:SetAttribute("Lift", state)
							player:SetAttribute("Arriving", nil)
						end
					end
					if state == "Launching" then
						BotSquads.sendOff(dealtBy)
					end
				end)
			end)
		local up: { [Player]: number } = {}
		for _, player in group do
			if late[player] ~= group then
				-- The match ended meanwhile.
				continue
			end
			local mech = fighters[player]
			local isReady = isUp and clock.phase == "Fight" and mech ~= nil and Docks.piloted(player) == mech
			if
				not isReady
				or not guard(`Starting the fight for {player.UserId}`, function()
					arm(player, mech, true)
				end)
			then
				sendOn(player, "The match couldn't take you along")
				continue
			end
			late[player] = nil
			up[player] = squadOf[player]
			Queue.leave(player)
		end
		if next(up) then
			Funnels.launched(squadOf, up)
		end
	end

	-- Those who came to this match's server and didn't go up with the launch. They get a lift of their own while the
	-- match is young.
	local function welcome()
		local waiting: { [number]: { Player } } = {}
		for _, player in Queue.players() do
			if fighters[player] or late[player] then
				continue
			elseif fought[player.UserId] then
				Arrivals.dismiss(player, "You already fought in this match")
			elseif isDone or clock.phase == "End" or os.clock() - fightSince >= LATEST then
				Arrivals.requeue(player, "That match was over, so you wait for the next one")
			else
				Funnels.inAirlock(player, os.time() - Queue.since(player))
				local squad = Squads.of(player)
				waiting[squad] = waiting[squad] or {}
				table.insert(waiting[squad], player)
			end
		end
		for squad, group in waiting do
			if Arrivals.isSquadReady(group) then
				task.spawn(bringUp, squad, group)
			end
		end
	end

	-- In Solo a pilot who is out can't win anymore. In a squad the others may still win for them.
	local isAlone = squadSize == 1

	-- Pays the fighters whose mech is gone, so they can leave without losing anything.
	local function payTheDestroyed()
		for player, mech in fighters do
			guard(`Paying {player.UserId}`, function()
				if player.Parent and not late[player] and Docks.piloted(player) ~= mech then
					MatchPay.out(player, mech, launchedWith[player], isAlone)
				end
			end)
		end
	end

	local function payEveryone(winner: number?)
		for player, mech in fighters do
			guard(`Paying {player.UserId}`, function()
				-- The save of someone who moves to another server can be on its way there already.
				if player.Parent and PlayerData.get(player) then
					MatchPay.finish(player, mech, launchedWith[player], squadOf[player] == winner, isAlone)
				end
			end)
		end
	end

	-- The total score of each squad, which ones still have a working mech, and whether any of those are players.
	local function tally(): ({ [number]: number }, { [number]: boolean }, boolean)
		local scores: { [number]: number } = {}
		local alive: { [number]: boolean } = {}
		local hasPlayers = false
		for player, mech in fighters do
			local squad = squadOf[player]
			scores[squad] = scores[squad] or 0
			guard(`Counting {player.UserId}`, function()
				scores[squad] += Fights.score(mech)
				if Docks.piloted(player) == mech then
					alive[squad] = true
					hasPlayers = true
				end
			end)
		end
		for mech, bot in BotSquads.list() do
			scores[bot.squad] = scores[bot.squad] or 0
			guard(`Counting {bot.name}`, function()
				scores[bot.squad] += Fights.score(mech)
				if mech.Parent then
					alive[bot.squad] = true
				end
			end)
		end
		return scores, alive, hasPlayers
	end

	-- Every fighter's score for the HUD. It shows only what the players' mechs already show to their pilots.
	local function board(): { Scoreboard.Row }
		local rows: { Scoreboard.Row } = {}
		for player, mech in fighters do
			guard(`Listing {player.UserId}`, function()
				table.insert(rows, {
					squad = squadOf[player],
					id = player.UserId,
					score = Fights.score(mech),
					dealt = dealtBy(mech),
					alive = Docks.piloted(player) == mech,
					name = player.DisplayName,
				})
			end)
		end
		for mech, bot in BotSquads.list() do
			guard(`Listing {bot.name}`, function()
				table.insert(rows, {
					squad = bot.squad,
					id = 0,
					score = Fights.score(mech),
					dealt = dealtBy(mech),
					alive = mech.Parent ~= nil,
					name = bot.name,
				})
			end)
		end
		return rows
	end

	-- The squad that stood when all others were gone.
	local lastSquad: number? = nil
	local function announceWinner(): number?
		local survivors: { { squad: number, score: number } } = {}
		local scores, alive = tally()
		for squad in alive do
			table.insert(survivors, { squad = squad, score = scores[squad] })
		end
		-- Whoever outlived everyone else has won, also when one of their last shells still gets the winner.
		local winner = Standings.winner(survivors) or (if clock.contested and #survivors == 0 then lastSquad else nil)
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
		-- Someone who moves to another server is done with this match.
		if fighters[player] and player:GetAttribute("Moving") == nil then
			Funnels.leftMatch(player, clock.phase)
		end
		if late[player] then
			-- They never got to fight.
			late[player], fighters[player], squadOf[player], launchedWith[player] = nil, nil, nil, nil
		end
	end)
	-- Justin decided on 2026-12-24 that someone who drops out in the middle of a fight gets what they earned until then.
	PlayerData.beforeLeaving(function(player)
		local mech = fighters[player]
		if mech and clock.phase == "Fight" and not late[player] then
			MatchPay.out(player, mech, launchedWith[player], true)
		end
	end)

	guard("The first break", startBreak)
	-- Only once it is known what this server is for, it is known whether it runs its own matches.
	match = MatchServers.match()
	if MatchServers.isOn() then
		published:SetAttribute("MatchServer", if match then true else nil)
		MatchFinder.start(squadSize)
		if match then
			Arrivals.start()
		end
	end
	-- How many squads and mechs come to this match's server, as far as anyone knows.
	local expected, expectedMechs = 0, 0
	for _, users in MatchServers.expected() do
		expected += 1
		expectedMechs += #users
	end
	-- An admin pressed Start now, so this break launches with the squads that wait, however few.
	local forced = false
	local function update(seconds: number)
		if pending == "start" or pending == "skip" then
			-- With a queue, there is still time to get into the mechs.
			MatchClock.skip(clock, if hasYard then CALL_AHEAD else 0)
			forced = forced or pending == "start"
		elseif pending == "end" then
			MatchClock.finish(clock)
		end
		pending = nil
		-- The squads that wait for the next match, and how many mechs they would bring.
		local isWaiting: { [number]: boolean } = {}
		local mechs = 0
		local shutOut: { [Player]: boolean } = {}
		if match and (isDone or clock.phase == "Fight" or clock.phase == "End") then
			guard("Late players", welcome)
		elseif hasYard then
			for _, player in Queue.players() do
				guard(`Counting {player.UserId} in the queue`, function()
					isWaiting[Squads.of(player)] = true
					mechs += 1
					if clock.phase == "Break" then
						Funnels.inAirlock(player, os.time() - Queue.since(player))
					end
				end)
			end
		elseif clock.phase == "Break" then
			local standing: { { airlock: Model, squad: number } } = {}
			for _, entry in findAboard(airlocks) do
				if not isTooStrong(entry.mech, limit) then
					table.insert(standing, { airlock = entry.airlock, squad = entry.squad })
					mechs += 1
					Funnels.inAirlock(entry.player)
				end
			end
			claims = ReadyCheck.update(claims, standing)
			for _, squad in claims do
				isWaiting[squad] = true
			end
			for _, isThere in { ArenaLaunch.isAboard, ArenaLaunch.isAtDoor } do
				for _, entry in findAboard(airlocks, isThere) do
					if claims[entry.airlock] ~= nil and claims[entry.airlock] ~= entry.squad then
						shutOut[entry.player] = true
					end
				end
			end
		end

		local queued = 0
		for _ in isWaiting do
			queued += 1
		end
		local bots = countBots(mechs, queued, squadSize, #airlocks, needed)
		-- Bots get built one by one, long before anyone waits for them. In a hangar with a yard nobody sees that, so it goes on
		-- through the fight and the results too. Where matches have their own servers, a hangar server only needs them once
		-- it has to run a match itself, and a match's server just once. Both hurry, because someone waits.
		local wanted =
			countBots(math.max(mechs, expectedMechs, 1), math.max(queued, expected, 1), squadSize, #airlocks, needed)
		if MatchServers.isOn() then
			if clock.phase == "Break" then
				BotSquads.gather(if isDone or (not match and mechs == 0) then 0 else wanted, hangar(), os.clock(), 0)
			end
		elseif clock.phase == "Break" or (hasYard and clock.phase ~= "Launch") then
			-- Where they walk through the hangar, they show up one after the other like players.
			local every = if hasYard and clock.phase == "Break" then BREAK_BUILD else nil
			BotSquads.gather(wanted, hangar(), os.clock(), every)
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
			guard("The scoreboard", function()
				published:SetAttribute("Scoreboard", Scoreboard.encode(board()))
			end)
			Fights.tick()
			payTheDestroyed()
			if alive > 0 then
				lastSquad = if alive == 1 then next(working) else nil
			end
		end

		local least = needed
		if failed then
			failed = false
			returnFighters()
			MatchClock.restart(clock)
			guard("Starting the break", startBreak)
		else
			least = if forced then math.min(needed, math.max(queued, 1)) else needed
			local again = true
			for player in fighters do
				again = again and (not player.Parent or Queue.isIn(player))
			end
			local entered = MatchClock.step(clock, seconds, {
				all = Squads.count(),
				queued = queued,
				bots = bots,
				needed = least,
				-- Nobody has to wait for bots that fight on among themselves.
				alive = if hasPlayers then alive else 0,
				boarded = boarded,
				launched = launched,
				again = again,
				searching = ArenaLaunch.isSearching(),
				-- Everyone here came for this match, so it goes as soon as they and the bots are there.
				wait = if not match
					then nil
					elseif Arrivals.isComplete() and BotSquads.ready() >= wanted then 0
					else Arrivals.PATIENCE,
			})
			if entered == "Launch" or entered == "Break" then
				forced = false
			end
			if entered == "Launch" then
				-- Half a launch never gets to the arena, so it starts over.
				local hasRiders = false
				if not guard("Starting the launch", function()
					hasRiders = startLaunch()
				end) then
					failed = true
				elseif not hasRiders then
					MatchClock.restart(clock)
				end
			elseif entered == "Fight" then
				launched = false
				startFight()
			elseif entered == "End" then
				if match then
					task.spawn(TicketStore.close, match)
				end
				for player in table.clone(late) do
					guard(`Sending {player.UserId} on`, function()
						sendOn(player, "That match was over, so you wait for the next one")
					end)
				end
				guard("Ending the closing circle", ArenaStorm.stop)
				-- The final scores, for the results table.
				guard("The final scores", function()
					published:SetAttribute("Scoreboard", Scoreboard.encode(board()))
				end)
				local winner: number? = nil
				guard("Naming the winner", function()
					winner = announceWinner()
				end)
				payEveryone(winner)
				-- Bringing everyone back takes a moment. The screens hear first that the fight is over, or a survivor who is
				-- paid and out of their mech would look like someone whose mech got destroyed.
				published:SetAttribute("Phase", clock.phase)
				published:SetAttribute("TimeLeft", math.ceil(clock.timeLeft))
				returnFighters()
			elseif entered == "Break" then
				-- Changing the arena takes a few seconds, so the results close before it starts.
				published:SetAttribute("Phase", clock.phase)
				published:SetAttribute("TimeLeft", math.ceil(clock.timeLeft))
				if match then
					isDone, homeAt = true, 0
					task.spawn(TicketStore.finish, match)
				end
				guard("Starting the break", startBreak)
			end
		end

		-- Survivors are home as soon as the results come up. Roblox would stop their device until the hangar has loaded, with a
		-- box over the results.
		if clock.phase == "Fight" and not isHomeLoading and (clock.decided or clock.timeLeft <= HOME_AHEAD) then
			isHomeLoading = true
			for player in fighters do
				task.spawn(Docks.load, player)
			end
		end

		-- It leaves a winner alone.
		if clock.phase == "Fight" and not clock.decided then
			guard("The closing circle", function()
				-- No squad has the number 0, so these are all working mechs.
				ArenaStorm.step(clock.timeLeft, seconds, alive, hasPlayers, enemiesOf(0))
			end)
		end

		if match and clock.phase == "Break" and os.clock() >= homeAt then
			-- Everyone who has nothing to wait for here, also those a move failed for.
			homeAt = os.clock() + HOME_EVERY
			guard("Sending everyone home", MatchFinder.sendHome)
		end

		if clock.phase == "Break" then
			-- Players who teamed up, or whose friend's squad was full, get a squad together, now that nobody fights.
			for _, player in Squads.regroup() do
				guard(`Showing the squad of {player.UserId}`, function()
					Docks.refreshSquad(player)
				end)
			end
		end

		published:SetAttribute("Phase", clock.phase)
		published:SetAttribute("TimeLeft", math.ceil(ArenaLaunch.timeLeft() or clock.timeLeft))
		-- The players who wait and the mechs of the bots that would join them now, such as "4 players and 12 bots".
		published:SetAttribute("Players", mechs)
		local joining = if adminBots then bots else BotPlan.boarding(bots, BotSquads.ready(), needed - queued)
		published:SetAttribute("Bots", joining * squadSize)
		published:SetAttribute("Alive", alive)
		published:SetAttribute("AdminBots", adminBots)
		-- Seconds until the launch, while there is going to be one.
		local isComing = hasYard and clock.phase == "Break" and clock.counting and queued + bots >= least
		local untilLaunch = if isComing then clock.timeLeft else math.huge
		for _, player in Players:GetPlayers() do
			guard(`Updating {player.UserId}`, function()
				local isReady = if hasYard then Queue.isIn(player) else isWaiting[Squads.of(player)] == true
				player:SetAttribute("Ready", isReady)
				-- Justin decided on 2026-12-24 that queued players go straight into the match, from wherever they are.
				-- `Mustering` tells their screen to save the builder and to close it and the windows.
				local isGoing = untilLaunch <= CALL_AHEAD and Queue.isIn(player, "Here") and not Queue.refusal(player)
				player:SetAttribute("Mustering", if isGoing or MatchTravel.isMoving(player) then true else nil)
				local isAway = player:GetAttribute("Testing") ~= nil or TryDrive.isOn(player)
				local isToSeat = isAway or not Docks.piloted(player)
				if isGoing and untilLaunch <= SEAT_AHEAD and not seating[player] and isToSeat then
					seating[player] = true
					-- It can wait for them to get out of a seat, so each player has a thread of their own.
					task.spawn(function()
						guard(`Seating {player.UserId}`, function()
							-- A test drive or a tried part never goes into a match.
							TryDrive.stop(player)
							Muster.seat(player)
						end)
						seating[player] = nil
					end)
				end
				-- Someone else was in this airlock first, so standing in it or at its door doesn't count.
				player:SetAttribute("AirlockTaken", if shutOut[player] then true else nil)
				player:SetAttribute("Squadmates", Squads.mates(player))
				player:SetAttribute("Coming", Queue.coming(player))
				local mech = Docks.piloted(player)
				-- The Power limit doesn't matter while they only try a part in the yard.
				local isOver = mech and not TryDrive.isOn(player) and isTooStrong(mech, limit)
				player:SetAttribute("PowerLimit", if isOver then limit else nil)
			end)
		end
	end

	while true do
		local seconds = task.wait(TICK)
		-- Whatever else goes wrong, the loop itself lives on for the next update and the next match.
		guard("The match update", function()
			update(seconds)
		end)
	end
end

return Match
