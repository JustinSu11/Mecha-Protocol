--!strict
-- Someone who leaves keeps what they earned, also when Roblox fails for a moment. Runs the real PlayerData on two
-- servers that share a store in memory, with a clock that only moves when the test says so.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local serde = require("@lune/serde")

type Sleeper = { at: number, thread: thread }

local now = 1800000000
local sleepers: { Sleeper } = {}
local stored: { [string]: any } = {}
-- How many of the next writes fail, as they do while Roblox has trouble.
local failures = 0
-- How many of the next writes are stored, but their answer gets lost, so they look failed.
local lostAnswers = 0
-- How many seconds the next write takes.
local lag = 0
-- What the server's dice show, from 0 up to 1.
local roll = 0.999

local function sleep(seconds: number?)
	table.insert(sleepers, { at = now + (seconds or 0.03), thread = coroutine.running() })
	coroutine.yield()
end
local function spawn(run: (...any) -> (), ...: any)
	local ok, problem = coroutine.resume(coroutine.create(run), ...)
	assert(ok, problem)
end
local function pass(seconds: number)
	local goal = now + seconds
	while true do
		table.sort(sleepers, function(a, b)
			return a.at < b.at
		end)
		local first = sleepers[1]
		if not first or first.at > goal then
			break
		end
		table.remove(sleepers, 1)
		now = first.at
		local ok, problem = coroutine.resume(first.thread)
		assert(ok, problem)
	end
	now = goal
end
-- What a DataStore would hand back later.
local function copy(value: any): any
	return if value == nil then nil else serde.decode("json", serde.encode("json", value))
end

local store = {
	UpdateAsync = function(_, key: string, change: (any) -> any)
		if failures > 0 then
			failures -= 1
			error("502: API Services rejected the request")
		end
		if lag > 0 then
			local seconds = lag
			lag = 0
			sleep(seconds)
		end
		local value = change(copy(stored[key]))
		if value ~= nil then
			stored[key] = copy(value)
		end
		if lostAnswers > 0 then
			lostAnswers -= 1
			error("504: The answer took too long")
		end
	end,
}

local shared: { [string]: any } = {}
for _, name in fs.readDir("src/shared") do
	local module = string.match(name, "^(.+)%.luau$")
	if module then
		shared[module] = module
	end
end
local real: { [string]: any } = {}
for module in shared do
	if string.find(fs.readFile("src/server/PlayerData.luau"), `ReplicatedStorage.Shared.{module})`, 1, true) then
		real[module] = (require)(`../src/shared/{module}`)
	end
end
local others: { [string]: any } = {
	Admins = {
		isAdmin = function()
			return false
		end,
	},
	CrateDrops = require("../src/server/CrateDrops"),
	FreeRustbox = require("../src/server/FreeRustbox"),
	Tracking = setmetatable({}, {
		__index = function()
			return function() end
		end,
	}),
}

