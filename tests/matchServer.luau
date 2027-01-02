-- Several servers of the game at once, with the real code for matches on their own servers: the queue, the way there and
-- back, the match loop and the pay. Lifts, mechs, bots and Roblox are stand-ins. What has to happen is from the request
-- of 2026-12-24 and "Matches on their own servers" in the design doc.
local Loading = require("../src/shared/Loading")
local StandIns = require("./lib/standIns")

-- The place with the hangar, with an id as long as Roblox's are, and the experience that all places belong to.
local PLACE, GAME = 125952188173765, 9
-- Seconds between two looks at the servers, how long a trip between two takes, and how long a save takes to load.
local STEP, TRIP = 0.25, 6
-- The stand-in for a lift: its loading screen, and its ride. How long a bot takes to build, in one server's hurry or not.
local LOADS, RIDES = 4, 4.5

local silent = StandIns.silent()

local function object(extra: any?): any
	local values: { [string]: any } = {}
	local value = extra or {}
	value.attributes = values
	value.SetAttribute = function(_, key, new)
		values[key] = new
	end
	value.GetAttribute = function(_, key)
		return values[key]
	end
	return value
end

-- What all servers share: Roblox's memory stores and data stores, and the players on their way.
local clock = 1800000000
local maps: { [string]: { [string]: any } } = {}
local dataStores: any = nil
local areStoresDown = false
-- The attribute MatchServers on Workspace: true, false or not there. And what Roblox does when it is asked for the places
-- of the game: answer or throw.
local isSwitchedOn: boolean? = true
local placeList = "work"
-- The places of the arena maps that have one of their own, and the attribute Bracket in the hangar's place.
local places: { [string]: number } = {}
local bracket: string? = nil
local servers: { [string]: any } = {}
local travellers: { any } = {}
-- What teleports do: go through, throw at once, or never arrive.
local teleports = "work"
local teleportCalls: { any } = {}
local ids = 0

local function memory(kind: string, name: string): any
	local key = `{kind} {name}`
	maps[key] = maps[key] or {}
	local data = maps[key]
	local function check()
		if areStoresDown then
			error("InternalError")
		end
	end
	local function read(id: string): any
		local item = data[id]
		if item and item.expires <= clock then
			data[id] = nil
			return nil
		end
		return item
	end
	return {
		UpdateAsync = function(_, id: string, change: any, life: number)
			check()
			local item = read(id)
			local value, sortKey = change(StandIns.copy(item and item.value), item and item.sortKey)
			if value ~= nil then
				data[id] = { value = StandIns.copy(value), sortKey = sortKey, expires = clock + life }
			end
			return value
		end,
		SetAsync = function(_, id: string, value: any, life: number, sortKey: number?)
			check()
			data[id] = { value = StandIns.copy(value), sortKey = sortKey, expires = clock + life }
		end,
		GetAsync = function(_, id: string)
			check()
			local item = read(id)
			return StandIns.copy(item and item.value)
		end,
		RemoveAsync = function(_, id: string)
			check()
			data[id] = nil
		end,
		GetRangeAsync = function(_, _direction, count: number, lower: any?, upper: any?)
			check()
			local items = {}
			for id in data do
				local item = read(id)
				if
					item
					and (not lower or item.sortKey > lower.sortKey)
					and (not upper or item.sortKey < upper.sortKey)
				then
					table.insert(items, { key = id, value = StandIns.copy(item.value), sortKey = item.sortKey })
				end
			end
			table.sort(items, function(a, b)
				return if a.sortKey ~= b.sortKey then a.sortKey < b.sortKey else a.key < b.key
			end)
			while #items > count do
				table.remove(items)
			end
			return items
		end,
	}
end

local level = "Solo"

-- The Mechyard stands beside the hangar, so it is what matches in the hangar's place are on.
local function mapOf(place: number): string?
	if place == PLACE then
		return "Mechyard"
	end
	for map, its in places do
		if its == place then
			return map
		end
	end
	return nil
end

