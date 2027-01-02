--!strict
-- Finds a match for everyone who pressed FIGHT, among the players of all servers, and brings them there and back. See
-- "Matches on their own servers" in docs/DESIGN.md. TicketStore holds the shared queue, MatchMaker has its rules, and
-- MatchTravel moves the players.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local GameConfig = require(ReplicatedStorage.Shared.GameConfig)
local Maps = require(ReplicatedStorage.Shared.Maps)
local Season = require(ReplicatedStorage.Shared.Season)
local Docks = require(script.Parent.Docks)
local MapRotation = require(script.Parent.MapRotation)
local MatchMaker = require(script.Parent.MatchMaker)
local MatchServers = require(script.Parent.MatchServers)
local MatchTravel = require(script.Parent.MatchTravel)
local Queue = require(script.Parent.Queue)
local Squads = require(script.Parent.Squads)
local TicketStore = require(script.Parent.TicketStore)

local MatchFinder = {}

-- Seconds between two looks at the shared queue.
local LOOK_EVERY = 2
-- After this many seconds without an answer from the shared queue, a squad stops waiting for it.
local GIVE_UP_AFTER = 20

-- A queued squad, by its mode and the lowest user id in it. `reachedAt` is os.clock() of the last answer. While `isBusy`, something about it is under way.
type Search = { ticket: TicketStore.Ticket, players: { Player }, reachedAt: number, isBusy: boolean }

local searches: { [string]: Search } = {}
local isLeading = false

local function isFighting(player: Player): boolean
	local mech = Docks.piloted(player)
	return mech ~= nil and mech:GetAttribute("InMatch") == true
end

-- For those who couldn't get to a match on another server.
local function stayHere(players: { Player }, why: string)
	for _, player in players do
		if not player.Parent then
			continue
		elseif MatchServers.match() then
			-- The match of this server is over, or has begun without them. The hangar servers are the way out.
			Queue.leave(player, `{why}. Press FIGHT to try again`)
		else
			Queue.put(player, "Here", Queue.since(player), `{why}, so you fight on this server`)
		end
	end
end

-- Moves a squad to its match. Those who can't go along right now leave the queue.
local function go(squad: string, search: Search, match: string, place: number?)
	-- Whoever can't come may press FIGHT again while the others are still on their way.
	if searches[squad] == search then
		searches[squad] = nil
	end
	local going: { Player } = {}
	for _, player in search.players do
		if player.Parent and Queue.isIn(player) then
			local why = Queue.refusal(player)
			if why then
				Queue.leave(player, why)
			else
				table.insert(going, player)
			end
		end
	end
	stayHere(MatchTravel.send(going, match, search.ticket.since, place), "The match couldn't be reached")
end

-- One question to the shared queue at a time for each squad. If it breaks, the squad must not hang on forever.
local function work(squad: string, search: Search, run: () -> ())
	search.isBusy = true
	task.spawn(function()
		local ok, problem = pcall(run)
		if not ok then
			warn(`Finding a match for squad {squad} failed: {problem}`)
			if searches[squad] == search then
				searches[squad] = nil
			end
		end
		search.isBusy = false
	end)
end

