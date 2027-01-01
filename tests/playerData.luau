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
-- Servers that can't write at all right now, by name.
local down: { [string]: boolean } = {}
-- How many times each key was written or looked at for writing.
local calls: { [string]: number } = {}
-- How many of the next writes are stored, but their answer gets lost, so they look failed.
local lostAnswers = 0
-- How many seconds the next write takes.
local lag = 0
-- How many seconds the answer to the next write takes, after it is stored.
local slowAnswer = 0
-- What the server's dice show, from 0 up to 1.
local roll = 0.999
-- Who is an admin, by user id.
local admins: { [number]: boolean } = {}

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
		calls[key] = (calls[key] or 0) + 1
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
		if slowAnswer > 0 then
			local seconds = slowAnswer
			slowAnswer = 0
			sleep(seconds)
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
		isAdmin = function(id: number)
			return admins[id] == true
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
	local process: any = nil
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
				return {
					UpdateAsync = function(_, key: string, change: (any) -> any)
						if down[name] then
							error("502: API Services rejected the request")
						end
						store:UpdateAsync(key, change)
					end,
				}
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
	-- Sends a Robux purchase to the real Receipts, and says what Roblox hears back.
	function server.buy(player: any, product: number, purchase: string): string?
		if not process then
			local nothing = setmetatable({}, {
				__index = function()
					return function() end
				end,
			})
			local modules: { [string]: any } = {
				PlayerData = PlayerData,
				RandomItemPolicy = {
					wait = function()
						return true
					end,
				},
			}
			local market: { [string]: any } = {}
			local Receipts = luau.load(fs.readFile("src/server/Receipts.luau"), {
				environment = {
					game = {
						GetService = function(_, service)
							return if service == "MarketplaceService" then market else services[service]
						end,
					},
					script = {
						Parent = setmetatable({}, {
							__index = function(_, module)
								return modules[module] or nothing
							end,
						}),
					},
					require = function(module)
						return if module == "Products" then require("../src/shared/Products") else module
					end,
					task = { wait = sleep },
					warn = function() end,
					Enum = {
						ProductPurchaseDecision = { NotProcessedYet = "later", PurchaseGranted = "granted" },
					},
				},
			})()
			Receipts.start()
			process = market.ProcessReceipt
		end
		local answer: string? = nil
		spawn(function()
			answer = process({ PlayerId = player.UserId, ProductId = product, PurchaseId = purchase })
		end)
		pass(1)
		return answer
	end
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

-- What someone still gets as they leave is in the save that is stored, and an error in it doesn't cost them the rest.
for id, breaks in { [940] = false, [941] = true } do
	local from = newServer(`Leaving{id}`)
	local leaver = from.join(id)
	pass(5)
	from.data.beforeLeaving(function(player)
		from.data.earn(player, 900, 0)
		assert(not breaks, "broken pay")
	end)
	from.data.earn(leaver, 100, 0)
	from.leave(leaver)
	pass(20)
	local save = stored[`player_{id}`].save
	assert(save.scrap == 1000, `Someone who left with 100 Scrap and 900 more to come has {save.scrap}`)
end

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
down.Same = true
server.leave(player)
pass(3600)
local elsewhere = newServer("Elsewhere")
local guest7 = elsewhere.join(7)
pass(5)
elsewhere.data.earn(guest7, 30, 0)
elsewhere.leave(guest7)
pass(5)
-- The old server can write again, and must not.
down.Same = false
pass(200)
assert(stored.player_7.save.scrap == 30, `The old server wrote over a newer save: {stored.player_7.save.scrap}`)
back = server.join(7)
pass(1)
assert(server.data.get(back).scrap == 30, `An old save came back: {server.data.get(back).scrap}`)

-- Also not when the first answer on coming back gets lost. The second try then finds this server's own lock.
player = server.join(8)
pass(5)
server.data.earn(player, 100, 0)
down.Same = true
server.leave(player)
pass(3600)
local guest8 = elsewhere.join(8)
pass(5)
elsewhere.data.earn(guest8, 30, 0)
elsewhere.leave(guest8)
pass(5)
down.Same = false
lostAnswers = 1
back = server.join(8)
pass(10)
assert(lostAnswers == 0, "No answer got lost")
assert(server.data.get(back).scrap == 30, `An old save came back on the second try: {server.data.get(back).scrap}`)

-- Every try on leaving failed and they never come back to this server. It is stored once the store works again, the save
-- is free for every other server, and then this server lets go of it.
server = newServer("Gone")
player = server.join(21)
pass(5)
server.data.earn(player, 2300, 0)
down.Gone = true
server.leave(player)
pass(100)
down.Gone = false
pass(100)
assert(stored.player_21.save.scrap == 2300, `Someone who left lost their Scrap: {stored.player_21.save.scrap}`)
assert(stored.player_21.lock == nil, "Their save stayed locked")
local written = calls.player_21
pass(300)
assert(calls.player_21 == written, "A stored save was written again")

