-- A squad's way to a match's server and back, run on the real MatchTravel with stand-ins for Roblox and a clock that
-- only moves when the test says so. The numbers are from the request of 2026-12-24 and "Matches on their own servers"
-- in the design doc.
local fs = require("@lune/fs")
local luau = require("@lune/luau")

local ServerBoost = require("../src/shared/ServerBoost")

-- The place with the hangar, and the experience it belongs to.
local PLACE, GAME = 125952188173765, 9
local START = 1800000000

local function signal(): any
	local handlers: { (...any) -> () } = {}
	return {
		Connect = function(_: any, handler: (...any) -> ())
			table.insert(handlers, handler)
		end,
		handlers = handlers,
	}
end

-- One server: what MatchTravel did there, and the knobs that make things fail. `ownMap` is for a server in the place of an
-- arena map.
local function server(ownMap: any?): any
	local world: any = {
		now = 0,
		calls = {},
		events = {},
		notes = {},
		carried = {},
		boosts = {},
		tookBack = {},
		saw = {},
		stoppedDrives = {},
		-- What the next tries of TeleportAsync throw, in order.
		throws = {},
		-- Players a teleport takes away. Others stay until the test says more.
		isLeaving = true,
		cantStore = {},
	}
	local sleepers: { { at: number, thread: thread } } = {}
	local function resume(thread: thread)
		local ok, problem = coroutine.resume(thread)
		assert(ok, problem)
	end
	local function spawn(run: (...any) -> (), ...: any)
		local thread = coroutine.create(run)
		local ok, problem = coroutine.resume(thread, ...)
		assert(ok, problem)
	end
	local function wait(seconds: number?)
		table.insert(sleepers, { at = world.now + (seconds or 0.03), thread = coroutine.running() })
		coroutine.yield()
	end
	function world.pass(seconds: number)
		local goal = world.now + seconds
		while true do
			table.sort(sleepers, function(a, b)
				return a.at < b.at
			end)
			local first = sleepers[1]
			if not first or first.at > goal then
				break
			end
			table.remove(sleepers, 1)
			world.now = first.at
			resume(first.thread)
		end
		world.now = goal
	end

	local here: { any } = {}
	local added, removing, failed = signal(), signal(), signal()
	function world.player(id: number, join: any?): any
		local attributes: { [string]: any } = {}
		local player: any = {
			UserId = id,
			Parent = true,
			attributes = attributes,
			IsA = function(_, class: string)
				return class == "Player"
			end,
			GetAttribute = function(_, name: string)
				return attributes[name]
			end,
			SetAttribute = function(_, name: string, value: any)
				attributes[name] = value
			end,
			GetJoinData = function()
				return join or {}
			end,
		}
		table.insert(here, player)
		return player
	end
	function world.join(player: any)
		for _, handler in added.handlers do
			spawn(handler, player)
		end
	end
	function world.leave(player: any)
		for _, handler in removing.handlers do
			spawn(handler, player)
		end
		player.Parent = nil
		table.remove(here, table.find(here, player) :: number)
	end
	local results: { [string]: any } = {}
	for _, name in
		{
			"Success",
			"Failure",
			"GameNotFound",
			"GameEnded",
			"GameFull",
			"Unauthorized",
			"Flooded",
			"IsTeleporting",
		}
	do
		results[name] = { Name = name, id = name }
	end
	-- The same item each time, as with a real enum.
	function world.refuse(player: any, result: string, options: any?)
		for _, handler in failed.handlers do
			spawn(handler, player, results[result], "Roblox says no", PLACE, options)
		end
	end

	local services: { [string]: any } = {
		Players = {
			PlayerAdded = added,
			PlayerRemoving = removing,
			GetPlayers = function()
				return table.clone(here)
			end,
		},
		ReplicatedStorage = {
			Shared = {
				ServerBoost = ServerBoost,
				Maps = {
					at = function(place: number)
						return if ownMap and place == ownMap.place then ownMap else nil
					end,
					on = function(place: number)
						return if place == PLACE
							then { id = "Mechyard", place = 0 }
							else { id = "Glacier", place = place }
					end,
				},
			},
		},
		TeleportService = {
			TeleportInitFailed = failed,
			TeleportAsync = function(_, place: number, players: { any }, options: any)
				local ids = {}
				for _, player in players do
					assert(player.Parent, "Tried to move someone who had left")
					table.insert(ids, player.UserId)
				end
				table.sort(ids)
				table.insert(world.calls, { at = world.now, ids = ids, options = options, place = place })
				local problem = table.remove(world.throws, 1)
				if problem then
					error(problem)
				end
				if world.isLeaving then
					for _, player in table.clone(players) do
						world.leave(player)
					end
				end
			end,
		},
	}
	local modules: { [string]: any } = {
		MatchServers = {
			match = function()
				return world.ownMatch
			end,
			isOn = function()
				return world.ownMatch ~= nil
			end,
			home = function()
				return PLACE
			end,
		},
		PlayerData = {
			handOver = function(player: any)
				wait(0.5)
				return not world.cantStore[player.UserId]
			end,
			takeBack = function(player: any)
				table.insert(world.tookBack, player.UserId)
				return true
			end,
		},
		ServerBoosts = {
			endsFor = function(player: any)
				return world.boosts[player.UserId] or {}
			end,
			carry = function(player: any, ends: any)
				world.carried[player.UserId] = ends
			end,
		},
		Squads = {
			-- Everyone in this test teamed up with everyone else.
			bonds = function(players: { any })
				local bonds = {}
				for index = 2, #players do
					table.insert(bonds, { players[index - 1].UserId, players[index].UserId })
				end
				return bonds
			end,
		},
		Queue = {
			mode = function()
				return "Teams"
			end,
		},
		TicketStore = {
			isId = function(value: any)
				return type(value) == "string" and #value > 0 and #value <= 64
			end,
			leaveNote = function(id: number, boosts: any)
				world.notes[id] = boosts
			end,
			takeNote = function(id: number)
				return world.notes[id]
			end,
			saw = function(id: number, map: string)
				table.insert(world.saw, `{id} {map}`)
			end,
		},
		Tracking = {
			event = function(player: any, name: string, value: number, detail: string?)
				table.insert(world.events, { id = player.UserId, name = name, value = value, detail = detail })
			end,
		},
		TryDrive = {
			stop = function(player: any)
				table.insert(world.stoppedDrives, player.UserId)
				return false
			end,
		},
	}
	local travel = luau.load(fs.readFile("src/server/MatchTravel.luau"), {
		environment = {
			game = {
				PlaceId = if ownMap then ownMap.place else PLACE,
				GameId = GAME,
				GetService = function(_, name: string)
					return assert(services[name], name)
				end,
			},
			script = { Parent = modules },
			require = function(module: any)
				return module
			end,
			Instance = {
				new = function(class: string)
					assert(class == "TeleportOptions")
					return {
						SetTeleportData = function(self: any, data: any)
							self.data = data
						end,
					}
				end,
			},
			Enum = { TeleportResult = results },
			task = { spawn = spawn, wait = wait },
			time = function()
				return world.now
			end,
			os = {
				time = function()
					return START + math.floor(world.now)
				end,
			},
			warn = function() end,
		},
	})()
	world.travel = travel
	travel.start()

	-- Sends in a thread of its own, as the match loop does. `world.stayed` is set once it returns.
	function world.send(players: { any }, match: string?, since: number?, place: number?)
		world.stayed = nil
		spawn(function()
			world.stayed = travel.send(players, match, since, place)
		end)
	end
	function world.count(name: string, detail: string?): number
		local count = 0
		for _, event in world.events do
			if event.name == name and (detail == nil or event.detail == detail) then
				count += 1
			end
		end
		return count
	end
	return world
