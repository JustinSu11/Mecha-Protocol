-- The queue that all hangar servers share. Runs the real TicketStore and MatchMaker on several servers against memory
-- stores in memory, which expire, fail, and let other servers write between a read and a write. The numbers are from
-- the request of 2026-12-24 and Roblox's documented limits.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local serde = require("@lune/serde")

local MatchMaker = require("../src/server/MatchMaker")

local now = 0
-- Request units used, counted as Roblox does: a read of a range costs one per item, and UpdateAsync is counted as two.
local units = 0
-- The same for the one partition that each sorted map is on.
local sortedUnits = 0
local down = false
-- Whether every call pauses, so a test can run two servers in turns or stop one halfway.
local stepping = false
-- Runs once, between the read and the write of the next UpdateAsync.
local between: (() -> ())? = nil
-- Makes the next UpdateAsync store its value and then fail, as when only the answer gets lost.
local loseAnswer = false

type Item = { value: any, sortKey: number?, expires: number, version: number }
local maps: { [string]: { [string]: Item } } = {}

local function copy(value: any): any
	return if value == nil then nil else serde.decode("json", serde.encode("json", value))
end

local function call(cost: number)
	if stepping then
		coroutine.yield()
	end
	units += cost
	if down then
		error("InternalError")
	end
end