-- The server shuts down before the next autosave. It stores them too, with some trouble on the way, inside Roblox's
-- 30 seconds, also with many of them at once.
server = newServer("Going")
for id = 22, 33 do
	local guest = server.join(id)
	pass(1)
	server.data.earn(guest, 700, 0)
	down.Going = true
	server.leave(guest)
	pass(10)
	down.Going = false
end
failures = 15
server.close()
pass(20)
failures = 0
for id = 22, 33 do
	local record = stored[`player_{id}`]
	assert(record.save.scrap == 700 and record.lock == nil, `Player {id} left before the shutdown and lost Scrap`)
end

-- Another server has them by the time this one can write again, after the old lock ran out. It still has them, then
-- they left it. Neither time may the older save win.
server = newServer("Late")
player = server.join(34)
local other = server.join(35)
pass(5)
server.data.earn(player, 100, 0)
server.data.earn(other, 100, 0)
down.Late = true
server.leave(player)
server.leave(other)
pass(400)
local newer = newServer("Newer")
local stays, goes = newer.join(34), newer.join(35)
pass(5)
newer.data.earn(stays, 30, 0)
newer.data.earn(goes, 30, 0)
newer.leave(goes)
pass(5)
down.Late = false
pass(200)
assert(stored.player_34.lock.server == "Newer", "The old server took a save another server has open")
assert(stored.player_35.save.scrap == 30, `The old server wrote over a newer save: {stored.player_35.save.scrap}`)
newer.leave(stays)
pass(5)
assert(stored.player_34.save.scrap == 30, "The newer visit couldn't save")

-- A visit that was left while it loaded can finish long after, when they are back and have earned more. It must not
-- store its old save over that, also when the newer visit is over by then.
for id, hasLeft in { [36] = false, [37] = true } do
	server = newServer(`Slow{id}`)
	slowAnswer = 10
	player = server.join(id)
	pass(1)
	server.leave(player)
	back = server.join(id)
	pass(1)
	server.data.earn(back, 500, 0)
	assert(server.data.store(back), "The new visit can't save")
	if hasLeft then
		server.leave(back)
	end
	pass(300)
	local scrap = stored[`player_{id}`].save.scrap
	assert(scrap == 500, `A visit that loaded late turned 500 Scrap into {scrap}`)
end

-- A slow retry of an old visit, whose first answer got lost, can reach the store after they have been back, earned more
-- and left again, before that newer save is stored.
server = newServer("Retry")
player = server.join(39)
pass(5)
server.data.earn(player, 100, 0)
lostAnswers = 1
server.leave(player)
lag = 10
pass(4)
back = server.join(39)
pass(1)
server.data.earn(back, 500, 0)
assert(server.data.store(back), "The new visit can't save")
failures = 4
server.leave(back)
pass(300)
assert(stored.player_39.save.scrap == 600, `An old retry turned 600 Scrap into {stored.player_39.save.scrap}`)

-- Someone who leaves while their save loads is still handed back, so no server has to wait for it.
server = newServer("Quick")
slowAnswer = 3
player = server.join(38)
pass(1)
server.leave(player)
pass(10)
assert(stored.player_38.lock == nil, "Leaving while loading left the save locked")

-- They are back while the visit that loaded late still tries to hand its save back. The new visit must still be able to
-- store what they earn when they leave.
server = newServer("Again")
slowAnswer = 3
player = server.join(41)
pass(1)
server.leave(player)
down.Again = true
pass(3)
assert(stored.player_41.lock ~= nil, "The late visit's first try to hand the save back didn't fail")
down.Again = false
back = server.join(41)
pass(10)
server.data.earn(back, 500, 0)
server.leave(back)
pass(10)
assert(stored.player_41.save.scrap == 500, `Leaving again lost the Scrap: {stored.player_41.save.scrap}`)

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

-- The first steps get paid on their own as a new player does them, once, and the alerts hear of every one of them.
local stepsServer = newServer("Steps")
player = stepsServer.join(78)
pass(5)
stepsServer.data.finishFirstFight(player, true)
assert(player:GetAttribute("Scrap") == 300 and player:GetAttribute("StepTarget") == 1, "The target paid nothing")
assert(player:GetAttribute("EarnedSteps") == "Target", "The target has no alert")
stepsServer.data.recordFeats(player, {
	power = 500,
	damage = 100,
	kills = { { targetPower = 500, means = "Shot" } },
	won = false,
})
stepsServer.data.earn(player, 0, 200)
assert(player:GetAttribute("EarnedSteps") == "Target Kill Match", `Alerts: {player:GetAttribute("EarnedSteps")}`)
assert(player:GetAttribute("Scrap") == 1300, `{player:GetAttribute("Scrap")} Scrap instead of 1,300`)
stepsServer.data.earn(player, 0, 50)
assert(player:GetAttribute("Scrap") == 1300 and player:GetAttribute("EarnedSteps") == "Target Kill Match")
stepsServer.leave(player)
pass(20)
back = after.join(78)
pass(5)
after.data.earn(back, 0, 0)
assert(back:GetAttribute("Scrap") == 1300 and back:GetAttribute("StepKill") == 1, "The steps start over")
assert(back:GetAttribute("EarnedSteps") == nil, "Old steps show again on the next visit")