local function newServer(name: string): any
	local joining: any, leaving: any, closing: any = nil, nil, nil
	local here: { [any]: boolean } = {}
	local function list(): { any }
		local players = {}
		for player in here do
			table.insert(players, player)
		end
		return players
	end
	local services: { [string]: any } = {
		DataStoreService = {
			GetDataStore = function()
				return store
			end,
		},
		Players = {
			GetPlayers = list,
			GetPlayerByUserId = function(_, id: number)
				for player in here do
					if player.UserId == id then
						return player
					end
				end
				return nil
			end,
			PlayerAdded = {
				Connect = function(_, run)
					joining = run
				end,
			},
			PlayerRemoving = {
				Connect = function(_, run)
					leaving = run
				end,
			},
		},
		ReplicatedStorage = { Shared = shared },
		RunService = {
			IsStudio = function()
				return false
			end,
		},
	}
	local PlayerData = luau.load(fs.readFile("src/server/PlayerData.luau"), {
		environment = {
			workspace = {
				GetAttribute = function()
					return nil
				end,
			},
			game = {
				JobId = name,
				GetService = function(_, service)
					return services[service]
				end,
				BindToClose = function(_, run)
					closing = run
				end,
			},
			script = { Parent = others },
			require = function(module)
				return if type(module) == "string" then real[module] else module
			end,
			task = { wait = sleep, spawn = spawn, defer = spawn },
			os = {
				time = function()
					return math.floor(now)
				end,
			},
			warn = function() end,
			Random = {
				new = function()
					return {
						NextNumber = function()
							return roll
						end,
					}
				end,
			},
		},
	})()
	PlayerData.start()
	local server = { data = PlayerData }
	function server.join(id: number): any
		local attributes: { [string]: any } = {}
		local player = {
			UserId = id,
			Parent = true :: any,
			kicked = nil :: string?,
			SetAttribute = function(_, key, value)
				attributes[key] = value
			end,
			GetAttribute = function(_, key)
				return attributes[key]
			end,
		}
		function player.Kick(self: any, message: string)
			self.kicked = message
		end
		here[player] = true
		spawn(joining, player)
		return player
	end
	function server.leave(player: any)
		player.Parent = nil
		here[player] = nil
		spawn(leaving, player)
	end
	function server.close()
		spawn(closing)
	end
	return server
end

-- Someone earns Scrap and leaves, and moves on to another server.
local function visit(id: number, trouble: number): number?
	local first, second = newServer(`First{id}`), newServer(`Second{id}`)
	local player = first.join(id)
	pass(5)
	first.data.earn(player, 2300, 0)
	failures = trouble
	first.leave(player)
	pass(20)
	failures = 0
	local again = second.join(id)
	pass(5)
	local save = second.data.get(again)
	return if save then save.scrap else nil
end
assert(visit(1, 0) == 2300, "Someone who left and came back lost their Scrap")
assert(visit(2, 1) == 2300, "One failed write on leaving lost the Scrap")
assert(visit(3, 3) == 2300, "A few failed writes on leaving lost the Scrap")

-- Someone who comes back to the same server while the old visit still tries to save: the new visit has the save, with
-- what the old one earned.
local server = newServer("Same")
local player = server.join(4)
pass(5)
server.data.earn(player, 100, 0)
failures = 1
server.leave(player)
local back = server.join(4)
pass(1)
server.data.earn(back, 500, 0)
assert(server.data.store(back), "The new visit can't save")
pass(20)
assert(stored.player_4.save.scrap == 600, `100 and 500 Scrap became {stored.player_4.save.scrap}`)
assert(stored.player_4.lock.server == "Same", "The old visit gave the save away")

-- The same when the write of the old visit is slow and not failing.
player = server.join(5)
pass(5)
server.data.earn(player, 100, 0)
lag = 2
server.leave(player)
pass(1)
back = server.join(5)
pass(5)
server.data.earn(back, 500, 0)
assert(server.data.store(back), "After a slow write the new visit can't save")
assert(stored.player_5.save.scrap == 600, `After a slow write 100 and 500 Scrap became {stored.player_5.save.scrap}`)

-- Every try on leaving failed. The Scrap is still there for someone who comes back to this server a minute later.
player = server.join(6)
pass(5)
server.data.earn(player, 100, 0)
failures = 4
server.leave(player)
pass(60)
assert(failures == 0, "The old visit stopped trying too early")
back = server.join(6)
pass(1)
assert(server.data.get(back).scrap == 100, "Scrap that couldn't be stored was lost on coming back")
server.leave(back)
pass(1)

-- But not once they have played somewhere else since: that would bring back an old save, with things they spent.
player = server.join(7)
pass(5)
server.data.earn(player, 100, 0)
failures = 4
server.leave(player)
pass(3600)
local elsewhere = newServer("Elsewhere")
local guest7 = elsewhere.join(7)
pass(5)
elsewhere.data.earn(guest7, 30, 0)
elsewhere.leave(guest7)
pass(5)
back = server.join(7)
pass(1)
assert(server.data.get(back).scrap == 30, `An old save came back: {server.data.get(back).scrap}`)