end

-- A squad is moved together to the match's reserved server, after their screens had time to get ready.
local world = server()
local anna, ben = world.player(1), world.player(2)
world.send({ anna, ben }, "match-1", START - 12)
assert(world.travel.isMoving(anna) and anna.attributes.Moving == "Match" and anna.attributes.Mustering == true)
world.pass(1.4)
assert(#world.calls == 0 and #world.stoppedDrives == 0, "The screens got no time to save the builder")
world.pass(2)
local call = assert(world.calls[1], "Nobody was moved")
assert(#world.calls == 1 and table.concat(call.ids, " ") == "1 2", "The squad didn't travel together")
assert(call.options.ReservedServerId == "match-1", "Not sent to the match's server")
local data = call.options.data
assert(table.concat(data.party, " ") == "1 2" and data.match == "match-1" and data.since == START - 12)
assert(data.sentAt == START + 2, "The time they were sent is missing")
assert(
	#data.bonds == 1 and table.concat(data.bonds[1], " ") == "1 2",
	"The other server can't tell that they teamed up"
)
assert(#world.stoppedDrives == 2, "A test drive wasn't ended")
assert(world.stayed and #world.stayed == 0, "Someone counted as still here")
assert(world.count("ServerMove", "Sent Match") == 2 and #world.tookBack == 0)
assert(not world.travel.isMoving(anna))

-- Back to a hangar server: nothing says which server, so Roblox picks a public one.
world = server()
anna = world.player(1)
world.send({ anna })
assert(anna.attributes.Moving == "Hangar")
world.pass(3)
local options = world.calls[1].options
assert(options.ReservedServerId == nil and options.data.match == nil and options.data.since == nil)
assert(world.count("ServerMove", "Sent Hangar") == 1)
assert(options.data.from == nil, "They come from a hangar server, not from a match")

-- The next server knows which match somebody comes from. Their device can send anything instead.
world = server()
world.ownMatch = "match-1"
anna = world.player(1)
world.send({ anna })
world.pass(3)
assert(world.calls[1].options.data.from == "match-1", "The next server can't tell which match they come from")
world = server()
local function from(value: any): any
	return world.travel.cameFrom({
		GetJoinData = function()
			return { TeleportData = value }
		end,
	})
end
assert(from({ from = "match-1" }) == "match-1")
for _, wrong in { 5, "text", {}, { from = 5 }, { from = "" }, { from = string.rep("a", 65) }, { from = {} } } :: { any } do
	assert(from(wrong) == nil, "Something that is no match got through")
end
assert(from(nil) == nil)

-- A match on another arena map runs in that map's place, and every try leads there. The way back leads to the hangar's.
for problem, isThrown in { no = true, Failure = false } do
	world = server()
	anna = world.player(1)
	world.isLeaving = isThrown
	world.throws = if isThrown then { problem } else {}
	world.send({ anna }, "match-1", START, 200)
	assert(anna.attributes.MovingTo == "Glacier", "The loading screen doesn't know the map")
	world.pass(2.5)
	if not isThrown then
		world.isLeaving = true
		world.refuse(anna, problem)
	end
	world.pass(4)
	assert(#world.calls == 2 and world.calls[1].place == 200 and world.calls[2].place == 200, "Sent to another place")
end
world = server({ id = "Glacier", place = 200 })
world.ownMatch = "match-1"
anna = world.player(1, { SourceGameId = GAME, TeleportData = { match = "match-1", sentAt = START } })
world.join(anna)
assert(
	world.count("ServerMove", "Arrived Match") == 1,
	"Someone from the hangar's place isn't counted in a map's place"
)
world.travel.landed(anna)
assert(#world.saw == 1 and world.saw[1] == "1 Glacier", "Nobody remembers that they were on this map")
world.send({ anna })
world.pass(3)
assert(world.calls[1].place == PLACE, "The way back doesn't lead to the hangar")

-- The Mechyard stands beside the hangar, so its matches run in the hangar's place. They count for the rotation too, but not
-- while match servers are off, because then there is no other map.
for match, saw in { ["match-1"] = "1 Mechyard", [""] = "" } do
	world = server()
	world.ownMatch = if match ~= "" then match else nil
	world.travel.landed(world.player(1))
	assert(table.concat(world.saw, " ") == saw, `Remembered "{table.concat(world.saw, " ")}" instead of "{saw}"`)
end

-- One save that can't be stored keeps the whole squad, and everyone gets their save back.
world = server()
anna, ben = world.player(1), world.player(2)
world.cantStore[2] = true
world.send({ anna, ben }, "match-1")
world.pass(5)
assert(#world.calls == 0, "Someone moved without their squad")
assert(anna.attributes.MovingTo == nil)
assert(#world.stayed == 2 and #world.tookBack == 2, "Someone didn't get their save back")
assert(anna.attributes.Moving == nil and anna.attributes.Mustering == nil and not world.travel.isMoving(anna))
assert(world.count("ServerMove", "Failed Match") == 2 and world.count("ServerMove", "Sent Match") == 0)

-- Someone who leaves on the way is dropped, and the others go.
world = server()
anna, ben = world.player(1), world.player(2)
world.send({ anna, ben }, "match-1")
world.pass(1.6)
world.cantStore[2] = true
world.leave(ben)
world.pass(3)
assert(#world.calls == 1 and table.concat(world.calls[1].ids, " ") == "1", "The one who stayed wasn't moved")
assert(world.count("ServerMove", "Sent Match") == 1, "Someone who quit counted as sent")

-- A failing move is tried 5 times, a second apart. Then they stay with their save.
world = server()
anna = world.player(1)
world.throws = { "no", "no", "no", "no", "no", "no" }
world.send({ anna }, "match-1")
world.pass(30)
assert(#world.calls == 5, `Tried {#world.calls} times`)
assert(math.abs(world.calls[2].at - world.calls[1].at - 1) < 0.01, "Tries weren't a second apart")
assert(world.stayed and world.stayed[1] == anna and world.tookBack[1] == 1)
assert(world.calls[1].options ~= world.calls[2].options, "Options were used twice")
assert(world.count("ServerMove", "Failed Match") == 1)

-- After "Flooded" the next try waits 15 seconds.
world = server()
anna = world.player(1)
world.throws = { "Flooded" }
world.send({ anna }, "match-1")
world.pass(40)
assert(#world.calls == 2 and math.abs(world.calls[2].at - world.calls[1].at - 15) < 0.01, "Didn't wait 15 seconds")

-- Roblox can say later that a player's teleport didn't start. Only they are tried again, with the same match and party.
world = server()
anna, ben = world.player(1), world.player(2)
world.isLeaving = false
world.send({ anna, ben }, "match-1")
world.pass(2.5)
world.leave(anna)
world.refuse(ben, "Failure")
world.isLeaving = true
world.pass(3)
assert(#world.calls == 2 and table.concat(world.calls[2].ids, " ") == "2", "Not only the one who failed")
assert(world.calls[2].options.ReservedServerId == "match-1")
assert(table.concat(world.calls[2].options.data.party, " ") == "1 2", "The squad was forgotten")
assert(world.stayed and #world.stayed == 0)

-- On the way to a hangar server nobody knows which one the others got, except for Roblox: its own options lead there. If that
-- server is full or gone, Roblox picks another.
for result, isSame in { Failure = true, GameFull = false } do
	world = server()
	anna, ben = world.player(1), world.player(2)
	world.isLeaving = false
	world.send({ anna, ben })
	world.pass(2.5)
	world.leave(anna)
	local theirs = { ServerInstanceId = "where Anna is" }
	world.refuse(ben, result, theirs)
	world.isLeaving = true
	world.pass(3)
	assert(#world.calls == 2 and (world.calls[2].options == theirs) == isSame, `Wrong server after {result}`)
end

-- A server that isn't there won't be there on the next try.
world = server()
anna = world.player(1)
world.isLeaving = false
world.send({ anna }, "match-1")
world.pass(2.5)
world.refuse(anna, "GameNotFound")
world.pass(3)
assert(#world.calls == 1 and world.stayed and world.stayed[1] == anna, "Kept waiting or trying")

-- A move that is under way isn't a failure. Someone who is still here 45 seconds after the try counts as failed.
world = server()
anna = world.player(1)
world.isLeaving = false
world.send({ anna }, "match-1")
world.pass(2.5)
world.refuse(anna, "IsTeleporting")
world.pass(43)
assert(world.stayed == nil and #world.calls == 1, "Gave up or tried again too early")
world.send({ anna }, "match-2")
assert(world.stayed and #world.stayed == 0, "Someone who is moving was taken twice")
world.stayed = nil
world.pass(5)
assert(anna.attributes.Moving == nil and #world.tookBack == 1, "Still waiting after 45 seconds")

-- Tries that fail don't add up: 45 seconds after the first one the player is back, however busy Roblox is.
world = server()
anna = world.player(1)
world.throws = { "Flooded", "Flooded", "Flooded", "Flooded", "Flooded" }
world.send({ anna }, "match-1")
world.pass(2.5 + 45)
assert(world.stayed and world.stayed[1] == anna and #world.tookBack == 1, "Kept waiting longer than 45 seconds")
assert(#world.calls >= 3, "Gave up too early")

-- A boost goes along only for those who have one.
world = server()
anna, ben = world.player(1), world.player(2)
world.boosts[1] = { Scrap = START + 600 }
world.send({ anna, ben }, "match-1")
world.pass(3)
assert(world.notes[1].Scrap == START + 600, "The boost stayed behind")
assert(world.notes[2] == nil, "A note without a boost")

-- On the other side the boost is picked up, the arrival is counted, and the seconds until the lift is up, once.
world = server()
world.notes[1] = { Scrap = START + 600 }
local from = { SourceGameId = GAME, TeleportData = { match = "match-1", sentAt = START - 3 } }
anna = world.player(1, from)
world.join(anna)
assert(world.carried[1].Scrap == START + 600, "The boost didn't arrive")
assert(world.count("ServerMove", "Arrived Match") == 1)
world.pass(9)
world.travel.landed(anna)
world.travel.landed(anna)
assert(world.count("SecondsToArena") == 1, "Counted more or less than once")
for _, event in world.events do
	if event.name == "SecondsToArena" then
		assert(event.value == 12, `The way took 12 seconds, not {event.value}`)
	end
end

-- Teleport data comes through the player's device: nonsense counts nothing, and a stranger's note is never read.
world = server()
world.notes[1], world.notes[2] = { Scrap = START + 600 }, { Scrap = START + 600 }
for id, join in
	{
		{ SourceGameId = GAME, TeleportData = { match = "match-1", sentAt = "now" } },
		{ SourceGameId = GAME + 1, TeleportData = { match = "match-1", sentAt = START } },
	}
do
	local player = world.player(id, join)
	world.join(player)
	world.travel.landed(player)
end
for _, old in { START - 301, START + 3600 } do
	local player = world.player(3, { SourceGameId = GAME, TeleportData = { sentAt = old } })
	world.join(player)
end
assert(#world.events == 0, "Faked or stale data was counted")
assert(world.carried[2] == nil, "Someone from another game got a boost")
world.travel.landed(world.player(4))
assert(#world.events == 0, "Someone who never moved was counted")

print("matchTravel: ok")