-- Someone who played before there were first steps gets what they did already on joining, once, and nothing after that.
stored.player_79 = copy(stored.player_78)
stored.player_79.lock = nil
local older = stored.player_79.save
-- 5000 XP is level 12, already paid, so the only Rustbox to come is the step's.
older.level = 12
older.xp, older.scrap, older.crates.Rustbox, older.feats = 5000, 0, 0, { Kills = 12 }
for key in older.extras do
	if string.match(key, "^Step") then
		older.extras[key] = nil
	end
end
player = stepsServer.join(79)
pass(5)
assert(
	player:GetAttribute("EarnedSteps") == "Target Match Kill Level",
	`On joining: {player:GetAttribute("EarnedSteps")}`
)
assert(player:GetAttribute("Scrap") == 1300, `An older player got {player:GetAttribute("Scrap")} Scrap, not 1,300`)
assert(stepsServer.data.get(player).crates.Rustbox == 1, "An older player got no Rustbox")
stepsServer.leave(player)
pass(20)
player = stepsServer.join(79)
pass(5)
assert(player:GetAttribute("Scrap") == 1300 and player:GetAttribute("EarnedSteps") == nil, "The steps paid again")
stepsServer.leave(player)
pass(20)
-- XP from the admin panel finishes them too.
player = stepsServer.join(80)
pass(5)
assert(stepsServer.data.give(player, "XP", "", 5000))
assert(player:GetAttribute("StepLevel") == 1, "XP from an admin didn't finish the last step")
stepsServer.leave(player)
pass(20)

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

-- The part they work toward shows on the player and ends once they buy it, win it or are given one.
assert(not server.data.setPartGoal(player, "GodCannon"), "A part Scrap can't buy became a goal")
assert(not server.data.setPartGoal(player, "Banana") and player:GetAttribute("PartGoal") == nil)
assert(server.data.setPartGoal(player, "JunkCannon") and player:GetAttribute("PartGoal") == "JunkCannon")
assert(server.data.setPartGoal(player, "") and player:GetAttribute("PartGoal") == nil and save.goal == nil)
assert(server.data.setPartGoal(player, "JunkCannon"))
save.scrap = 320
assert(server.data.buyPart(player, "JunkCannon"))
assert(player:GetAttribute("PartGoal") == nil and save.goal == nil, "Buying the part didn't end the goal")
-- After selling a copy, the next one still ends it.
assert(server.data.setPartGoal(player, "JunkCannon"))
assert(server.data.sellPart(player, "JunkCannon") and save.goal == "JunkCannon")
assert(server.data.give(player, "Part", "JunkCannon", 1))
assert(save.goal == nil and player:GetAttribute("PartGoal") == nil, "The goal got stuck after a sale")

-- The last copy of a part is never sold, also when no saved mech has it. A player just paid 49 Robux for this one.
save.owned.MilitaryLauncher = 1
local heldBefore = save.scrap
assert(not server.data.sellPart(player, "MilitaryLauncher"), "The only copy of a part was sold")
assert(save.owned.MilitaryLauncher == 1 and save.scrap == heldBefore)
save.owned.MilitaryLauncher = 2
assert(server.data.sellPart(player, "MilitaryLauncher") and save.owned.MilitaryLauncher == 1)
assert(save.scrap == heldBefore + 2400 and not server.data.sellPart(player, "MilitaryLauncher"))
save.owned.MilitaryLauncher, save.scrap = nil, heldBefore

-- An admin plays one visit as a new player and then has their old save back, complete.
local Products = require("../src/shared/Products")
local StarterKit = require("../src/shared/StarterKit")
-- A Rustbox crate, which can be bought any number of times.
local CRATE = 3750277211

local function same(a: any, b: any): boolean
	if type(a) ~= "table" or type(b) ~= "table" then
		return a == b
	end
	for key, value in a do
		if not same(value, b[key]) then
			return false
		end
	end
	for key in b do
		if a[key] == nil then
			return false
		end
	end
	return true
end

