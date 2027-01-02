-- The queue that all hangar servers share. Runs the real TicketStore and MatchMaker on several servers against memory
-- stores in memory, which expire, fail, and let other servers write between a read and a write. The numbers are from
-- the request of 2026-12-24 and Roblox's documented limits.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local serde = require("@lune/serde")

local MatchMaker = require("../src/server/MatchMaker")

-- The Roblox place that the matches here run in: the real one of the Solo hangar, because the ids are that long.
local PLACE = 125952188173765

local now = 0
-- Request units used, counted as Roblox does: a read of a range costs one per item, and UpdateAsync is counted as two.
local units = 0
-- The same for the one partition that each sorted map is on.
local sortedUnits = 0
local down = false
-- When `down` ends by itself.
local upAt: number? = nil
-- Calls on the maps whose name holds this fail.
local broken: string? = nil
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
		if broken and string.find(name, broken, 1, true) then
			error("InternalError")
		end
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
		SetAsync = function(_, key: string, value: any, life: number, sortKey: number?)
			charge(1)
			write(key, value, sortKey, life)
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
		GetRangeAsync = function(
			_,
			_direction,
			count: number,
			lower: { sortKey: number }?,
			upper: { sortKey: number }?
		)
			assert(count <= 200, "Roblox reads at most 200 items at once")
			local items = {}
			for key in data do
				local item = read(key)
				if
					item
					and (not lower or item.sortKey > lower.sortKey)
					and (not upper or item.sortKey < upper.sortKey)
				then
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
	ReplicatedStorage = {
		Shared = {
			GameConfig = require("../src/shared/GameConfig"),
			ServerBoost = require("../src/shared/ServerBoost"),
		},
	},
}

-- What one hangar server has: its own copy of the module.
local function server(level: string?, bracket: string?): any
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
			warn = function() end,
			task = {
				wait = function(seconds: number)
					now += seconds
					if upAt and now >= upAt then
						down, upAt = false, nil
					end
				end,
			},
			os = {
				time = function()
					return now
				end,
			},
		},
	})()
	store.setup(level or "Solo", bracket or "Rookie")
	return store
end

local function reset()
	table.clear(maps)
	now, units, sortedUnits, down, stepping, between, loseAnswer = 1800000000, 0, 0, false, false, nil, false
	broken = nil
end

local function ticket(id: string, users: { number }): MatchMaker.Ticket
	return { id = id, users = users, since = now, avoid = {} }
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
	if #tickets > 0 then
		local placed
		placed, tickets = MatchMaker.fill(tickets, store.openMatches() or {})
		for _, place in placed do
			store.join(place.ticket, place.match)
		end
	end
	local made = MatchMaker.make(tickets, now)
	for _, match in made do
		store.start(match, PLACE)
	end
	return #made
end