-- The maps a new match can be on. The ones of season 1 are there before it starts.
local function playable(): { string }
	return Maps.playable(Season.on(os.time() // 86400) or 1)
end

-- Keeps the squad in the queue, and goes once it has a match.
local function refresh(squad: string, search: Search)
	local ticket = search.ticket
	if not ticket.seen and #playable() > 1 then
		local seen: { { string } } = {}
		for index, user in ticket.users do
			seen[index] = TicketStore.seen(user)
		end
		ticket.seen = seen
	end
	local match, isReached, place = TicketStore.refresh(ticket)
	if match then
		go(squad, search, match, place)
	elseif isReached then
		search.reachedAt = os.clock()
	elseif os.clock() - search.reachedAt >= GIVE_UP_AFTER then
		searches[squad] = nil
		stayHere(search.players, "The other servers can't be reached")
	end
end

local function isSame(a: { Player }, b: { Player }): boolean
	if #a ~= #b then
		return false
	end
	for _, player in a do
		if not table.find(b, player) then
			return false
		end
	end
	return true
end

local function search(players: { Player }): Search
	local users: { number } = {}
	local since = math.huge
	-- Nobody gets back into the match they just lost, neither from its own server nor from the hangar.
	local own = MatchServers.match()
	local avoid: { string } = if own then { own } else {}
	for _, player in players do
		table.insert(users, player.UserId)
		local from = MatchTravel.cameFrom(player)
		if from and not table.find(avoid, from) then
			table.insert(avoid, from)
		end
		-- Whoever joins or leaves a queued squad doesn't change how long it has waited.
		since = math.min(since, Queue.since(player))
	end
	return {
		ticket = {
			id = TicketStore.newId(),
			users = users,
			since = since,
			level = Queue.mode(players[1]),
			avoid = avoid,
			match = nil,
		},
		players = players,
		reachedAt = os.clock(),
		isBusy = false,
	}
end

-- The Roblox place of a new match: that of the map its players haven't been on for the longest time. For the map beside
-- the hangar it is the hangar's.
local function placeFor(match: MatchMaker.Match): number
	local histories: { { string } } = {}
	for _, ticket in match.tickets do
		for _, history in ticket.seen or {} do
			table.insert(histories, history)
		end
	end
	local map = Maps.get(MapRotation.forMatch(playable(), histories, function(count)
		return math.random(count)
	end))
	return if map and map.id ~= Maps.HOME then map.place else MatchServers.home()
end

-- Makes the matches of a mode for all servers, if no other server does.
local function lead(mode: string)
	if not TicketStore.takeLead(game.JobId, mode) then
		return
	end
	local waiting = TicketStore.open(mode)
	if not waiting or #waiting == 0 then
		return
	end
	local placed, rest = MatchMaker.fill(waiting, TicketStore.openMatches(mode) or {})
	for _, entry in placed do
		-- One that doesn't get in stays in the queue for the next look.
		TicketStore.join(entry.ticket, entry.match)
	end
	-- A match can be made one look late, and the squad hears of it at their next one. Nobody waits longer than promised.
	for _, match in MatchMaker.make(rest, os.time() + 2 * LOOK_EVERY) do
		TicketStore.start(match, placeFor(match))
	end
end

-- The mode, and the lowest user id among everyone who goes into a match with this player.
local function squadOf(player: Player): string
	local lowest = player.UserId
	for _, mate in Queue.party(player) do
		lowest = math.min(lowest, mate.UserId)
	end
	return `{Queue.mode(player)} {lowest}`
end

local function isSearchedFor(players: { Player }): boolean
	for _, current in searches do
		for _, player in players do
			if table.find(current.players, player) then
				return true
			end
		end
	end
	return false
end

local function look()
	local groups: { [string]: { Player } } = {}
	for _, player in Queue.players("Everywhere") do
		if not MatchTravel.isMoving(player) then
			local squad = squadOf(player)
			groups[squad] = groups[squad] or {}
			table.insert(groups[squad], player)
		end
	end
	for squad, current in table.clone(searches) do
		if not current.isBusy and not isSame(groups[squad] or {}, current.players) then
			-- Somebody came or went, so the squad needs a new ticket. The next look makes it.
			work(squad, current, function()
				local match, place = TicketStore.cancel(current.ticket.id, current.ticket.level)
				if match then
					go(squad, current, match, place)
				else
					searches[squad] = nil
				end
			end)
		end
	end
	for squad, players in groups do
		local current = searches[squad]
		if not current then
			-- Whoever changed squads waits until their old ticket is out of the queue, or they would be in it twice.
			if isSearchedFor(players) then
				continue
			end
			current = search(players)
			searches[squad] = current
		end
		if not current.isBusy then
			work(squad, current, function()
				refresh(squad, current)
			end)
		end
	end
	if next(searches) and not isLeading then
		isLeading = true
		task.spawn(function()
			local isSearched: { [string]: boolean } = {}
			for _, current in searches do
				isSearched[current.ticket.level or ""] = true
			end
			for mode in GameConfig.Levels do
				if isSearched[mode] then
					local ok, problem = pcall(lead, mode)
					if not ok then
						warn(`Making the {mode} matches failed: {problem}`)
					end
				end
			end
			isLeading = false
		end)
	end
end

-- Takes a player out of whichever queue they are in. Returns whether it worked, and why not.
function MatchFinder.leave(player: Player): (boolean, string?)
	-- Behind the loading screen on the way into this server's match. Out of its queue they would never go up, and never go
	-- home either.
	if player:GetAttribute("Arriving") == true then
		return false, "Your match is about to start"
	end
	for squad, current in searches do
		if not table.find(current.players, player) then
			continue
		end
		while current.isBusy and not MatchTravel.isMoving(player) do
			task.wait(0.1)
		end
		if searches[squad] == current and not MatchTravel.isMoving(player) then
			local isAsked = false
			work(squad, current, function()
				local match, place = TicketStore.cancel(current.ticket.id, current.ticket.level)
				isAsked = true
				if match then
					go(squad, current, match, place)
				else
					searches[squad] = nil
				end
			end)
			while not isAsked and current.isBusy do
				task.wait(0.1)
			end
		end
		break
	end
	if MatchTravel.isMoving(player) then
		return false, "You have a match already"
	end
	Queue.leave(player)
	return true, nil
end

-- Moves a player from a match's server to a hangar server, together with those they came with. Returns whether it worked,
-- and why not. While one of those still fights, they wait for them in the hangar of this server.
function MatchFinder.home(player: Player): (boolean, string?)
	if not MatchServers.match() then
		return true, nil
	elseif isFighting(player) then
		return false, "You are in a match"
	elseif Queue.isIn(player) then
		local hasLeft, why = MatchFinder.leave(player)
		if not hasLeft then
			return false, why
		end
	end
	local group = { player }
	for _, mate in Squads.company(player) do
		if isFighting(mate) or mate:GetAttribute("Arriving") == true then
			return true, nil
		elseif not Queue.isIn(mate) then
			table.insert(group, mate)
		end
	end
	task.spawn(function()
		MatchTravel.send(group)
	end)
	return true, nil
end

-- Moves everyone who has nothing left to do on a match's server to a hangar server. Those it doesn't work for stay in the
-- hangar here, so call it again after a while.
function MatchFinder.sendHome()
	local isGoing: { [Player]: boolean } = {}
	for _, player in Players:GetPlayers() do
		local isComing = player:GetAttribute("Arriving") == true
		if isGoing[player] or isComing or Queue.isIn(player) or isFighting(player) or MatchTravel.isMoving(player) then
			continue
		end
		isGoing[player] = true
		for _, mate in Squads.company(player) do
			isGoing[mate] = true
		end
		MatchFinder.home(player)
	end
end

-- Call once the queue of this server is open.
function MatchFinder.start()
	Queue.share(MatchServers.match() ~= nil)
	task.spawn(function()
		while true do
			local ok, problem = pcall(look)
			if not ok then
				warn(`Looking for matches failed: {problem}`)
			end
			task.wait(LOOK_EVERY)
		end
	end)
end

return MatchFinder