admins[40] = true
server = newServer("Admin")
player = server.join(40)
pass(5)
save = server.data.get(player)
-- Their own things: a second mech, more of a part than the kit gives, Scrap and a purchase.
local second = copy(save.builds[1])
table.remove(second)
table.insert(save.builds, second)
save.selected = 2
save.owned.ForbiddenLeg2 = 77
save.scrap += 1234
server.data.addPurchase(player, "old-purchase", Products.list[CRATE], false)
assert(server.data.store(player))
local old = copy(stored.player_40.save)

-- The store fails when the button is pressed: they stay, with their save and no mark.
failures = 1
assert(not server.data.visitAsNew(player, "bye"), "A failed press looked like it worked")
assert(player.kicked == nil, "A failed press sent them away")
assert(same(copy(server.data.get(player)), old), "A failed press changed the save")
pass(100)
assert(same(stored.player_40.save, old), "A failed press left something in the store")
-- Also when it was stored and only the answer got lost.
lostAnswers = 1
assert(not server.data.visitAsNew(player, "bye") and player.kicked == nil)
pass(100)
assert(same(stored.player_40.save, old), "A lost answer left the mark in the store")

assert(server.data.visitAsNew(player, "bye"), "The press didn't work")
assert(player.kicked == "bye", "The press didn't send them away")
server.leave(player)
pass(5)
assert(stored.player_40.lock == nil, "The press left the save locked")