-- Players of two servers at the same time end up in one match.
reset()
local a, b = server(), server()
local anna, ben = ticket("anna", { 1 }), ticket("ben", { 2 })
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
a, b = server("Solo"), server("Teams")
a.refresh(ticket("solo", { 1 }))
assert(#b.open() == 0, "A Solo squad showed up in Teams")
assert(a.takeLead("a") and b.takeLead("b"), "One queue's leader kept another queue from having one")

-- One hangar server serves both modes, each with its own queue, and a match is of the mode its players picked.
a.refresh({ id = "pair", users = { 2, 3 }, since = now, level = "Teams", avoid = {} })
assert(#a.open() == 1 and #a.open("Teams") == 1 and #b.open() == 1, "The modes share a queue")
assert(a.start({ tickets = a.open("Teams") }, PLACE))
assert(a.plan(`match-{guids}`).level == "Teams", "A Teams match got the rules of Solo")
assert(#a.openMatches("Teams") == 1 and #a.openMatches() == 0)
assert(a.openMatches("Teams")[1].room == 30)

-- A plan lasts 10 minutes.
reset()
a = server()
a.refresh(ticket("anna", { 1 }))
assert(a.start({ tickets = a.open() }, PLACE), "A match didn't start")
local kept = `match-{guids}`
now += 599
assert(a.plan(kept), "The plan was gone before 10 minutes")
now += 2
local gonePlan, couldRead = a.plan(kept)
assert(gonePlan == nil, "The plan stayed after 10 minutes")
assert(couldRead, "A plan that is gone looked like a store that can't be read")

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
a.refresh(ticket("ghost", { 1 }))
now += 14
assert(#b.open() == 1, "A ticket was gone before 15 seconds")
now += 2
assert(#b.open() == 0, "A crashed server's ticket stayed")

-- A player who cancels is out, also when a refresh was already on its way.
reset()
a = server()
local mine = ticket("mine", { 1 })
a.refresh(mine)
assert(a.cancel("mine") == nil, "Leaving the queue gave a match")
assert(#a.open() == 0, "A cancelled ticket is still waiting")
local match, ok = a.refresh(mine)
assert(match == nil and ok and #a.open() == 0, "A late refresh brought a cancelled ticket back")

-- A cancel in the moment the match is made: before the mark it takes the player out, after it they are too late.
reset()
a, b = server(), server()
local stays, goes = ticket("stays", { 1 }), ticket("goes", { 2 })
a.refresh(stays)
b.refresh(goes)
local both = a.open()
-- "goes" sorts before "stays", so this runs between the read and the write of its mark.
local answer: string? = "not asked"
between = function()
	answer = b.cancel("goes")
end
assert(a.start({ tickets = both }, PLACE), "The match didn't start for the one who stayed")
assert(answer == nil, "A player who left in time was told they have a match")
match = a.refresh(stays)
assert(planOf(a, match).stays and not planOf(a, match).goes, "A player who left is still expected")
assert(b.refresh(goes) == nil, "A player who left got a match")
assert(a.cancel("stays") == match, "Cancelling after the match was made didn't say it is too late")
assert(a.refresh(stays) == match, "A too late cancel took the match away")
-- A match of which nobody comes leaves no plan behind.
reset()
a = server()
a.refresh(ticket("gone", { 1 }))
local gone = a.open()
a.cancel("gone")
assert(not a.start({ tickets = gone }, PLACE), "A match of nobody started")
assert(a.plan(`match-{guids}`) == nil, "A match of nobody left a plan")

-- Two servers that both think they lead never put a squad into two matches, in whatever order their calls run.
math.randomseed(7)
for _ = 1, 300 do
	reset()
	a, b = server(), server()
	local squads = {}
	for at = 1, 6 do
		squads[at] = ticket(`s{at}`, { at })
		a.refresh(squads[at])
	end
	local seen = { a.open(), b.open() }
	local first = guids
	stepping = true
	local running = {
		coroutine.create(function()
			a.start({ tickets = seen[1] }, PLACE)
		end),
		coroutine.create(function()
			b.start({ tickets = seen[2] }, PLACE)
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
		squads[at] = ticket(`s{at}`, { at })
		b.refresh(squads[at])
	end
	assert(a.takeLead("a"))
	local tickets = a.open()
	stepping = true
	local dying = coroutine.create(function()
		a.start({ tickets = tickets }, PLACE)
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
local unlucky = ticket("unlucky", { 1 })
a.refresh(unlucky)
local open = a.open()
loseAnswer = true
a.start({ tickets = open }, PLACE)
match = a.refresh(unlucky)
assert(match and planOf(a, match).unlucky, "A squad whose mark lost its answer isn't expected")

-- While the store fails, every call says so without an error, and the queue goes on afterwards.
reset()
a = server()
local patient = ticket("patient", { 1 })
a.refresh(patient)
down = true
local got, worked = a.refresh(patient)
assert(got == nil and not worked, "A failed refresh looked fine")
assert(a.cancel("patient") == nil and a.takeLead("a") == false, "A failed call claimed something")
assert(a.open() == nil and a.plan("match-1") == nil, "A failed read gave data")
local _, readable = a.plan("match-1")
assert(not readable, "A failed read looked like there was no such plan")
assert(a.start({ tickets = { patient } }, PLACE) == false, "A match started while nothing could be stored")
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
	{ id = "bad", users = {}, since = 1, avoid = {} },
	{ id = "bad", users = { 1, 2 }, since = 1, avoid = {} },
	{ id = "bad", users = { "1" }, since = 1, avoid = {} },
	{ id = "bad", users = { 1 }, since = "now", avoid = {} },
	{ id = "bad", users = { 1 }, since = -1, avoid = {} },
	{ id = "bad", users = { 1 }, since = 1, avoid = { string.rep("a", 100) } },
	{ id = "bad", users = { 1 }, since = 1, avoid = {}, match = 5 },
	{ id = "bad", users = { 1 }, since = 1, avoid = {}, match = "m" },
	{ id = "bad", users = { 1 }, since = 1, avoid = {}, match = "m", place = "100" },
	{ id = "bad", users = { 1 }, since = 1, avoid = {}, match = "m", place = 0.5 },
	{ id = "bad", users = { 1 }, since = 1, avoid = {}, seen = { "Glacier" } },
	{ id = "bad", users = { 1 }, since = 1, avoid = {}, seen = { { 5 } } },
	{ id = "bad", users = { 1 }, since = 1, avoid = {}, seen = { {}, {} } },
	{ id = "bad", users = { 1 }, since = 1, avoid = {}, seen = { { "1", "2", "3", "4", "5", "6", "7", "8" } } },
	{ id = "bad", users = { 1 }, since = 1 },
	{ id = "bad", users = { 1 }, since = 1, avoid = { 5 } },
	{ id = "bad", users = { 1 }, since = 1, avoid = { "a", "b", "c", "d", "e" } },
	{ id = "other", users = { 1 }, since = 1, avoid = {} },
}
for _, value in bad do
	raw:UpdateAsync("bad", function()
		return value, 1
	end, 15)
	assert(#a.open() == 0, `A broken ticket got through: {serde.encode("json", { value })}`)
end
local stored = services.MemoryStoreService:GetHashMap("Matches")
local person = { id = "p", users = { 1 }, since = 1, avoid = {} }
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

-- A match that started with room is open to late squads for 60 seconds, and a late squad gets into it.
local early = 0
local function started(store: any, count: number): string
	local list = {}
	for at = 1, count do
		early += 1
		list[at] = ticket(`early{early}`, { 100 + early })
		store.refresh(list[at])
	end
	assert(store.start({ tickets = list }, PLACE), "The match didn't start")
	return `match-{guids}`
end

local function roomIn(store: any, match: string): number
	for _, open in store.openMatches() do
		if open.id == match then
			return open.room
		end
	end
	return 0
end

reset()
a, b = server(), server()
local first = started(a, 2)
assert(roomIn(b, first) == 30, "A match of 2 doesn't have room for 30 more")
local latecomer = ticket("late", { 1 })
b.refresh(latecomer)
assert(b.join(latecomer, first), "A late squad didn't get into an open match")
assert(b.refresh(latecomer) == first, "A late squad's server doesn't learn of its match")
assert(#a.open() == 0, "A squad that got into a match is still waiting")
assert(roomIn(a, first) == 29, "A late squad didn't take a place")
now += 59
assert(roomIn(a, first) == 29, "A match closed before 60 seconds")
now += 1
assert(roomIn(a, first) == 0, "A match stayed open after 60 seconds, or a join gave it more time")
local tooLate = ticket("toolate", { 2 })
b.refresh(tooLate)
assert(not b.join(tooLate, first) and b.refresh(tooLate) == nil, "A squad got into a match that isn't open anymore")
b.keepOpen(first, 45)
assert(roomIn(a, first) == 0, "An expired match opened again")

-- Each level and bracket has its own open matches. This one has room for 12, which every level could read.
reset()
a = server()
started(a, 20)
assert(#server("Teams").openMatches() == 0, "A Solo match is open to Teams squads")
assert(#server("Solo", "Veteran").openMatches() == 0, "A Rookie match is open to another bracket")

-- Once the fight starts, the match stays open for exactly as long as its server says.
reset()
a = server()
first = started(a, 1)
now += 30
a.keepOpen(first, 45)
now += 20
local one = ticket("one", { 1 })
a.refresh(one)
assert(a.join(one, first), "A match closed while its server kept it open")
now += 24
assert(roomIn(a, first) == 30, "A match closed before the 45 seconds of fighting were over")
now += 1
assert(roomIn(a, first) == 0, "A match stayed open after the 45 seconds of fighting")

-- A closed match takes nobody, and nothing opens it again, also when it closes while a squad gets in or it is kept open.
for _, during in { false, true } do
	reset()
	a, b = server(), server()
	first = started(a, 1)
	one = ticket("one", { 1 })
	a.refresh(one)
	if during then
		between = function()
			b.close(first)
		end
		a.keepOpen(first, 45)
		assert(roomIn(a, first) == 0, "Keeping a match open brought it back while it closed")
		first = started(a, 2)
		between = function()
			b.close(first)
		end
		assert(not a.join(one, first), "A squad got into a match that closed just before")
	else
		b.close(first)
	end
	assert(roomIn(a, first) == 0, "A closed match is still open")
	a.keepOpen(first, 45)
	assert(roomIn(a, first) == 0, "Keeping a closed match open brought it back")
	assert(not a.join(one, first) and a.refresh(one) == nil, "A squad got into a closed match")
	assert(roomIn(a, first) == 0, "A closed match opened again")
end

-- A full match isn't open, whether it started full or filled up, and two leaders can't take more places than it has.
reset()
a = server("Teams")
local function trio(at: number): MatchMaker.Ticket
	local squad = ticket(`trio{at}`, { at * 3, at * 3 + 1, at * 3 + 2 })
	a.refresh(squad)
	return squad
end
local squads = {}
for at = 1, 10 do
	squads[at] = trio(at)
end
squads[11] = ticket("pair", { 101, 102 })
a.refresh(squads[11])
a.start({ tickets = squads }, PLACE)
assert(#a.openMatches() == 0, "A full match is open")
a.keepOpen(`match-{guids}`, 45)
assert(#a.openMatches() == 0, "A full match opened")
a.start(
	{ tickets = { trio(11), trio(12), trio(13), trio(14), trio(15), trio(16), trio(17), trio(18), trio(19) } },
	PLACE
)
first = `match-{guids}`
assert(roomIn(a, first) == 5, "A match of 9 squads of three has room for 5 mechs")
b = server("Teams")
local rivals = { trio(20), trio(21) }
local second = false
between = function()
	second = b.join(rivals[2], first)
end
local firstIn = a.join(rivals[1], first)
assert(second and not firstIn, "Two leaders took more places than there were")
assert(a.refresh(rivals[1]) == nil, "A squad without a place was given the match")
assert(roomIn(a, first) == 2)
local last = ticket("last", { 201, 202 })
a.refresh(last)
assert(a.join(last, first), "Two didn't get the last two places")
a.keepOpen(first, 45)
assert(roomIn(a, first) == 0, "A match that filled up opened again")

-- A squad that left the queue, or has another match, isn't given this one.
reset()
a = server()
first = started(a, 1)
local left = ticket("left", { 1 })
a.refresh(left)
a.cancel("left")
assert(not a.join(left, first) and a.refresh(left) == nil, "A squad that left got into a match")
local busy = ticket("busy", { 2 })
a.refresh(busy)
local other = started(a, 1)
assert(a.join(busy, other), "The squad didn't get into the open match")
assert(not a.join(busy, first) and a.refresh(busy) == other, "A squad was moved to a second match")

-- A squad that cancelled before the match was made leaves its place to somebody else.
reset()
a = server()
local here, away = ticket("here", { 1 }), ticket("away", { 2 })
a.refresh(here)
a.refresh(away)
local seenBoth = a.open()
a.cancel("away")
a.start({ tickets = seenBoth }, PLACE)
assert(roomIn(a, `match-{guids}`) == 31, "The place of a squad that never came isn't open")

-- A match of which nobody comes is never open, and one that only may have started is.
reset()
a = server()
a.refresh(ticket("gone", { 1 }))
local nobody = a.open()
a.cancel("gone")
a.start({ tickets = nobody }, PLACE)
assert(#a.openMatches() == 0, "A match of nobody is open")
a.refresh(ticket("unsure", { 2 }))
local unsure = a.open()
loseAnswer = true
a.start({ tickets = unsure }, PLACE)
assert(roomIn(a, `match-{guids}`) == 31, "A match that may have started isn't open")

-- Failing to list a match doesn't stop it, and a failed call claims nothing.
reset()
a = server()
broken = "Open/"
one = ticket("one", { 1 })
a.refresh(one)
assert(a.start({ tickets = { one } }, PLACE), "A match didn't start because it couldn't be listed")
assert(a.refresh(one), "The squad didn't get its match")
assert(a.openMatches() == nil, "A failed read gave open matches")
local two = ticket("two", { 2 })
a.refresh(two)
assert(not a.join(two, "match-1"), "A failed join claimed a match")
a.keepOpen("match-1", 45)
a.close("match-1")

-- A squad whose server can't reach the queue for a while after it was matched still learns of that match, and doesn't
-- go back into the queue, since the match takes late players for 90 seconds.
reset()
a = server()
one = ticket("one", { 1 })
a.refresh(one)
a.start({ tickets = a.open() }, PLACE)
now += 60
assert(a.refresh(one) == `match-{guids}` and #a.open() == 0, "A matched squad was queued again")

-- Only real listings are read.
reset()
a = server()
local listed = services.MemoryStoreService:GetSortedMap("Open/Solo/Rookie")
for _, value in
	{
		"text",
		{},
		{ room = "1", till = now + 60 },
		{ room = 1.5, till = now + 60 },
		{ room = -1, till = now + 60 },
		{ room = 33, till = now + 60 },
		{ room = 0, till = now + 60 },
		{ room = 1 },
	} :: { any }
do
	listed:SetAsync("bad", value, 60, now + 60)
	assert(#a.openMatches() == 0, `A broken listing got through: {serde.encode("json", { value })}`)
end
listed:SetAsync(string.rep("a", 100), { room = 1, till = now + 60 }, 60, now + 60)
assert(#a.openMatches() == 0, "A listing with a too long id got through")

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
				player.ticket = ticket(`t{presses}`, { player.user })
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
		{ name = "5 servers, 100 players, back 3 minutes after a match starts", servers = 5, each = 20, back = 180 },
		{ name = "5 servers, 100 players, all of them queued all the time", servers = 5, each = 20, back = 0 },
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

-- A player's server boosts wait 10 minutes for the server they move to, and reading them doesn't use them up.
reset()
a, b = server(), server("Teams")
a.leaveNote(5, { Scrap = now + 900, XP = now - 1 })
local note = b.takeNote(5)
assert(note and note.Scrap == now + 900, "The boost didn't reach the next server")
assert(note.XP == nil, "A boost that ran out was handed on")
assert(b.takeNote(5), "A second look found nothing")
assert(b.takeNote(6) == nil, "Another player got the boost")
now += 601
assert(b.takeNote(5) == nil, "The note stayed after 10 minutes")
-- Only known boosts that could be real come through.
a.leaveNote(7, { Gold = now + 60, Scrap = now + 10 * 24 * 60 * 60 })
assert(b.takeNote(7) == nil, "A boost that can't be real got through")
down = true
a.leaveNote(5, { Scrap = now + 900 })
assert(b.takeNote(5) == nil, "A failed call gave a boost")
down = false
-- Somebody paid for a boost, so calls that fail for a moment don't lose it.
down, upAt = true, now + 2
a.leaveNote(8, { Scrap = now + 900 })
down, upAt = true, now + 2
assert(b.takeNote(8), "A boost got lost because a call failed for 2 seconds")

-- Everyone learns in which Roblox place their match runs: those it was made for, those who come late, and whoever finds
-- out when they want to leave.
reset()
a, b = server(), server()
do
	local first, late, leaving = ticket("first", { 1 }), ticket("late", { 2 }), ticket("leaving", { 3 })
	a.refresh(first)
	b.refresh(leaving)
	a.start({ tickets = a.open() }, 126952188173766)
	local id, _, place = a.refresh(first)
	assert(id and place == 126952188173766, "They don't know where their match runs")
	local again, where = b.cancel("leaving")
	assert(again == id and where == 126952188173766, "Someone who left too late doesn't know where their match runs")
	a.keepOpen(id, 45)
	b.refresh(late)
	assert(b.join(late, id))
	local joined, _, there = b.refresh(late)
	assert(joined == id and there == 126952188173766, "A late player doesn't know where the match runs")
end

-- The last 7 maps of a player are remembered for a day, on whichever server they are.
reset()
a, b = server(), server()
assert(#a.seen(1) == 0)
for _, map in { "A", "B", "C", "D", "E", "F", "G", "H" } do
	a.saw(1, map)
end
assert(table.concat(b.seen(1)) == "BCDEFGH", `It remembers {table.concat(b.seen(1))}`)
assert(#b.seen(2) == 0, "Two players share their maps")
now += 23 * 60 * 60
assert(#b.seen(1) == 7)
now += 2 * 60 * 60
assert(#b.seen(1) == 0, "The maps are remembered for longer than a day")
-- Without an answer, or with nonsense, it just knows none.
a.saw(1, "A")
down = true
a.saw(1, "B")
assert(#a.seen(1) == 0)
down = false
assert(table.concat(a.seen(1)) == "A")
services.MemoryStoreService:GetHashMap("Maps"):SetAsync("1", { 5, "A" }, 60)
assert(#a.seen(1) == 0)
a.saw(1, "B")
assert(table.concat(a.seen(1)) == "B")

print("ticketStore: ok")