-- Also not when the first answer on coming back gets lost. The second try then finds this server's own lock.
player = server.join(8)
pass(5)
server.data.earn(player, 100, 0)
failures = 4
server.leave(player)
pass(3600)
local guest8 = elsewhere.join(8)
pass(5)
elsewhere.data.earn(guest8, 30, 0)
elsewhere.leave(guest8)
pass(5)
lostAnswers = 1
back = server.join(8)
pass(10)
assert(lostAnswers == 0, "No answer got lost")
assert(server.data.get(back).scrap == 30, `An old save came back on the second try: {server.data.get(back).scrap}`)

-- An ordinary save of the old visit can be so slow that it only lands after the player came back and saved more. It must
-- not take that away, also when the new visit is over by then and its own write failed.
for id, hasLeft in { [9] = false, [10] = true } do
	player = server.join(id)
	pass(5)
	server.data.earn(player, 100, 0)
	lag = 7
	spawn(function()
		server.data.store(player)
	end)
	server.leave(player)
	pass(1)
	back = server.join(id)
	pass(4)
	server.data.earn(back, 500, 0)
	assert(server.data.store(back), "The new visit can't save")
	if hasLeft then
		failures = 4
		server.leave(back)
	end
	pass(20)
	assert(failures == 0, "The new visit stopped trying too early")
	local scrap = stored[`player_{id}`].save.scrap
	assert(scrap == 600, `A slow save of the old visit turned 600 Scrap into {scrap}`)
end

-- A server that shuts down stores everyone, also with trouble on the way, well inside Roblox's 30 seconds.
server = newServer("Closing")
for id = 11, 20 do
	local guest = server.join(id)
	pass(1)
	server.data.earn(guest, 1000, 0)
end
failures = 10
server.close()
pass(15)
for id = 11, 20 do
	local record = stored[`player_{id}`]
	assert(record.save.scrap == 1000 and record.lock == nil, `Player {id} lost something in the shutdown`)
end

-- The server keeps the Kingpin counter and the mark, and opens ten Wardens as one batch.
server = newServer("Crates")
player = server.join(30)
pass(5)
local save = server.data.get(player)
assert(not server.data.markForbidden(player, "GodLeg"), "A God part was marked")
assert(server.data.markForbidden(player, "ForbiddenLeg2") and save.kingpinMark == "ForbiddenLeg2")
assert(player:GetAttribute("ForbiddenMark") == "ForbiddenLeg2")
-- Crate 281 is the first with a raised chance, 2.25%.
save.kingpinDry, save.crates.Kingpin, roll = 280, 1, 0.02
local won = assert(server.data.openCrates(player, "Kingpin", "Weapon", false))
assert(won[1] == "ForbiddenLeg2" and save.kingpinDry == 0 and player:GetAttribute("ForbiddenWithin") == 300)
assert(server.data.markForbidden(player, "") and save.kingpinMark == nil)
assert(player:GetAttribute("ForbiddenMark") == nil)
save.crates.Warden, roll = 10, 0.999
won = assert(server.data.openCrates(player, "Warden", "Weapon", true))
assert(string.match(won[37], "^Siege") and save.kingpinDry == 0, `The tenth of ten Wardens was {won[37]}`)

-- The builder's tips are for a player's first time (Justin, 2026-12-23). A new player gets them, and whoever saved a
-- mech never sees them again, on any server.
local FirstBuild = require("../src/shared/FirstBuild")
local before, after = newServer("Before"), newServer("After")
player = before.join(77)
pass(5)
assert(player:GetAttribute(FirstBuild.DONE) == nil, "A new player gets no tips in the builder")
before.data.markBuilt(player)
assert(player:GetAttribute(FirstBuild.DONE) ~= nil, "The tips stay after saving a mech")
before.leave(player)
pass(20)
back = after.join(77)
pass(5)
assert(back:GetAttribute(FirstBuild.DONE) ~= nil, "The tips come back on the next visit")

print("ok: saves survive leaving, moving on and shutting down")