-- The next visit, on another server, is a new player's.
local visitor = newServer("Visit")
player = visitor.join(40)
pass(5)
save = visitor.data.get(player)
assert(save, "The new player's visit didn't start")
assert(same(save.owned, StarterKit.owned), "The new player has more than the starter kit")
assert(#save.builds == 2 and save.scrap == 0 and #save.receipts == 0, "The new player has old things")
assert(save.level == 1 and save.xp == 0 and not save.firstFightDone, "The new player isn't at the start")
assert(visitor.data.isNewcomer(player), "The visit doesn't count as a newcomer")
assert(same(stored.player_40.save, old) and stored.player_40.lock == nil, "The old save isn't stored and unlocked")

-- Nothing can be bought, and a purchase that arrives waits for their own save.
assert(not visitor.data.canBuy(player, Products.list[CRATE]), "A new player's visit can buy")
assert(visitor.buy(player, CRATE, "during-visit") == "later", "A purchase was answered during the visit")
assert(#save.receipts == 0 and (save.crates.Rustbox or 0) == 0, "A purchase went into the temporary save")

visitor.data.earn(player, 2300, 500)
table.insert(save.builds, copy(save.builds[1]))
assert(not visitor.data.store(player), "The temporary save was stored")
assert(not visitor.data.visitAsNew(player, "again"), "A visit marked the store")
pass(200)
assert(same(stored.player_40.save, old) and stored.player_40.lock == nil, "Autosave wrote the visit")
visitor.leave(player)
pass(5)
assert(same(stored.player_40.save, old) and stored.player_40.lock == nil, "Leaving wrote the visit")

-- The visit after that has everything back, on the same server too.
player = visitor.join(40)
pass(5)
save = visitor.data.get(player)
assert(not visitor.data.isNewcomer(player) and save.firstFightDone, "They are still new the visit after")
assert(same(copy(save.builds), old.builds) and save.selected == 2, "Saved mechs are lost")
assert(save.owned.ForbiddenLeg2 == 77 and save.scrap == old.scrap, "Parts or Scrap are lost")
assert(table.find(save.receipts, "old-purchase"), "A purchase is lost")
assert(visitor.data.canBuy(player, Products.list[CRATE]), "They can't buy anymore")
assert(visitor.buy(player, CRATE, "during-visit") == "granted", "The waiting purchase was never handed out")
visitor.leave(player)
pass(5)

-- A server that shuts down during the visit stores nothing of it either.
player = visitor.join(40)
pass(5)
assert(visitor.data.visitAsNew(player, "bye"))
visitor.leave(player)
pass(5)
old = copy(stored.player_40.save)
old.extras.AdminNewPlayer = nil
local closing = newServer("ClosingVisit")
player = closing.join(40)
pass(5)
closing.data.earn(player, 100, 0)
closing.close()
pass(15)
assert(same(stored.player_40.save, old) and stored.player_40.lock == nil, "The shutdown wrote the visit")

-- If Roblox fails while the visit starts, the real save is never at risk. After a failed write the next try starts the
-- visit. After a lost answer the mark is already gone, so they just play on their own save.
for _, trouble in { "failed", "lost" } do
	local from = newServer(`Press{trouble}`)
	player = from.join(40)
	pass(5)
	assert(from.data.visitAsNew(player, "bye"))
	from.leave(player)
	pass(5)
	if trouble == "failed" then
		failures = 1
	else
		lostAnswers = 1
	end
	local to = newServer(`Join{trouble}`)
	player = to.join(40)
	pass(10)
	assert(to.data.isVisiting(player) == (trouble == "failed"), `After a {trouble} write the visit was wrong`)
	assert(stored.player_40.save.extras.AdminNewPlayer == nil and #stored.player_40.save.builds == 3)
	to.leave(player)
	pass(5)
	assert(stored.player_40.lock == nil and same(stored.player_40.save.builds, old.builds))
end

-- An admin who wipes their own save starts new, and that is their real save.
server = newServer("Wipe")
player = server.join(40)
pass(5)
-- If Roblox fails, nothing changed, as the admin is told.
failures = 1
assert(not server.data.wipe(player, "wiped") and player.kicked == nil)
pass(100)
assert(#server.data.get(player).builds == 3, "A failed wipe took the save away")
assert(#stored.player_40.save.builds == 3, "A failed wipe was stored later")
assert(server.data.canBuy(player, Products.list[CRATE]), "A failed wipe locked the shop")
-- A purchase that arrives while the wipe is stored waits for the save they have after it.
lag = 5
spawn(function()
	assert(server.data.wipe(player, "wiped"), "The slow wipe failed")
end)
assert(server.buy(player, CRATE, "during-wipe") == "later", "A purchase went into a save that is being wiped")
pass(10)
assert(player.kicked == "wiped")
server.leave(player)
pass(5)
player = server.join(40)
pass(5)
assert(server.buy(player, CRATE, "during-wipe") == "granted", "The purchase was lost with the wiped save")
assert(not server.data.isVisiting(player) and #server.data.get(player).builds == 2)
server.data.earn(player, 50, 0)
local scrap = server.data.get(player).scrap
server.leave(player)
pass(5)
assert(stored.player_40.save.scrap == scrap, "The visit after a wipe wasn't stored")

-- A player can pile up any amount, from the admin panel or from years of play, and still join again. Their save stays
-- readable and keeps as much as it can hold, never less than the hundreds of millions they saw.
server = newServer("Rich")
player = server.join(81)
pass(5)
for _ = 1, 110 do
	assert(server.data.give(player, "Scrap", "", 10000000))
end
for _ = 1, 1100 do
	server.data.give(player, "XP", "", 1000000)
end
server.leave(player)
pass(20)
back = newServer("RichAgain").join(81)
pass(60)
assert(not back.kicked, "Someone with a billion Scrap can't join anymore")
assert(stored.player_81.save.scrap >= 999000000, `A billion Scrap became {stored.player_81.save.scrap}`)
assert(stored.player_81.save.xp >= 999000000, `A billion XP became {stored.player_81.save.xp}`)

-- The same after any mix of rewards, sales and purchases, starting just under that much of everything.
local Crates = require("../src/shared/Crates")
local nearly = 999999990
local match = { power = 500, damage = 100, kills = { { targetPower = 500, means = "Shot" } }, won = true }
local products = {}
for number, product in Products.list do
	-- A clan is kept in the clan records, not in the save.
	if product.kind ~= "Clan" then
		table.insert(products, number)
	end
end
table.sort(products)
for seed = 1, 40 do
	math.randomseed(seed)
	local id = 1000 + seed
	local from = newServer(`Full{seed}`)
	player = from.join(id)
	pass(5)
	local full = from.data.get(player)
	full.scrap, full.xp, full.deaths = nearly, nearly, nearly
	full.season.passes, full.season.skips = nearly, nearly
	full.extras.OvertimeFights = nearly
	for _, part in { "JunkCannon", "JunkWheel", "StreetLeg", "StreetRailgun", "RiotRamPlate" } do
		full.owned[part] = nearly
	end
	for crate in Crates.list do
		full.crates[crate] = nearly
	end
	for _, feat in { "Wins", "Fights", "Damage", "Kills", "ShotKills" } do
		full.feats[feat] = nearly
	end
	local actions: { () -> () } = {
		function()
			from.data.give(player, "Part", "JunkCannon", 100)
		end,
		function()
			from.data.give(player, "Crate", "Rustbox", 100)
		end,
		function()
			from.data.give(player, "Scrap", "", 10000000)
		end,
		function()
			from.data.give(player, "XP", "", 1000000)
		end,
		function()
			from.data.earn(player, 700, 300)
		end,
		function()
			from.data.sellPart(player, "JunkCannon")
		end,
		function()
			from.data.buyPart(player, "JunkWheel")
		end,
		function()
			from.data.buyCrate(player, "Rustbox")
		end,
		function()
			from.data.openCrates(player, "Rustbox", "Weapon", true)
		end,
		function()
			from.data.recordFeats(player, match)
		end,
		function()
			from.data.recordContracts(player, match)
		end,
		function()
			from.data.recordMatchRewards(player, match)
		end,
		function()
			from.data.recordTime(player, 3600)
		end,
		function()
			from.data.finishFight(player)
		end,
		function()
			from.data.countDeath(player)
		end,
		function()
			local product = products[math.random(#products)]
			from.data.addPurchase(player, `{seed}-{math.random()}`, Products.list[product], math.random() < 0.3, 1)
		end,
	}
	for _ = 1, 60 do
		actions[math.random(#actions)]()
		-- Now and then the autosave, a purchase or the next match stores it on the way.
		if math.random() < 0.1 then
			assert(from.data.store(player), `Seed {seed}: the save couldn't be stored`)
		end
	end
	from.leave(player)
	pass(20)
	local to = newServer(`Back{seed}`)
	back = to.join(id)
	pass(60)
	assert(not back.kicked and to.data.get(back), `Seed {seed}: the save can't be loaded anymore`)
	to.leave(back)
	pass(5)
end

-- A player hears of it when saving keeps failing, until a save works again.
local HudText = require("../src/shared/HudText")
server = newServer("Trouble")
player = server.join(90)
pass(5)
local function notice(): string?
	local line = HudText.saveNotice(nil, player:GetAttribute("SaveFails") or 0)
	return line and line.text
end
assert(not notice())
failures = 1
server.data.store(player)
assert(not notice(), "One failed save is nothing to worry anyone with")
failures = 1
server.data.store(player)
assert(notice() == "The game is having trouble saving. It keeps trying.")
assert(server.data.store(player))
assert(not notice(), "The line stays after a save worked")

-- A player's settings follow them: what they save is kept, and another server hands it back to their device.
do
	local first, second = newServer("Tuned"), newServer("Later")
	local tuner = first.join(91)
	pass(5)
	assert(tuner:GetAttribute("SettingLookSpeed") == 100 and tuner:GetAttribute("SettingFewerFlashes") == 0)
	first.data.saveSettings(tuner, { LookSpeed = 150, FewerFlashes = 1 })
	assert(tuner:GetAttribute("SettingLookSpeed") == 150, "The change doesn't show")
	first.leave(tuner)
	pass(20)
	local again = second.join(91)
	pass(5)
	assert(again:GetAttribute("SettingLookSpeed") == 150 and again:GetAttribute("SettingFewerFlashes") == 1)
	assert(again:GetAttribute("SettingGameVolume") == 100, "An untouched one moved")
end

-- Players are moved to another server of the game in the middle of a visit. The save is stored and given up before they
-- go, so the next server has all of it at once, and nothing changes here after that.
do
	-- Starts a hand-over or a take-back, and says what it answered once it did.
	local function start(run: (any) -> boolean, player: any): () -> boolean?
		local answer: boolean? = nil
		spawn(function()
			answer = run(player)
		end)
		return function()
			return answer
		end
	end
	-- Whether another server could load the save right away, without waiting for it.
	local SaveRecord = require("../src/shared/SaveRecord")
	local function isFree(id: number): boolean
		return SaveRecord.open(copy(stored[`player_{id}`]), "Elsewhere", math.floor(now)) == "ok"
	end

	local here, there = newServer("From"), newServer("To")
	local player = here.join(200)
	pass(5)
	here.data.earn(player, 500, 100)
	assert(here.data.addPurchase(player, "before-move", Products.list[CRATE], false) == nil)
	local mine = here.data.get(player)
	local scrap, crates = mine.scrap, mine.crates.Rustbox
	local whole = copy(mine)
	assert(not isFree(200), "The save of someone playing here is free for others")
	lag = 2
	local answer = start(here.data.handOver, player)
	assert(answer() == nil, "It said the save was stored before it was")
	assert(here.data.get(player) == nil, "The save can still be changed while it is handed over")
	-- A second call at the same time waits for the same thing.
	local again = start(here.data.handOver, player)
	assert(again() == nil, "The second call answered before the save was stored")
	here.data.earn(player, 1000, 0)
	here.data.addPurchase(player, "mid-move", Products.list[CRATE], false)
	assert(not here.data.give(player, "Scrap", "", 1000) and not here.data.store(player))
	assert(here.buy(player, CRATE, "mid-move") ~= "granted", "A purchase was confirmed while the save was moving")
	pass(5)
	assert(answer() == true and again() == true, "The save wasn't handed over")
	assert(here.data.handOver(player), "Asking again says it isn't stored")
	assert(here.data.get(player) == nil, "The save is still here after the hand-over")
	here.data.earn(player, 1000, 0)
	pass(200)
	assert(same(stored.player_200.save, whole), "The stored save isn't what they had")
	local guest = there.join(200)
	assert(there.data.get(guest), "The next server has to wait for the save")
	assert(there.buy(guest, CRATE, "mid-move") == "granted", "The purchase never arrived")
	assert(there.buy(guest, CRATE, "mid-move") == "granted")
	assert(there.data.get(guest).crates.Rustbox == crates + 1, "The purchase was lost or doubled")
	assert(there.data.get(guest).scrap == scrap)
	there.data.earn(guest, 30, 0)
	assert(there.data.store(guest))
	-- They leave the first server, which writes nothing anymore, not even when it shuts down.
	there.leave(guest)
	pass(5)
	local written = calls.player_200
	here.leave(player)
	pass(200)
	assert(calls.player_200 == written, "The old server wrote a save it had handed over")
	assert(stored.player_200.lock == nil and stored.player_200.save.scrap == scrap + 30)
	-- Later they come back to the first server and have what they did elsewhere.
	local back = here.join(200)
	pass(5)
	assert(here.data.get(back).scrap == scrap + 30, "Coming back gave them an old save")
	here.data.earn(back, 5, 0)
	here.leave(back)
	pass(5)
	assert(stored.player_200.save.scrap == scrap + 35 and stored.player_200.lock == nil)

	-- A server that shuts down before someone it handed over is gone leaves their save alone.
	player = here.join(214)
	pass(5)
	assert(here.data.handOver(player))
	written = calls.player_214
	here.close()
	pass(20)
	assert(calls.player_214 == written, "The shutdown wrote a save that was handed over")

	-- Roblox fails for a moment: it tries again.
	here = newServer("Flaky")
	player = here.join(201)
	pass(5)
	here.data.earn(player, 100, 0)
	failures = 2
	answer = start(here.data.handOver, player)
	pass(10)
	assert(answer() == true and stored.player_201.save.scrap == 100, "Two failures stopped the hand-over")

	-- Roblox fails every time: they play on here as before.
	player = here.join(202)
	pass(5)
	here.data.earn(player, 100, 0)
	failures = 3
	answer = start(here.data.handOver, player)
	pass(10)
	assert(failures == 0, "It didn't try three times")
	assert(answer() == false, "It said a save was stored that wasn't")
	assert(here.data.get(player) and here.data.get(player).scrap == 100, "A failed hand-over took the save away")
	assert(not isFree(202), "A failed hand-over gave up the lock")
	here.data.earn(player, 30, 0)
	assert(here.data.store(player))
	assert(stored.player_202.save.scrap == 130, "Saves stopped landing after a failed hand-over")
	here.data.earn(player, 5, 0)
	here.leave(player)
	pass(20)
	assert(stored.player_202.save.scrap == 135 and stored.player_202.lock == nil)

	-- It was stored and only the answer got lost.
	player = here.join(203)
	pass(5)
	here.data.earn(player, 100, 0)
	lostAnswers = 1
	answer = start(here.data.handOver, player)
	pass(10)
	assert(lostAnswers == 0 and answer() == true, "A lost answer failed the hand-over")
	assert(isFree(203) and stored.player_203.save.scrap == 100)

	-- The same, and Roblox is down right after, so this server can't know it was stored. They stay, and what they do
	-- from now on must still be saved.
	for id, lost in { [204] = 3, [205] = 1 } do
		player = here.join(id)
		pass(5)
		here.data.earn(player, 100, 0)
		lostAnswers = lost
		answer = start(here.data.handOver, player)
		down.Flaky = lost == 1
		pass(10)
		down.Flaky = false
		assert(lostAnswers == 0 and answer() == false)
		here.data.earn(player, 30, 0)
		assert(here.data.store(player), "They play on, but nothing is saved anymore")
		assert(stored[`player_{id}`].save.scrap == 130, "What they did after the failed hand-over is lost")
		assert(not isFree(id), "The lock never came back")
	end

	-- A save that is under way, as the autosave's can be, must not lock it again after the hand-over.
	here = newServer("Auto")
	player = here.join(206)
	pass(5)
	here.data.earn(player, 100, 0)
	lag = 10
	spawn(function()
		here.data.store(player)
	end)
	assert(lag == 0, "No save was under way")
	answer = start(here.data.handOver, player)
	assert(answer() == true)
	pass(20)
	assert(isFree(206) and stored.player_206.save.scrap == 100, "A late save locked it again")

	-- Whatever they piled up, the next server can still read it.
	player = here.join(215)
	pass(5)
	for _ = 1, 110 do
		assert(here.data.give(player, "Scrap", "", 10000000))
	end
	assert(here.data.handOver(player))
	local rich = newServer("RichMove")
	local moved = rich.join(215)
	pass(5)
	assert(not moved.kicked and rich.data.get(moved), "The next server can't read the save")

	-- They leave during a hand-over that fails and come right back to this server: they have what they had.
	player = here.join(216)
	pass(5)
	here.data.earn(player, 100, 0)
	down.Auto = true
	answer = start(here.data.handOver, player)
	here.leave(player)
	local returned = here.join(216)
	pass(20)
	down.Auto = false
	pass(30)
	assert(here.data.get(returned) and here.data.get(returned).scrap == 100, "Coming right back lost what they had")

	-- The move fails: they get the same save back and play on.
	here = newServer("Stay")
	player = here.join(207)
	pass(5)
	here.data.earn(player, 100, 50)
	assert(here.data.takeBack(player), "Someone who was never handed over has no save")
	whole = copy(here.data.get(player))
	assert(here.data.handOver(player))
	lag = 2
	answer = start(here.data.takeBack, player)
	again = start(here.data.takeBack, player)
	assert(answer() == nil and again() == nil and here.data.get(player) == nil)
	pass(5)
	assert(answer() == true and again() == true, "They didn't get their save back")
	assert(same(copy(here.data.get(player)), whole), "It isn't the save they had")
	assert(not isFree(207), "They play on without the lock")
	here.data.earn(player, 30, 0)
	assert(here.data.store(player) and stored.player_207.save.scrap == whole.scrap + 30)
	here.data.earn(player, 5, 0)
	here.leave(player)
	pass(20)
	assert(stored.player_207.save.scrap == whole.scrap + 35 and stored.player_207.lock == nil)

	-- The save can't be loaded again: as on joining, they are sent out and nothing is changed.
	player = here.join(208)
	pass(5)
	here.data.earn(player, 100, 0)
	assert(here.data.handOver(player))
	whole = copy(stored.player_208)
	down.Stay = true
	answer = start(here.data.takeBack, player)
	pass(60)
	down.Stay = false
	assert(answer() == false and here.data.get(player) == nil)
	assert(player.kicked and string.find(player.kicked, "couldn't be loaded"), "They weren't told")
	here.leave(player)
	pass(200)
	assert(same(stored.player_208, whole), "A save that couldn't be loaded was written")

	-- They leave while it is being taken back: the next server doesn't have to wait.
	player = here.join(209)
	pass(5)
	here.data.earn(player, 100, 0)
	assert(here.data.handOver(player))
	slowAnswer = 3
	answer = start(here.data.takeBack, player)
	here.leave(player)
	pass(10)
	assert(answer() == false)
	assert(isFree(209) and stored.player_209.save.scrap == 100, "Leaving during a take-back left the save locked")

	-- They leave while it is being handed over and Roblox is down. It is stored once it can be.
	player = here.join(210)
	pass(5)
	here.data.earn(player, 100, 0)
	down.Stay = true
	answer = start(here.data.handOver, player)
	here.leave(player)
	pass(20)
	down.Stay = false
	assert(answer() == false)
	pass(200)
	assert(stored.player_210.save.scrap == 100 and isFree(210), "Leaving during a hand-over lost the save")

	-- They leave while a slow hand-over is under way: stored, free, and nothing more is written.
	player = here.join(211)
	pass(5)
	here.data.earn(player, 100, 0)
	lag = 3
	answer = start(here.data.handOver, player)
	here.leave(player)
	pass(10)
	assert(answer() == true and isFree(211) and stored.player_211.save.scrap == 100)
	written = calls.player_211
	pass(200)
	assert(calls.player_211 == written)

	-- The server shuts down in the middle of a hand-over.
	here = newServer("Shut")
	player = here.join(212)
	pass(5)
	here.data.earn(player, 100, 0)
	failures = 1
	answer = start(here.data.handOver, player)
	here.close()
	pass(10)
	assert(stored.player_212.save.scrap == 100 and isFree(212), "The shutdown lost a save on its way")

	-- An admin's visit as a new player has nothing to hand over, and neither has a save that is being wiped.
	admins[213] = true
	here = newServer("AdminMove")
	player = here.join(213)
	pass(5)
	assert(here.data.visitAsNew(player, "bye"))
	here.leave(player)
	pass(5)
	player = here.join(213)
	pass(5)
	written = calls.player_213
	assert(not here.data.handOver(player), "A new player's visit was handed over")
	assert(here.data.get(player) and calls.player_213 == written, "The visit was stored or taken away")
	here.leave(player)
	pass(5)
	-- Nor one whose admin just asked to be new on their next visit.
	player = here.join(213)
	pass(5)
	lag = 3
	local pressed = false
	spawn(function()
		pressed = here.data.visitAsNew(player, "bye")
	end)
	assert(not here.data.handOver(player), "A save was handed over in the middle of the press")
	pass(10)
	assert(pressed, "The press didn't work")
	here.leave(player)
	pass(5)
	-- That visit, and the next one is their own again.
	for _ = 1, 2 do
		player = here.join(213)
		pass(5)
		here.leave(player)
		pass(5)
	end
	player = here.join(213)
	pass(5)
	lag = 3
	spawn(function()
		assert(here.data.wipe(player, "wiped"))
	end)
	assert(not here.data.handOver(player), "A save that is being wiped was handed over")
	pass(10)
end

print("ok: saves survive leaving, moving on, shutting down and an admin's visit as a new player")