local function map(name: string)
	maps[name] = maps[name] or {}
	local data = maps[name]
	local function read(key: string): Item?
		local item = data[key]
		if item and item.expires <= now then
			data[key] = nil
			return nil
		end
		return item
	end
	local function write(key: string, value: any, sortKey: number?, life: number)
		local old = data[key]
		data[key] =
			{ value = copy(value), sortKey = sortKey, expires = now + life, version = (old and old.version or 0) + 1 }
	end
	local isSorted = string.sub(name, 1, 7) == "sorted "
	local function charge(cost: number)
		if isSorted then
			sortedUnits += cost
		end
		call(cost)
	end
	return {
		UpdateAsync = function(_, key: string, change: (any, number?) -> (any, number?), life: number)
			charge(2)
			while true do
				local item = read(key)
				local version = item and item.version
				local value, sortKey = change(copy(item and item.value), item and item.sortKey)
				if stepping then
					coroutine.yield()
				end
				local meanwhile = between
				if meanwhile then
					between = nil
					meanwhile()
				end
				if value == nil then
					return nil
				end
				local current = read(key)
				if (current and current.version) == version then
					write(key, value, sortKey, life)
					if loseAnswer then
						loseAnswer = false
						error("The answer took too long")
					end
					return value, sortKey
				end
			end
		end,
		SetAsync = function(_, key: string, value: any, life: number)
			charge(1)
			write(key, value, nil, life)
		end,
		GetAsync = function(_, key: string)
			charge(1)
			local item = read(key)
			return copy(item and item.value)
		end,
		RemoveAsync = function(_, key: string)
			charge(1)
			data[key] = nil
		end,
		GetRangeAsync = function(_, _direction, count: number, _lower: any, upper: { sortKey: number }?)
			assert(count <= 200, "Roblox reads at most 200 items at once")
			local items = {}
			for key in data do
				local item = read(key)
				if item and (not upper or item.sortKey < upper.sortKey) then
					table.insert(items, { key = key, value = copy(item.value), sortKey = item.sortKey })
				end
			end
			table.sort(items, function(a, b)
				if a.sortKey ~= b.sortKey then
					return a.sortKey < b.sortKey
				end
				return a.key < b.key
			end)
			while #items > count do
				table.remove(items)
			end
			charge(math.max(#items, 1))
			return items
		end,
	}
end

local guids = 0
local services = {
	HttpService = {
		GenerateGUID = function()
			guids += 1
			return `match-{guids}`
		end,
	},
	MemoryStoreService = {
		GetSortedMap = function(_, name: string)
			return map(`sorted {name}`)
		end,
		GetHashMap = function(_, name: string)
			return map(`hash {name}`)
		end,
	},
	ReplicatedStorage = { Shared = { GameConfig = require("../src/shared/GameConfig") } },
}

-- What one hangar server has: its own copy of the module.
local function server(level: string?): any
	local store = luau.load(fs.readFile("src/server/TicketStore.luau"), {
		environment = {
			game = {
				GetService = function(_, name: string)
					return (services :: any)[name]
				end,
			},
			script = { Parent = { MatchMaker = MatchMaker } },
			require = function(module: any)
				return module
			end,
			Enum = { SortDirection = { Ascending = "Ascending" } },
		},
	})()
	store.setup(level or "Solo", "Rookie")
	return store
end

local function reset()
	table.clear(maps)
	now, units, sortedUnits, down, stepping, between, loseAnswer = 1800000000, 0, 0, false, false, nil, false
end

local function ticket(id: string, users: { number }, from: string): MatchMaker.Ticket
	return { id = id, users = users, since = now, server = from }
end

local function planOf(store: any, match: string?): { [string]: boolean }
	local plan = store.plan(match)
	assert(plan, "A match has no plan")
	local ids = {}
	for _, entry in plan.tickets do
		ids[entry.id] = true
	end
	return ids
end

local function leads(store: any, name: string): number
	if not store.takeLead(name) then
		return 0
	end
	local tickets = store.open()
	if not tickets then
		return 0
	end
	local made = MatchMaker.make(tickets, now, 1)
	for _, match in made do
		store.start(match)
	end
	return #made
end

-- Players of two servers at the same time end up in one match.
reset()
local a, b = server(), server()
local anna, ben = ticket("anna", { 1 }, "a"), ticket("ben", { 2 }, "b")
assert(a.refresh(anna) == nil and b.refresh(ben) == nil, "A new ticket already had a match")
assert(leads(a, "a") == 0, "A match started before anyone waited 20 seconds")
for _ = 1, 10 do
	now += 2
	a.refresh(anna)
	b.refresh(ben)
	leads(a, "a")
	leads(b, "b")
end
local annas, bens = a.refresh(anna), b.refresh(ben)
assert(annas and annas == bens, "Two servers' players didn't end up in one match")
assert(planOf(b, annas).anna and planOf(b, annas).ben, "The plan doesn't list both")
local plan = b.plan(annas)
assert(plan.level == "Solo" and plan.bracket == "Rookie", "The plan doesn't say which queue it is from")
assert(#a.open() == 0, "A matched squad is still waiting")
b.finish(annas)
assert(b.plan(annas) == nil, "A finished match still has a plan")

-- Each level and bracket has its own queue and its own leader.
reset()
a, b = server("Solo"), server("Duo")
a.refresh(ticket("solo", { 1 }, "a"))
assert(#b.open() == 0, "A Solo squad showed up in Duo")
assert(a.takeLead("a") and b.takeLead("b"), "One queue's leader kept another queue from having one")

-- A plan lasts 10 minutes.
reset()
a = server()
a.refresh(ticket("anna", { 1 }, "a"))
assert(a.start({ tickets = a.open() }), "A match didn't start")
local kept = `match-{guids}`
now += 599
assert(a.plan(kept), "The plan was gone before 10 minutes")
now += 2
assert(a.plan(kept) == nil, "The plan stayed after 10 minutes")

-- One server leads at a time. It keeps the job by renewing, and loses it 6 seconds after it stops.
reset()
a, b = server(), server()
assert(a.takeLead("a"), "Nobody could lead")
assert(not b.takeLead("b"), "Two servers lead at once")
now += 5
assert(a.takeLead("a"), "The leader couldn't renew")
now += 5
assert(not b.takeLead("b"), "Renewing didn't keep the job")
now += 2
assert(b.takeLead("b"), "A dead leader was never replaced")

-- A crashed server's tickets are gone 15 seconds after their last refresh.
reset()
a, b = server(), server()
a.refresh(ticket("ghost", { 1 }, "a"))
now += 14
assert(#b.open() == 1, "A ticket was gone before 15 seconds")
now += 2
assert(#b.open() == 0, "A crashed server's ticket stayed")

-- A player who cancels is out, also when a refresh was already on its way.
reset()
a = server()
local mine = ticket("mine", { 1 }, "a")
a.refresh(mine)
assert(a.cancel("mine") == nil, "Leaving the queue gave a match")
assert(#a.open() == 0, "A cancelled ticket is still waiting")
local match, ok = a.refresh(mine)
assert(match == nil and ok and #a.open() == 0, "A late refresh brought a cancelled ticket back")

-- A cancel in the moment the match is made: before the mark it takes the player out, after it they are too late.
reset()
a, b = server(), server()
local stays, goes = ticket("stays", { 1 }, "a"), ticket("goes", { 2 }, "b")
a.refresh(stays)
b.refresh(goes)
local both = a.open()
-- "goes" sorts before "stays", so this runs between the read and the write of its mark.
local answer: string? = "not asked"
between = function()
	answer = b.cancel("goes")
end
assert(a.start({ tickets = both }), "The match didn't start for the one who stayed")
assert(answer == nil, "A player who left in time was told they have a match")
match = a.refresh(stays)
assert(planOf(a, match).stays and not planOf(a, match).goes, "A player who left is still expected")
assert(b.refresh(goes) == nil, "A player who left got a match")
assert(a.cancel("stays") == match, "Cancelling after the match was made didn't say it is too late")
assert(a.refresh(stays) == match, "A too late cancel took the match away")
-- A match of which nobody comes leaves no plan behind.
reset()
a = server()
a.refresh(ticket("gone", { 1 }, "a"))
local gone = a.open()
a.cancel("gone")
assert(not a.start({ tickets = gone }), "A match of nobody started")
assert(a.plan(`match-{guids}`) == nil, "A match of nobody left a plan")

-- Two servers that both think they lead never put a squad into two matches, in whatever order their calls run.
math.randomseed(7)
for _ = 1, 300 do
	reset()
	a, b = server(), server()
	local squads = {}
	for at = 1, 6 do
		squads[at] = ticket(`s{at}`, { at }, "a")
		a.refresh(squads[at])
	end
	local seen = { a.open(), b.open() }
	local first = guids
	stepping = true
	local running = {
		coroutine.create(function()
			a.start({ tickets = seen[1] })
		end),
		coroutine.create(function()
			b.start({ tickets = seen[2] })
		end),
	}
	while #running > 0 do
		local at = math.random(#running)
		local fine, problem = coroutine.resume(running[at])
		assert(fine, problem)
		if coroutine.status(running[at]) == "dead" then
			table.remove(running, at)
		end
	end
	stepping = false
	local listed: { [string]: number } = {}
	for id = first + 1, guids do
		local entry = a.plan(`match-{id}`)
		for _, one in if entry then entry.tickets else {} do
			listed[one.id] = (listed[one.id] or 0) + 1
		end
	end
	for _, squad in squads do
		assert(listed[squad.id] == 1, "Two leaders put a squad into two matches, or into none")
		local got = a.refresh(squad)
		assert(got and planOf(a, got)[squad.id], "A squad's match doesn't expect it")
	end
end

-- A leader that dies halfway: whoever was marked finds their plan, and the rest get the next match.
for stop = 0, 40 do
	reset()
	a, b = server(), server()
	local squads = {}
	for at = 1, 4 do
		squads[at] = ticket(`s{at}`, { at }, "b")
		b.refresh(squads[at])
	end
	assert(a.takeLead("a"))
	local tickets = a.open()
	stepping = true
	local dying = coroutine.create(function()
		a.start({ tickets = tickets })
	end)
	for _ = 0, stop do
		if coroutine.status(dying) ~= "dead" then
			assert(coroutine.resume(dying))
		end
	end
	stepping = false
	for _ = 1, 15 do
		now += 2
		for _, squad in squads do
			if not squad.match then
				squad.match = b.refresh(squad)
			end
		end
		leads(b, "b")
	end
	for _, squad in squads do
		assert(squad.match, "A squad never got a match after the leader died")
		assert(planOf(b, squad.match)[squad.id], "A squad was sent to a match that doesn't expect it")
	end
end

-- A mark that is stored while its answer gets lost still has its squad expected.
reset()
a = server()
local unlucky = ticket("unlucky", { 1 }, "a")
a.refresh(unlucky)
local open = a.open()
loseAnswer = true
a.start({ tickets = open })
match = a.refresh(unlucky)
assert(match and planOf(a, match).unlucky, "A squad whose mark lost its answer isn't expected")

-- While the store fails, every call says so without an error, and the queue goes on afterwards.
reset()
a = server()
local patient = ticket("patient", { 1 }, "a")
a.refresh(patient)
down = true
local got, worked = a.refresh(patient)
assert(got == nil and not worked, "A failed refresh looked fine")
assert(a.cancel("patient") == nil and a.takeLead("a") == false, "A failed call claimed something")
assert(a.open() == nil and a.plan("match-1") == nil, "A failed read gave data")
assert(a.start({ tickets = { patient } }) == false, "A match started while nothing could be stored")
a.finish("match-1")
down = false
for _ = 1, 11 do
	now += 2
	patient.match = patient.match or a.refresh(patient)
	leads(a, "a")
end
assert(a.refresh(patient), "The queue didn't go on after the store failed for a while")

-- What is read back is checked: nothing that isn't a ticket or a plan gets through.
reset()
a = server()
local raw = services.MemoryStoreService:GetSortedMap("Fight/Solo/Rookie")
local bad = {
	"text",
	{},
	{ id = "bad", users = {}, since = 1, server = "a" },
	{ id = "bad", users = { 1, 2 }, since = 1, server = "a" },
	{ id = "bad", users = { "1" }, since = 1, server = "a" },
	{ id = "bad", users = { 1 }, since = "now", server = "a" },
	{ id = "bad", users = { 1 }, since = -1, server = "a" },
	{ id = "bad", users = { 1 }, since = 1, server = string.rep("a", 100) },
	{ id = "bad", users = { 1 }, since = 1, server = "a", match = 5 },
	{ id = "other", users = { 1 }, since = 1, server = "a" },
}
for _, value in bad do
	raw:UpdateAsync("bad", function()
		return value, 1
	end, 15)
	assert(#a.open() == 0, `A broken ticket got through: {serde.encode("json", { value })}`)
end
local stored = services.MemoryStoreService:GetHashMap("Matches")
local person = { id = "p", users = { 1 }, since = 1, server = "a" }
local crowd = {}
for at = 1, 33 do
	crowd[at] = person
end
for _, value in
	{
		"text",
		{ level = "Quad", bracket = "Rookie", tickets = {} },
		{ level = "Solo", bracket = 1, tickets = {} },
		{ level = "Solo", bracket = "Rookie", tickets = { "p" } },
		{ level = "Solo", bracket = "Rookie", tickets = crowd },
	} :: { any }
do
	stored:SetAsync("broken", value, 600)
	assert(a.plan("broken") == nil, "A broken plan got through")
end

-- The request units of one minute, against Roblox's 1000 + 120 for each player of the game. Every server refreshes
-- each of its queued squads and asks for the lead every 2 seconds. `back` is how many seconds after their match starts a
-- player presses FIGHT again, 0 for a queue that is never empty.
local function minute(servers: number, each: number, back: number): (number, number, number)
	reset()
	math.randomseed(11)
	local hangars = {}
	local players = {}
	local presses = 0
	for at = 1, servers do
		hangars[at] = server()
		for one = 1, each do
			table.insert(
				players,
				{ server = at, user = at * 1000 + one, from = now + math.random(0, back), ticket = nil }
			)
		end
	end
	local made = 0
	-- Long enough to settle before the minute that counts.
	local settle = back + 60
	for second = 0, settle + 58, 2 do
		if second == settle then
			units, sortedUnits, made = 0, 0, 0
		end
		for _, player in players do
			if not player.ticket and player.from <= now then
				presses += 1
				player.ticket = ticket(`t{presses}`, { player.user }, `server{player.server}`)
			end
			if player.ticket and hangars[player.server].refresh(player.ticket) then
				player.ticket, player.from = nil, now + back
			end
		end
		for at, hangar in hangars do
			made += leads(hangar, `server{at}`)
		end
		now += 2
	end
	return units, sortedUnits, made
end

for _, case in
	{
		{ name = "1 server, 1 player", servers = 1, each = 1, back = 0 },
		{ name = "20 servers, 600 players, back 3 minutes after a match starts", servers = 20, each = 30, back = 180 },
		{ name = "20 servers, 600 players, all of them queued all the time", servers = 20, each = 30, back = 0 },
	}
do
	local used, onSorted, made = minute(case.servers, case.each, case.back)
	local limit = 1000 + 120 * case.servers * case.each
	print(`{case.name}: {used} of {limit} units a minute, {onSorted} of them on the queue's map, {made} matches`)
	assert(made > 0, "No match started")
	assert(used < limit, "The queue needs more request units than Roblox gives")
end

print("ticketStore: ok")