-- A server like the real one from the start of Main on. `privateId` is empty for a public hangar server, and `place` is the
-- hangar's without one.
local function open(name: string, privateId: string, place: number?): any
	local mechs: { [any]: any } = {}
	local fighting: { [any]: any } = {}
	local yard: any
	local world: any
	local built, buildAt, bots = 0, 0, 0
	local made: any = {
		name = name,
		place = place or PLACE,
		mechs = mechs,
		fighting = fighting,
		players = {},
		-- How many arenas were built, how many late squads came up, and whether a late lift breaks.
		arenas = 0,
		joins = 0,
		joinBreaks = false,
		launches = 0,
		cantSeat = {},
		triesPart = {},
		events = {},
		-- The level that everything tracked about a player carries.
		tracked = {},
		screens = {},
	}
	local function newMech(): any
		local mech = object({ Parent = true })
		mech:SetAttribute("Power", 2000)
		mech.Destroy = function()
			mech.Parent = nil
		end
		return mech
	end
	local function free(player: any)
		local mech = mechs[player]
		if mech then
			mech.Parent = nil
			mechs[player] = nil
		end
	end
	world = StandIns.server({
		["server/ArenaLaunch"] = {
			isInYard = function()
				return true
			end,
			isSearching = function()
				return clock < made.arenaAt + 3
			end,
			timeLeft = function()
				return nil
			end,
			launch = function(_, squads: { any })
				assert(yard:GetAttribute("LiftState") == "Ready", "Launched into an arena that is in use")
				made.launches += 1
				made.squads = squads
				yard:SetAttribute("LiftState", "Loading")
				world.wait(LOADS)
				yard:SetAttribute("LiftState", "Launching")
				world.wait(RIDES)
				yard:SetAttribute("LiftState", "Raised")
			end,
			join = function(_, riders: { any }, others: { any }, _: { any }, show: (string?) -> ())
				assert(yard:GetAttribute("LiftState") == "Raised" and #riders > 0, "Nothing to join")
				for _, rider in riders do
					assert(not table.find(others, rider.model), "A rider counts as standing in the arena")
				end
				show("Loading")
				world.wait(LOADS)
				if made.joinBreaks then
					show(nil)
					error("The lift broke")
				end
				show("Launching")
				world.wait(RIDES)
				show(nil)
				made.joins += 1
			end,
		},
		["server/ArenaRotation"] = {
			prepareBreak = function()
				made.arenas += 1
				made.arenaAt = clock
				yard:SetAttribute("LiftState", "Ready")
			end,
		},
		["server/BotSquads"] = {
			list = function()
				return fighting
			end,
			gather = function(wanted: number, _, now: number, every: number?)
				built = math.min(built, wanted)
				if built < wanted and now >= buildAt then
					built += 1
					buildAt = now + (every or 2.5)
				end
			end,
			ready = function()
				return built
			end,
			board = function(count: number, _, teams: { number }?)
				local squads = {}
				for index = 1, count do
					bots += 1
					local side = if teams then teams[index] else 1000 + bots
					local mech = newMech()
					mech:SetAttribute("Dealt", bots)
					fighting[mech] = { squad = side, name = `Bot{bots}` }
					table.insert(squads, { airlock = {}, mechs = { mech }, side = side })
				end
				built = 0
				return squads
			end,
			start = function() end,
			sendOff = function(dealt: (any) -> number, team: number?): boolean
				local least: any = nil
				for mech, bot in fighting do
					if
						mech.Parent
						and (not team or bot.squad == team)
						and (not least or dealt(mech) < dealt(least))
					then
						least = mech
					end
				end
				if not least then
					return false
				end
				least.Parent = nil
				fighting[least] = nil
				return true
			end,
			remove = function()
				for mech in fighting do
					mech.Parent = nil
				end
			end,
			clear = function()
				table.clear(fighting)
			end,
		},
		["server/Docks"] = setmetatable({
			piloted = function(player: any)
				local mech = mechs[player]
				return if mech and mech.Parent and player.Parent then mech else nil
			end,
			homeOf = function()
				return nil
			end,
			dock = free,
		}, { __index = silent }),
		["server/Muster"] = {
			seat = function(player: any): boolean
				world.wait(0.5)
				if made.cantSeat[player.UserId] or not player.Parent then
					return false
				end
				mechs[player] = mechs[player] or newMech()
				-- They press TRY while they get out of their seat, so a mech with a part for sale stands there now.
				if made.triesPart[player.UserId] then
					made.triesPart[player.UserId] = nil
					mechs[player] = newMech()
					mechs[player].tried = true
					player:SetAttribute("Trying", "a part for sale")
				end
				return true
			end,
		},
		["server/TryDrive"] = {
			isOn = function(player: any)
				return player:GetAttribute("Trying") ~= nil
			end,
			stop = function(player: any): boolean
				if player:GetAttribute("Trying") == nil then
					return false
				end
				player:SetAttribute("Trying", nil)
				free(player)
				return true
			end,
		},
		["server/Dome"] = {
			ceiling = function()
				return 1800
			end,
		},
		["server/Tracking"] = setmetatable({
			event = function(player: any, event: string, value: number?, detail: string?)
				table.insert(made.events, { user = player.UserId, name = event, value = value, detail = detail })
			end,
			newSession = function()
				return "session"
			end,
			setFields = function(player: any, _, second: string)
				made.tracked[player.UserId] = second
			end,
		}, { __index = silent }),
		["server/RandomItemPolicy"] = {
			allows = function()
				return true
			end,
		},
		["server/FriendsHere"] = {
			count = function()
				return 0
			end,
		},
		["server/Admins"] = {
			isAdmin = function()
				return false
			end,
		},
		["server/ArenaStorm"] = silent,
		["server/MechHealth"] = silent,
		["server/MoveGuard"] = silent,
		["server/ClanHall"] = silent,
		["server/Showcase"] = silent,
	})
	made.world = world
	-- Time is the same everywhere.
	world.now = clock
	world.game.PlaceId, world.game.JobId, world.game.GameId = made.place, name, GAME
	world.game.PrivateServerId, world.game.PrivateServerOwnerId = privateId, 0
	-- What somebody set on Workspace in Studio. Nobody did in the place of an arena map.
	local set: { [string]: any } = {}
	if made.place == PLACE then
		set.MatchServers, set.Bracket = isSwitchedOn, bracket
		set.Level = if level == "Solo" then nil else level
	end
	made.set = set
	world.workspace.GetAttribute = function(_, asked: string): any
		return set[asked]
	end
	world.workspace.SetAttribute = function(_, asked: string, value: any)
		set[asked] = value
	end
	world.services.ServerStorage = {}
	world.load("shared/GameConfig").Levels[level].placeId = PLACE
	local Maps = world.load("shared/Maps")
	world.services.AssetService = {
		GetGamePlacesAsync = function()
			if placeList == "throw" then
				error("The places can't be read")
			end
			-- One place on each page, the hangar's first.
			local entries: { any } = { { Name = "Mecha Protocol", PlaceId = PLACE } }
			for _, map in Maps.list do
				if places[map.id] then
					table.insert(entries, { Name = map.name, PlaceId = places[map.id] })
				end
			end
			local page: any = { at = 1, IsFinished = #entries == 1 }
			function page.GetCurrentPage()
				return { entries[page.at] }
			end
			function page.AdvanceToNextPageAsync()
				page.at += 1
				page.IsFinished = page.at == #entries
			end
			return page
		end,
	}
	dataStores = dataStores or world.services.DataStoreService
	world.services.DataStoreService = dataStores
	world.services.MemoryStoreService = {
		GetSortedMap = function(_, asked: string)
			return memory("sorted", asked)
		end,
		GetHashMap = function(_, asked: string)
			return memory("hash", asked)
		end,
	}
	world.services.HttpService = {
		GenerateGUID = function()
			ids += 1
			return `id{ids}`
		end,
	}
	local failed: { any } = {}
	world.services.TeleportService = {
		TeleportInitFailed = {
			Connect = function(_, handler: any)
				table.insert(failed, handler)
			end,
		},
		TeleportAsync = function(_, target: number, group: { any }, options: any)
			assert(target == PLACE or (mapOf(target) and options.ReservedServerId), "Sent to a place without a server")
			table.insert(teleportCalls, { from = name, to = options.ReservedServerId, count = #group })
			if teleports == "throw" then
				error("Teleports are down")
			elseif teleports == "never" then
				return
			end
			for _, player in group do
				assert(player.Parent, "Sent someone who had left")
				table.insert(travellers, {
					player = player,
					from = made,
					leaves = clock + 1,
					lands = clock + 1 + TRIP,
					to = options.ReservedServerId,
					place = target,
					data = options.teleportData,
				})
			end
		end,
	}

	local airlocks = {}
	for index = 1, 32 do
		airlocks[index] = object({
			Name = `Airlock{index}`,
			IsA = function()
				return true
			end,
		})
	end
	local function holds(child: any): any
		return {
			FindFirstChild = function()
				return child
			end,
			GetChildren = function()
				return airlocks
			end,
		}
	end
	yard = object(holds(holds(holds(nil))))
	made.yard = yard
	made.arenaAt = clock

	-- The order of Main.
	world.load("server/MatchServers").start()
	world.load("server/PlayerData").start()
	-- Reading a file would end the coroutine below early, so everything is read before.
	made.data = world.load("server/PlayerData")
	made.fights = world.load("server/Fights")
	made.teams = world.load("server/Squads")
	made.boosts = world.load("server/ServerBoosts")
	made.match = world.load("server/Match")
	for _, module in { "LevelMap", "Funnels", "TicketStore", "MatchTravel", "Remotes/Fight" } do
		world.load(`server/{module}`)
	end
	local loop = coroutine.create(function()
		world.load("server/MatchServers").match()
		local ownLevel = world.load("server/LevelMap").level()
		assert(privateId ~= "" or ownLevel == level, `This server is for {ownLevel}`)
		world.load("server/Squads").start(3)
		world.load("server/Funnels").start(ownLevel)
		world.load("server/TicketStore").setup(ownLevel, set.Bracket or "Any")
		world.load("server/MatchTravel").start()
		world.load("server/Remotes/Fight").start()
		made.match.run(yard, 4, ownLevel)
	end)
	local ok, problem = coroutine.resume(loop)
	assert(ok, problem)
	function made.state(attribute: string): any
		local state = world.made.MatchState
		return state and state:GetAttribute(attribute)
	end
	servers[if privateId == "" then name else privateId] = made
	return made
end

-- A player's own screen: where the loading screen takes them now. It goes by the attributes, as on their device.
local function look(server: any, player: any)
	local screen = server.screens[player]
	local mech = server.mechs[player]
	local isLoaded = player:GetAttribute("XP") ~= nil
	screen.shows = Loading.shows(screen.memo, {
		isInMatch = mech ~= nil and mech:GetAttribute("InMatch") == true,
		lift = Loading.lift(player:GetAttribute("Lift"), server.yard:GetAttribute("LiftState")),
		moving = player:GetAttribute("Moving"),
		arriving = player:GetAttribute("Arriving") == true,
		isLoaded = isLoaded,
		isReady = isLoaded,
	}, clock)
	assert(
		player:GetAttribute("Moving") == nil or player:GetAttribute("Mustering") == true,
		"The builder could open again on the way out"
	)
	-- Whoever is on the way to a match sees the hangar of its server only when they don't get into it.
	if server.state("MatchServer") and not screen.shows and screen.isNew then
		screen.isNew = false
		local isUp = mech ~= nil and mech:GetAttribute("InMatch") == true
		screen.sawHangar = not isUp
	end
end

local function enter(server: any, user: number, data: any?): any
	local player = server.world.join(user, data)
	server.players[user] = player
	local way = Loading.arrived(if data then data.TeleportData else nil, nil)
	server.screens[player] = { memo = Loading.new(way, TRIP), isNew = way == "Match", sawHangar = false }
	return player
end

local home: any = nil

local function pass(seconds: number)
	for _ = 1, seconds / STEP do
		clock += STEP
		for _, traveller in table.clone(travellers) do
			local from = traveller.from
			if not traveller.hasLeft and clock >= traveller.leaves then
				traveller.hasLeft = true
				if traveller.player.Parent then
					from.world.leave(traveller.player)
					from.players[traveller.player.UserId] = nil
				end
			end
			if clock >= traveller.lands then
				table.remove(travellers, table.find(travellers, traveller) :: number)
				local to = if traveller.to
					then servers[traveller.to] or open(traveller.to, traveller.to, traveller.place)
					else home
				assert(to.place == traveller.place, "Sent to the same match in another place")
				enter(
					to,
					traveller.player.UserId,
					{ SourceGameId = GAME, TeleportData = StandIns.copy(traveller.data) }
				)
			end
		end
		for name, server in servers do
			server.world.pass(clock - server.world.now)
			assert(#server.world.errors == 0, `{name}: {server.world.errors[1]}`)
			for _, warning in server.world.warnings do
				assert(not string.find(warning, "attempt to", 1, true), `{name}: {warning}`)
			end
			for _, player in server.players do
				look(server, player)
			end
		end
	end
end

local function passUntil(what: string, seconds: number, test: () -> boolean): number
	local began = clock
	while not test() do
		assert(clock - began < seconds, `Waited {seconds} seconds, and still not: {what}`)
		pass(STEP)
	end
	return clock - began
end

-- Where a player is now, or nothing while they travel.
local function where(user: number): (any, any)
	for _, server in servers do
		if server.players[user] then
			return server, server.players[user]
		end
	end
	return nil, nil
end

local function isIn(user: number, server: any): boolean
	return (where(user)) == server
end

local function mechOf(user: number): any
	local server, player = where(user)
	return if server then server.mechs[player] else nil
end

-- Whether their mech is up in an arena and can fight.
local function isArmed(user: number): boolean
	local mech = mechOf(user)
	return mech ~= nil and mech:GetAttribute("Armed") == true
end

local function press(user: number, answer: any?): (boolean, string?)
	local server, player = where(user)
	assert(server, `Player {user} is on the way`)
	local ask = server.world.made.Fight.OnServerInvoke
	local result: any = nil
	local thread = coroutine.create(function()
		result = table.pack(ask(player, if answer == nil then true else answer))
	end)
	-- It can wait, and only the server's own clock wakes it.
	local ok, problem = coroutine.resume(thread)
	assert(ok, problem)
	passUntil("an answer to FIGHT", 30, function()
		return result ~= nil
	end)
	return result[1], result[2]
end

local function destroy(user: number)
	local server, player = where(user)
	server.mechs[player].Parent = nil
	server.mechs[player] = nil
end

local function countBots(server: any): number
	local count = 0
	for mech in server.fighting do
		count += if mech.Parent then 1 else 0
	end
	return count
end

-- Starts over with public hangar servers for this level, and returns them.
local function start(count: number, newLevel: string?): { any }
	level = newLevel or "Solo"
	areStoresDown, teleports = false, "work"
	table.clear(maps)
	table.clear(servers)
	table.clear(travellers)
	table.clear(teleportCalls)
	dataStores = nil
	local list = {}
	for index = 1, count do
		list[index] = open(`hangar{index}`, "")
	end
	home = list[1]
	return list
end

-- Someone who has played before and stands in the hangar. They can have come after a friend.
local function arrive(server: any, user: number, friend: number?): any
	local player = enter(server, user, { follows = friend })
	pass(1)
	assert(server.data.get(player), "Their save didn't load")
	server.data.finishFirstFight(player, true)
	return player
end

local function scrapOf(user: number): number
	local server, player = where(user)
	return server.data.get(player).scrap
end

-- Players from two hangar servers get into one match, on a server of its own.
do
	local hangars = start(2)
	for user = 1, 3 do
		arrive(hangars[if user == 3 then 2 else 1], user)
	end
	local pressed = clock
	for user = 1, 3 do
		assert(press(user))
		local _, player = where(user)
		assert(player:GetAttribute("Queued") == true)
		local ends = player:GetAttribute("SearchEnds")
		assert(ends and ends <= clock + 20, "FIGHT waits longer than 20 seconds")
	end
	passUntil("the match for the first one", 20 - (clock - pressed), function()
		local _, player = where(1)
		return player:GetAttribute("Moving") == "Match"
	end)
	print(`The match was found {clock - pressed} seconds after the first press`)
	passUntil("all three on their way", 6, function()
		return not where(1) and not where(2) and not where(3)
	end)
	pass(TRIP + 1)
	local server = (where(1))
	assert(server and server ~= hangars[1] and server ~= hangars[2], "The match runs on a hangar server")
	assert(isIn(2, server) and isIn(3, server), "They are in different matches")
	assert(server.state("MatchServer") == true)
	local rest = passUntil("the fight", 30, function()
		return isArmed(1) and isArmed(2) and isArmed(3)
	end)
	print(`They were fighting {rest} seconds after they arrived`)
	assert(server.launches == 1 and countBots(server) == 13, `{countBots(server)} bots fill the match to 16`)
	for user = 1, 3 do
		local _, player = where(user)
		assert(not server.screens[player].sawHangar, "Someone saw the hangar of the match's server on the way in")
		assert(player:GetAttribute("Queued") == nil and player:GetAttribute("Arriving") == nil)
	end
	assert(hangars[1].launches == 0 and hangars[2].launches == 0)

	-- Someone who presses FIGHT within the first 45 seconds takes a bot's place.
	arrive(hangars[2], 4)
	pass(15)
	assert(press(4))
	pass(5)
	passUntil("the late player in the match", 40, function()
		return isArmed(4)
	end)
	assert(isIn(4, server) and server.joins == 1, "The late player is in another match")
	assert(countBots(server) == 12, "No bot left for them")
	local _, late = where(4)
	assert(not server.screens[late].sawHangar, "The late player saw the hangar on the way in")
	assert(isArmed(1) and isArmed(2) and isArmed(3))

	-- Whoever is out is paid right away. FIGHT AGAIN leads into the next match, never back into this one.
	local before = scrapOf(1)
	server.fights.record(mechOf(1), mechOf(2), 900, "Shot", 2000)
	assert(not press(1, "home"), "Someone left for the hangar in the middle of their fight")
	destroy(1)
	pass(1)
	local paid = scrapOf(1) - before
	assert(paid > 0, "Nobody paid the one who is out")
	assert(press(1))
	passUntil("the second match", 60, function()
		return isArmed(1)
	end)
	local second = (where(1))
	assert(second ~= server and second.state("MatchServer") == true, "They are back in the same match")
	assert(scrapOf(1) == before + paid, "Their Scrap didn't come along")
	assert(isIn(2, server) and isIn(3, server), "The others had to go too")

	-- After 45 seconds nobody gets in anymore.
	arrive(hangars[1], 5)
	pass(50)
	assert(press(5))
	passUntil("a third match", 60, function()
		return isArmed(5)
	end)
	assert(not isIn(5, server) and not isIn(5, second), "Someone came into a match that was closed")

	-- HANGAR brings someone who is out to a hangar server.
	destroy(2)
	pass(1)
	assert(press(2, "home"))
	passUntil("the hangar", 15, function()
		return isIn(2, hangars[1])
	end)

	-- At the end the others are paid and see the results. Whoever presses nothing goes to a hangar server.
	server.fights.record(mechOf(3), mechOf(4), 900, "Shot", 2000)
	before = scrapOf(3)
	server.match.command("end")
	pass(1)
	assert(server.state("Phase") == "End" and scrapOf(3) > before, "Nobody was paid at the end")
	pass(8)
	assert(isIn(3, server) and isIn(4, server), "The results closed too early")
	passUntil("everyone home", 20, function()
		return isIn(3, hangars[1]) and isIn(4, hangars[1])
	end)
	assert(server.arenas == 1 and server.launches == 1, "A match's server built another arena")
	local _, back = where(3)
	assert(back:GetAttribute("Queued") == nil and back:GetAttribute("Moving") == nil)
	for _, event in server.events do
		assert(event.name ~= "LeftMidMatch", "Someone who went back to the hangar counts as having quit")
	end
end

-- FIGHT AGAIN on the results: straight into the next match, together with those who do the same.
do
	local hangars = start(1)
	for user = 11, 12 do
		arrive(hangars[1], user)
		assert(press(user))
	end
	passUntil("the fight", 60, function()
		return isArmed(11) and isArmed(12)
	end)
	local server = (where(11))
	server.match.command("end")
	pass(1)
	assert(press(11) and press(12))
	passUntil("the next fight", 60, function()
		return isArmed(11) and isArmed(12)
	end)
	local second = (where(11))
	assert(second ~= server and isIn(12, second), "They didn't get into one new match")
	assert(hangars[1].players[11] == nil and second.state("MatchServer") == true)
	for _, call in teleportCalls do
		assert(call.to ~= nil, "Someone went over a hangar server")
	end
end

-- If the shared queue can't be reached, the match runs on the hangar server after 20 seconds.
do
	local hangar = start(1)[1]
	arrive(hangar, 21)
	pass(20)
	assert(hangar.launches == 0)
	areStoresDown = true
	assert(press(21))
	passUntil("a match on the hangar server", 50, function()
		return isArmed(21)
	end)
	assert(isIn(21, hangar) and #teleportCalls == 0 and countBots(hangar) == 15, "It isn't the usual match")
	-- That server goes on as a hangar server.
	areStoresDown = false
	hangar.match.command("end")
	pass(15)
	assert(hangar.arenas == 2 and hangar.state("MatchServer") == nil)
	assert(press(21))
	passUntil("a match on its own server", 60, function()
		return isArmed(21)
	end)
	assert(not isIn(21, hangar), "It never used match servers again")
end

-- A move that fails 5 times ends the same way, and the player still has their save.
do
	local hangar = start(1)[1]
	arrive(hangar, 31)
	local had = scrapOf(31)
	teleports = "throw"
	assert(press(31))
	passUntil("a match on the hangar server", 75, function()
		return isArmed(31)
	end)
	assert(isIn(31, hangar) and #teleportCalls == 5, `Tried {#teleportCalls} times`)
	assert(scrapOf(31) == had)
	local _, player = where(31)
	assert(player:GetAttribute("Moving") == nil and player:GetAttribute("Mustering") == nil)
end

-- Friends who play together go together, stay a squad there, and can't leave without each other.
do
	local hangars = start(2, "Teams")
	arrive(hangars[1], 41)
	arrive(hangars[1], 42, 41)
	arrive(hangars[2], 43)
	assert(press(41))
	local _, mate = where(42)
	assert(mate:GetAttribute("Queued") == true, "FIGHT queues the whole squad")
	assert(press(43))
	passUntil("the fight", 60, function()
		return isArmed(41) and isArmed(42) and isArmed(43)
	end)
	local server, one = where(41)
	local two = server.players[42]
	assert(server.teams.together(one, two), "They aren't a squad anymore")
	assert(
		#server.teams.company(one) == 1 and server.teams.company(one)[1] == two,
		"They would lose each other next time"
	)
	assert(not server.teams.together(one, server.players[43]))
	-- One of them is out. FIGHT AGAIN has to wait for the other, and HANGAR waits there for them.
	destroy(41)
	pass(1)
	local worked, why = press(41)
	assert(not worked and why and string.find(why, "Pilot42", 1, true), "They left without their friend")
	pass(1)
	assert(press(41, "home"))
	pass(10)
	assert(isIn(41, server), "They left without their friend")
	destroy(42)
	pass(1)
	assert(press(41))
	assert(server.players[42]:GetAttribute("Queued") == true)
	passUntil("the next fight", 60, function()
		return isArmed(41) and isArmed(42)
	end)
	server, one = where(41)
	assert(server.teams.together(one, server.players[42]) and #server.teams.company(one) == 1)
end

-- A friend who arrives later is about to fight, so FIGHT AGAIN waits for them instead of leading nowhere.
do
	local hangars = start(2, "Teams")
	arrive(hangars[1], 44)
	arrive(hangars[1], 45, 44)
	arrive(hangars[2], 46)
	assert(press(44) and press(46))
	passUntil("all three on their way", 30, function()
		return not where(44) and not where(45) and not where(46)
	end)
	for _, traveller in travellers do
		if traveller.player.UserId == 45 then
			traveller.lands += 20
		end
	end
	passUntil("the friend on the match's server", 40, function()
		return isArmed(44) and where(45) ~= nil
	end)
	local server = (where(44))
	destroy(44)
	pass(1)
	assert(not isArmed(45), "This test wants the friend still on the way up")
	local worked, why = press(44)
	assert(not worked and why and string.find(why, "Pilot45", 1, true), "FIGHT AGAIN worked without the friend")
	passUntil("the friend in the match", 30, function()
		return isArmed(45)
	end)
	assert(isIn(44, server) and isIn(45, server))
	destroy(45)
	pass(1)
	assert(press(44))
	passUntil("their next fight", 60, function()
		return isArmed(44) and isArmed(45)
	end)
	assert(isIn(45, (where(44))) and not isIn(44, server))
end

-- Strangers never share a squad: a press only counts for the one who pressed.
do
	local hangars = start(2, "Teams")
	arrive(hangars[1], 47)
	arrive(hangars[2], 48)
	assert(press(47) and press(48))
	passUntil("the fight", 60, function()
		return isArmed(47) and isArmed(48)
	end)
	local server, one = where(47)
	local two = server.players[48]
	assert(not server.teams.together(one, two), "The server put strangers into one squad")
	assert(one:GetAttribute("Side") ~= two:GetAttribute("Side"), "Two strangers make the teams uneven")
	destroy(47)
	destroy(48)
	pass(1)
	assert(one:GetAttribute("Coming") == "", "The button says that the stranger comes along")
	assert(press(47))
	pass(1)
	assert(two:GetAttribute("Queued") == nil, "A stranger's press took them along")
end

-- Two big teams, picked beside FIGHT in the same hangar as Solo (Justin, 2027-01-02). Friends fight side by side there,
-- and against each other in Solo. Both teams are equally big, and a late player gets the place of a bot of their team.
do
	local hangars = start(2)
	for user = 201, 203 do
		arrive(hangars[1], user, if user > 201 then 201 else nil)
	end
	arrive(hangars[1], 204)
	arrive(hangars[2], 205)
	pass(1)
	local _, loner = where(204)
	local _, host = where(201)
	assert(loner:GetAttribute("Mode") == "Solo" and host:GetAttribute("Mode") == "Teams")
	assert(press(204, "Solo") and not press(204, "Duo"))
	pass(1)
	assert(press(205, "Teams"))
	pass(1)
	assert(press(201) and press(204) and press(205))
	pass(1)
	assert(not press(204, "Teams"), "Someone changed the mode while they wait")
	passUntil("both fights", 60, function()
		return isArmed(201) and isArmed(202) and isArmed(203) and isArmed(204) and isArmed(205)
	end)
	local server = (where(201))
	assert(isIn(202, server) and isIn(203, server) and isIn(205, server), "A Teams match lost someone")
	assert(not isIn(204, server), "Someone who picked Solo is in a Teams match")
	assert(server.state("Mode") == "Teams" and (where(204)).state("Mode") == "Solo")
	local function side(user: number): number
		return mechOf(user):GetAttribute("Squad")
	end
	local function sizes(): (number, number)
		local own, others = 0, 0
		for _, user in { 201, 202, 203, 205 } do
			own += if side(user) == side(201) then 1 else 0
			others += if side(user) ~= side(201) then 1 else 0
		end
		for mech, bot in server.fighting do
			if mech.Parent then
				own += if bot.squad == side(201) then 1 else 0
				others += if bot.squad ~= side(201) then 1 else 0
			end
		end
		return own, others
	end
	assert(side(202) == side(201) and side(203) == side(201), "Friends are on two teams")
	local own, others = sizes()
	assert(own == others and own + others >= 16, `{own} against {others}`)
	assert(side(205) ~= side(201), "The stranger isn't on the other team")

	-- A late friend comes up on the same team, and the teams stay even.
	arrive(hangars[1], 206)
	pass(1)
	assert(press(206, "Teams"))
	pass(1)
	assert(press(206))
	passUntil("the late player", 40, function()
		return isArmed(206)
	end)
	own, others = sizes()
	if side(206) == side(201) then
		own += 1
	else
		others += 1
	end
	assert(isIn(206, server) and own == others, `{own} against {others} after a late player`)

	-- One life: who is out waits for their team, which still wins for them.
	local before = scrapOf(203)
	server.fights.record(mechOf(203), mechOf(205), 900, "Shot", 2000)
	destroy(203)
	pass(1)
	assert(server.state("Phase") == "Fight", "The fight ended with one of the team out")
	local paid = scrapOf(203) - before
	assert(paid > 0)
	local team = side(201)
	for mech, bot in server.fighting do
		if bot.squad ~= team then
			mech.Parent = nil
		end
	end
	local late = side(206)
	destroy(205)
	if late ~= team then
		destroy(206)
	end
	passUntil("the end", 10, function()
		return server.state("Phase") == "End"
	end)
	assert(string.match(server.state("Winner"), "^Team [12]$"), `{server.state("Winner")} won`)
	pass(1)
	local _, out = where(203)
	assert(out:GetAttribute("Won") == true and scrapOf(203) - before > paid, "The win wasn't paid to who was out")
end

-- Someone who is about to leave still gets their share when the team wins that very moment.
do
	local hangars = start(2, "Teams")
	arrive(hangars[1], 49)
	arrive(hangars[2], 50)
	assert(press(49) and press(50))
	passUntil("the fight", 60, function()
		return isArmed(49) and isArmed(50)
	end)
	local server = (where(49))
	server.fights.record(mechOf(49), next(server.fighting), 900, "Shot", 2000)
	destroy(49)
	pass(1)
	local before = scrapOf(49)
	assert(press(49, "home"))
	server.match.command("end")
	passUntil("the hangar", 15, function()
		local at, player = where(49)
		return at == hangars[1] and at.data.get(player) ~= nil
	end)
	assert(scrapOf(49) > before, "They lost their share of the win")
end

-- One life: HANGAR and then FIGHT doesn't lead back into the match somebody just lost, though it still takes others.
do
	local hangars = start(2)
	for user = 31, 33 do
		arrive(hangars[1], user)
		assert(press(user))
	end
	arrive(hangars[2], 34)
	passUntil("the fight", 60, function()
		return isArmed(31) and isArmed(32) and isArmed(33)
	end)
	local server = (where(31))
	destroy(31)
	pass(1)
	assert(press(31, "home"))
	passUntil("the hangar", 15, function()
		local at, player = where(31)
		return at == hangars[1] and at.data.get(player) ~= nil
	end)
	pass(1)
	assert(press(31) and press(34))
	passUntil("both in a match", 60, function()
		assert(not isIn(31, server), "They were sent back into the match they lost")
		return isArmed(31) and isArmed(34)
	end)
	assert(isIn(34, server), "The match was closed already, so this test shows nothing")
end

-- Someone who gets there when the match is over, or older than 90 seconds, waits for another one. Their wait goes on.
do
	local hangar = start(1)[1]
	for user = 51, 52 do
		arrive(hangar, user)
	end
	assert(press(51))
	passUntil("the fight", 60, function()
		return isArmed(51)
	end)
	local server = (where(51))
	pass(91)
	local pressed = clock - 15
	hangar.world.leave(hangar.players[52])
	hangar.players[52] = nil
	local data =
		{ match = server.name, since = math.floor(pressed), sentAt = math.floor(clock), party = { 52 }, bonds = {} }
	local player = enter(server, 52, { SourceGameId = GAME, TeleportData = data })
	passUntil("them in the queue", 5, function()
		return player:GetAttribute("SearchEnds") ~= nil
	end)
	assert(player:GetAttribute("SearchEnds") - 20 <= pressed, "They wait from the start again")
	assert(player:GetAttribute("Arriving") == nil and server.joins == 0)
	passUntil("another match", 40, function()
		return isArmed(52)
	end)
	assert(not isIn(52, server))
end

-- A late lift that breaks: the player gets another match, and this one goes on with all its bots.
do
	local hangar = start(1)[1]
	arrive(hangar, 61)
	assert(press(61))
	passUntil("the fight", 60, function()
		return isArmed(61)
	end)
	local server = (where(61))
	server.joinBreaks = true
	arrive(hangar, 62)
	assert(press(62))
	passUntil("another match", 80, function()
		return isArmed(62)
	end)
	assert(not isIn(62, server) and isArmed(61) and countBots(server) == 15)
end

-- The match ends while a late player is on the way up: they aren't paid for it and get the next match.
do
	local hangar = start(1)[1]
	arrive(hangar, 71)
	assert(press(71))
	passUntil("the fight", 60, function()
		return isArmed(71)
	end)
	local server = (where(71))
	arrive(hangar, 72)
	assert(press(72))
	passUntil("their loading screen", 40, function()
		local at, player = where(72)
		return at == server and player:GetAttribute("Lift") == "Loading"
	end)
	server.match.command("end")
	pass(1)
	-- The match is only seconds old, but it takes nobody anymore.
	arrive(hangar, 73)
	assert(press(73))
	local calls = #teleportCalls
	local _, player = where(72)
	assert(player:GetAttribute("EarnedScrap") == nil, "Someone was paid for a match they never fought in")
	assert(player:GetAttribute("Lift") == nil and player:GetAttribute("Queued") == true)
	passUntil("the next match", 60, function()
		return isArmed(72) and isArmed(73)
	end)
	assert(not isIn(72, server))
	for index = calls + 1, #teleportCalls do
		assert(teleportCalls[index].to ~= server.name, "Someone was sent to a match that is over")
	end
end

-- A late player whose mech is gone before they are up hasn't fought: no pay for zero seconds, but another match.
do
	local hangar = start(1)[1]
	arrive(hangar, 75)
	assert(press(75))
	passUntil("the fight", 60, function()
		return isArmed(75)
	end)
	local server = (where(75))
	arrive(hangar, 76)
	assert(press(76))
	passUntil("their loading screen", 40, function()
		local at, player = where(76)
		return at == server and player:GetAttribute("Lift") == "Loading"
	end)
	destroy(76)
	local _, player = where(76)
	pass(6)
	assert(player:GetAttribute("EarnedScrap") == nil, "Someone was paid for a match they never fought in")
	passUntil("another match", 80, function()
		return isArmed(76)
	end)
	assert(not isIn(76, server) and isArmed(75))
end

-- A part that a late player only tries never goes into the match, also when they try it while they are being seated.
do
	local hangar = start(1)[1]
	arrive(hangar, 77)
	assert(press(77))
	passUntil("the fight", 60, function()
		return isArmed(77)
	end)
	local server = (where(77))
	arrive(hangar, 78)
	assert(press(78))
	passUntil("their arrival", 40, function()
		return (where(78)) == server
	end)
	-- Past the seating on arrival, so this is the one for the late lift.
	passUntil("their mech", 10, function()
		return mechOf(78) ~= nil
	end)
	server.triesPart[78] = true
	passUntil("the late player in the match", 60, function()
		return isArmed(78)
	end)
	assert(not mechOf(78).tried, "A part that is only tried went into the match")
end

-- Someone who closes the game in the middle of a fight has what they earned until then in their save: 100 Scrap for 500
-- damage, and at most 104 for the half minute that counts before the first hit. Someone who closes it on the way up never fought, so their first
-- match is still to come.
do
	local hangar = start(1)[1]
	arrive(hangar, 77)
	assert(press(77))
	passUntil("the fight", 60, function()
		return isArmed(77)
	end)
	local server, player = where(77)
	arrive(hangar, 78)
	local xp = hangar.data.get(select(2, where(78))).xp
	assert(press(78))
	passUntil("their loading screen", 40, function()
		local at, late = where(78)
		return at == server and late:GetAttribute("Lift") == "Loading"
	end)
	local _, late = where(78)
	server.world.leave(late)
	server.players[78] = nil
	pass(5)
	enter(hangar, 78)
	pass(1)
	assert(hangar.data.get(select(2, where(78))).xp == xp, "Someone was paid for a match they never fought in")

	local before = scrapOf(77)
	local target = next(server.fighting)
	server.fights.record(mechOf(77), target, 500, "Shot")
	pass(1)
	server.world.leave(player)
	server.players[77] = nil
	pass(5)
	enter(hangar, 77)
	pass(1)
	-- Contracts and awards can come on top.
	local got = player:GetAttribute("EarnedScrap")
	assert(got >= 100 and got <= 204, `Someone who dropped out got {got} Scrap`)
	assert(scrapOf(77) >= before + got, "What they earned isn't in their save")
end

-- One life: whoever lost their connection after they fought here goes to a hangar server when they are back.
do
	local hangar = start(1)[1]
	for user = 81, 82 do
		arrive(hangar, user)
		assert(press(user))
	end
	passUntil("the fight", 60, function()
		return isArmed(81) and isArmed(82)
	end)
	local server, player = where(81)
	local data = player:GetJoinData()
	server.world.leave(player)
	server.players[81] = nil
	pass(5)
	enter(server, 81, data)
	passUntil("the hangar", 20, function()
		return isIn(81, hangar)
	end)
	assert(isArmed(82) and server.joins == 0)
end

-- Someone who can't get into their mech holds nobody up: the match goes 8 seconds after the first one is ready.
do
	local hangar = start(1)[1]
	for user = 91, 92 do
		arrive(hangar, user)
		assert(press(user))
	end
	passUntil("both on their way", 26, function()
		return not where(91) and not where(92)
	end)
	local id = travellers[1].to
	local server = open(id, id)
	server.cantSeat[92] = true
	passUntil("one of them there", 10, function()
		return isIn(91, server)
	end)
	local took = passUntil("the launch", 20, function()
		return server.launches == 1
	end)
	assert(took >= 7 and took <= 11, `It went after {took} seconds`)
	passUntil("the other one back in the hangar", 60, function()
		return isIn(92, hangar)
	end)
end

-- A reserved server without a match, such as the one of the admins' move test, is a hangar like any other. It runs its
-- matches itself, so nobody goes in circles if Roblox gives the servers other ids than we asked for.
do
	start(1)
	local server = open("test", "test")
	local player = enter(server, 101, { SourceGameId = GAME, TeleportData = { sentAt = clock } })
	pass(3)
	assert(player:GetAttribute("Arriving") == nil and server.state("MatchServer") == nil)
	server.data.finishFirstFight(player, true)
	assert(press(101))
	passUntil("a match", 60, function()
		return isArmed(101)
	end)
	assert(isIn(101, server))
end

-- A server boost that someone bought in the hangar pays in the match.
do
	local hangar = start(1)[1]
	local player = arrive(hangar, 111)
	hangar.boosts.add(player, "Scrap")
	assert(press(111))
	passUntil("the fight", 60, function()
		return isArmed(111)
	end)
	local server, there = where(111)
	local left = server.boosts.endsFor(there).Scrap
	assert(left and left <= clock + 30 * 60, "The boost stayed in the hangar")
	-- They buy it again there. Both half hours are theirs, and the others there get the half hour it always gives.
	server.boosts.add(there, "Scrap")
	assert(server.boosts.endsFor(there).Scrap == left + 30 * 60, "They lost some of what they paid for")
	local other = enter(server, 112)
	assert(server.boosts.endsFor(other).Scrap <= clock + 30 * 60)
end

-- Enter or a controller's button still reaches CANCEL behind the loading screen on the way in. Whoever presses it there
-- goes into the match all the same, and isn't left on the match's server out of every queue.
do
	local hangar = start(1)[1]
	for user = 115, 116 do
		arrive(hangar, user)
		assert(press(user))
	end
	passUntil("one of them behind the loading screen, in the queue there", 40, function()
		local at, player = where(115)
		return at ~= nil and at ~= hangar and player:GetAttribute("Arriving") == true and player:GetAttribute("Queued")
	end)
	press(115, false)
	passUntil("both in the fight", 40, function()
		return isArmed(115) and isArmed(116)
	end)
	local _, player = where(115)
	assert(player:GetAttribute("Arriving") == nil)
end

-- When the plan can't be read, whoever comes still gets their match.
do
	local hangar = start(1)[1]
	arrive(hangar, 121)
	assert(press(121))
	passUntil("them on their way", 26, function()
		return not where(121)
	end)
	areStoresDown = true
	passUntil("the fight", 40, function()
		return isArmed(121)
	end)
	assert(not isIn(121, hangar))
end

-- The first `count` arena maps are finished. Justin was promised all 8 before one comes back.
local function giveEach(count: number)
	table.clear(places)
	for index, id in { "Mechyard", "DryDock", "Glacier", "Crevasse", "Fairground", "WatchHill", "Caldera", "SlagWorks" } do
		if index > 1 and index <= count then
			places[id] = PLACE + index
		end
	end
end

-- With all 8, someone alone gets each of them once before one comes back, whether they press FIGHT AGAIN or go over the
-- hangar. The way back always leads to the hangar's place.
do
	giveEach(8)
	local hangar = start(1)[1]
	arrive(hangar, 141)
	assert(press(141))
	local played: { string } = {}
	for index = 1, 10 do
		passUntil("the next fight", 60, function()
			return isArmed(141)
		end)
		local server = (where(141))
		local map = assert(mapOf(server.place), "The match isn't in the place of a map")
		for ago = 1, math.min(7, #played) do
			assert(played[#played + 1 - ago] ~= map, `{map} came back after {ago} matches`)
		end
		table.insert(played, map)
		assert(server.state("MatchServer") == true and countBots(server) == 15)
		destroy(141)
		pass(1)
		if index % 3 == 0 then
			assert(press(141, "home"))
			passUntil("the hangar", 15, function()
				local at, player = where(141)
				return at == hangar and at.data.get(player) ~= nil
			end)
			pass(1)
		end
		assert(press(141))
	end
	print(`Maps: {table.concat(played, " ")}`)
end

-- Whoever comes late gets into the same match, in its map's place. A Teams match of beginners runs by their rules there,
-- though that place itself says nothing about it.
do
	bracket = "Rookie"
	local hangars = start(2, "Teams")
	arrive(hangars[1], 151)
	arrive(hangars[1], 152, 151)
	assert(press(151))
	passUntil("the fight", 60, function()
		return isArmed(151) and isArmed(152)
	end)
	local server, one = where(151)
	assert(mapOf(server.place), "The match isn't in the place of a map")
	assert(server.set.Bracket == "Rookie" and server.set.Level == "Teams", "The match has other rules than its hangar")
	assert(server.teams.together(one, server.players[152]))
	arrive(hangars[2], 153)
	assert(press(153))
	passUntil("the late player in the match", 60, function()
		return isArmed(153)
	end)
	assert(isIn(153, server) and server.joins == 1)
	server.match.command("end")
	passUntil("everyone home", 30, function()
		return isIn(151, hangars[1]) and isIn(152, hangars[1]) and isIn(153, hangars[1])
	end)
	bracket = nil
end

-- If the match's server can't read what it is for, the match still runs, and the way back still leads to the hangar.
do
	local hangar = start(1)[1]
	arrive(hangar, 161)
	assert(press(161))
	passUntil("them on their way", 26, function()
		return not where(161)
	end)
	areStoresDown = true
	passUntil("the fight", 60, function()
		return isArmed(161)
	end)
	local server = (where(161))
	assert(mapOf(server.place) and server.tracked[161] == "Solo", `Tracked as {server.tracked[161]}`)
	destroy(161)
	pass(1)
	assert(press(161, "home"))
	passUntil("the hangar", 20, function()
		return isIn(161, hangar)
	end)
end

-- Whoever gets to a map's place when the match is long over, and its server gone, still gets a match and then goes home.
do
	local hangar = start(1)[1]
	arrive(hangar, 165)
	hangar.world.leave(hangar.players[165])
	hangar.players[165] = nil
	pass(3)
	local server = open("gone", "gone", places.Glacier)
	local data = { match = "gone", since = clock - 20, sentAt = clock, party = { 165 }, bonds = {} }
	enter(server, 165, { SourceGameId = GAME, TeleportData = data })
	passUntil("a match", 60, function()
		return isArmed(165)
	end)
	destroy(165)
	pass(1)
	assert(press(165, "home"))
	passUntil("the hangar", 20, function()
		return isIn(165, hangar)
	end)
end

-- With the first map alone every match is there, on a server of its own. With Dry Dock as well, the two take turns, and
-- nobody ever gets to a map that isn't finished. If a match's server can't be reached, the match runs beside the hangar.
for count, finished in { { "Mechyard" }, { "Mechyard", "DryDock" } } do
	giveEach(count)
	local hangar = start(1)[1]
	arrive(hangar, 171)
	local last: string? = nil
	for _ = 1, 3 * count do
		assert(press(171))
		passUntil("the fight", 60, function()
			return isArmed(171)
		end)
		local server = (where(171))
		assert(server ~= hangar and server.state("MatchServer") == true, "The match has no server of its own")
		local map = assert(mapOf(server.place), "The match isn't in the place of a map")
		assert(table.find(finished, map), `{map} isn't finished yet`)
		assert(count == 1 or map ~= last, `{map} came twice in a row`)
		last = map
		destroy(171)
		pass(1)
	end
	assert(press(171, "home"))
	passUntil("the hangar", 15, function()
		local at, player = where(171)
		return at == hangar and at.data.get(player) ~= nil
	end)
	pass(1)
	teleports = "throw"
	assert(press(171))
	passUntil("a match on the hangar server", 90, function()
		return isArmed(171)
	end)
	assert(isIn(171, hangar))
	table.clear(places)
end

-- Nobody has to switch anything on: once Dry Dock's place is published, it takes turns with The Mechyard. Until then, or if
-- Roblox doesn't tell the places, FIGHT works on the hangar server and nobody is sent anywhere.
for _, case in { "published", "not yet", "unknown" } do
	isSwitchedOn = nil
	if case ~= "not yet" then
		giveEach(2)
	end
	placeList = if case == "unknown" then "throw" else "work"
	local hangar = start(1)[1]
	pass(3)
	arrive(hangar, 181)
	local played: { [string]: number } = {}
	for _ = 1, 4 do
		assert(press(181))
		passUntil("the fight", 90, function()
			return isArmed(181)
		end)
		local server = (where(181))
		local map = assert(mapOf(server.place))
		played[map] = (played[map] or 0) + 1
		assert((server == hangar) == (case ~= "published"), `{case}: the match runs on the wrong server`)
		destroy(181)
		pass(1)
	end
	if case == "published" then
		assert(played.Mechyard == 2 and played.DryDock == 2, "The two maps don't take turns")
	else
		assert(played.Mechyard == 4 and #teleportCalls == 0, `{case}: someone was sent away`)
	end
	table.clear(places)
	isSwitchedOn, placeList = true, "work"
end

-- A move that Roblox accepts but never does: the match runs beside the hangar, soon enough that nobody thinks they are stuck.
-- That is 20 seconds of looking for a match, 45 for the move and 20 for the match on this server, and a little for the lift.
do
	isSwitchedOn = nil
	giveEach(2)
	local hangar = start(1)[1]
	arrive(hangar, 191)
	teleports = "never"
	assert(press(191))
	local took = passUntil("a match on the hangar server", 120, function()
		return isArmed(191)
	end)
	assert(isIn(191, hangar), "The match isn't on the hangar server")
	assert(#teleportCalls > 0 and took <= 100, `It took {took} seconds`)
	table.clear(places)
	isSwitchedOn, teleports = true, "work"
end

-- Switched off, FIGHT works on the hangar server as it always did.
do
	isSwitchedOn = false
	local hangar = start(1)[1]
	local player = arrive(hangar, 131)
	assert(press(131))
	assert(player:GetAttribute("Queued") == true and player:GetAttribute("SearchEnds") == nil)
	passUntil("the fight", 40, function()
		return isArmed(131)
	end)
	assert(isIn(131, hangar) and #teleportCalls == 0)
	hangar.match.command("end")
	pass(12)
	assert(press(131))
	passUntil("the second fight", 60, function()
		return isArmed(131)
	end)
	assert(isIn(131, hangar) and hangar.arenas == 2)
	isSwitchedOn = true
end

-- The first player of a new server skips the first fight and presses FIGHT after 10 seconds. The design says a match has at
-- least 16 mechs. Only 7 bots were built by then, and a beginner walked 90 seconds without meeting anyone (2026-12-25).
do
	isSwitchedOn = false
	local hangar = start(1)[1]
	arrive(hangar, 132)
	pass(10)
	assert(press(132))
	passUntil("the first fight", 40, function()
		return isArmed(132)
	end)
	assert(countBots(hangar) == 15, `{countBots(hangar)} bots in the first match of a new server`)
	isSwitchedOn = true
end

print("matchServer: ok")
