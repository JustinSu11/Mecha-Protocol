--!strict
-- The queue that all hangar servers share, in Roblox's memory stores. Nothing else talks to MemoryStoreService.
-- Every call can fail, and what comes back is checked like a save before it is used.
local HttpService = game:GetService("HttpService")
local MemoryStoreService = game:GetService("MemoryStoreService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local GameConfig = require(ReplicatedStorage.Shared.GameConfig)
local ServerBoost = require(ReplicatedStorage.Shared.ServerBoost)
local MatchMaker = require(script.Parent.MatchMaker)

local TicketStore = {}

export type Ticket = MatchMaker.Ticket
-- What a match's server is told: who is coming, and from which queue.
export type Plan = { level: string, bracket: string, tickets: { Ticket } }

-- A ticket whose server stops refreshing it is gone after this many seconds, so a crashed server holds nobody.
local TICKET_LIFE = 15
-- A match's mark stays as long as the match takes late players, so a server that couldn't reach the queue for a while
-- still learns of it, instead of queueing the squad a second time.
local MARK_LIFE = 90
-- A new match is listed as open this long, until its own server says when the fight started.
local OPEN_LIFE = 60
-- How long a listing is stored. Its own end time is what closes it, since a write can't keep the time an item had left.
local LISTING_LIFE = 120
-- A leader that stops renewing is replaced after this many seconds.
local LEAD_LIFE = 6
local PLAN_LIFE = 600
-- A note only has to last the way to the next server.
local NOTE_LIFE = 600
-- Somebody paid for these boosts, so one failed call must not lose them.
local NOTE_TRIES, NOTE_AGAIN_AFTER = 3, 1
-- How many of their last maps the game remembers for each player, so that someone who plays alone gets all 8 before one
-- comes back, and for how long after their last match.
local MAPS_KEPT, MAPS_LIFE = 7, 24 * 60 * 60
-- Buying a boost again adds to it, but a day of it left can't be real.
local MOST_AHEAD = 24 * 60 * 60
local MOST_READ = 100
local LONGEST_ID = 64
-- The sort key of tickets that have a match or were cancelled. It is far above any time, so reading the waiting ones
-- never returns them, and they cost no request units.
local SPENT = 1e12

local level, bracket = "", ""

-- The bracket of a server without one, where everyone of the level is in one queue.
TicketStore.EVERYONE = "Any"

-- Call once before anything else but `plan` and `finish`: which queue this hangar server is in, or a match's server
-- was filled from.
function TicketStore.setup(ownLevel: string, ownBracket: string)
	assert(GameConfig.Levels[ownLevel], "No such level")
	level, bracket = ownLevel, ownBracket
end

function TicketStore.newId(): string
	return HttpService:GenerateGUID(false)
end

-- The queue of a mode, or else of this server's own one.
local function queue(of: string?): MemoryStoreSortedMap
	assert(level ~= "", "TicketStore.setup wasn't called")
	return MemoryStoreService:GetSortedMap(`Fight/{of or level}/{bracket}`)
end

-- The matches that already started and still take squads. The sort key is when a listing ends, and 0 once it is full or
-- closed, so reading the open ones costs nothing for the others.
local function listings(of: string?): MemoryStoreSortedMap
	assert(level ~= "", "TicketStore.setup wasn't called")
	return MemoryStoreService:GetSortedMap(`Open/{of or level}/{bracket}`)
end

local function plans(): MemoryStoreHashMap
	return MemoryStoreService:GetHashMap("Matches")
end

local function isId(value: unknown): boolean
	return type(value) == "string" and #value > 0 and #value <= LONGEST_ID
end

-- Whether this can be the id of a match. What a player's device sends can be anything.
function TicketStore.isId(value: unknown): boolean
	return isId(value)
end

local function isCount(value: unknown): boolean
	return type(value) == "number" and value >= 0 and value < SPENT and value % 1 == 0
end

-- Roblox's own ids have 15 digits by now, more than any count here.
local function isPlace(value: unknown): boolean
	return type(value) == "number" and value > 0 and value <= 2 ^ 53 and value % 1 == 0
end

-- The last maps of one player, or nothing if this isn't such a list.
local function readMaps(raw: unknown): { string }?
	if type(raw) ~= "table" then
		return nil
	end
	local maps: { string } = {}
	for _, map in raw :: { unknown } do
		if #maps >= MAPS_KEPT or not isId(map) then
			return nil
		end
		table.insert(maps, map :: string)
	end
	return maps
end

local function readTicket(raw: unknown, of: string?): Ticket?
	local own = of or level
	local squadSize = GameConfig.Levels[own].squadSize
	if type(raw) ~= "table" then
		return nil
	end
	local data = raw :: { [string]: unknown }
	local id, users, since, avoid, match, place = data.id, data.users, data.since, data.avoid, data.match, data.place
	if not isId(id) or not isCount(since) or (match ~= nil and not (isId(match) and isPlace(place))) then
		return nil
	end
	if type(users) ~= "table" or type(avoid) ~= "table" then
		return nil
	end
	local matches: { string } = {}
	for _, one in avoid :: { unknown } do
		-- One for each of them, and the one whose server they wait on.
		if #matches > squadSize or not isId(one) then
			return nil
		end
		table.insert(matches, one :: string)
	end
	local list: { number } = {}
	for _, user in users :: { unknown } do
		if #list >= squadSize or not isCount(user) then
			return nil
		end
		table.insert(list, user :: number)
	end
	if #list == 0 then
		return nil
	end
	local seen: { { string } } = {}
	if type(data.seen) == "table" then
		for _, one in data.seen :: { unknown } do
			local maps = readMaps(one)
			if #seen >= squadSize or not maps then
				return nil
			end
			table.insert(seen, maps)
		end
	end
	return {
		id = id :: string,
		users = list,
		since = since :: number,
		level = own,
		avoid = matches,
		seen = seen,
		match = match :: string?,
		place = place :: number?,
	}
end

-- The room in mechs of a listing, its end time and the Roblox place of its match.
local function readListing(raw: unknown): (number?, number, number)
	if type(raw) ~= "table" then
		return nil, 0, 0
	end
	local data = raw :: { [string]: unknown }
	local room, till, place = data.room, data.till, data.place
	if not isCount(room) or (room :: number) > MatchMaker.MOST then
		return nil, 0, 0
	elseif not isCount(till) or not isPlace(place) then
		return nil, 0, 0
	end
	return room :: number, till :: number, place :: number
end

local function listing(room: number, till: number, place: number): ({ [string]: number }, number)
	return { room = room, till = till, place = place }, if room > 0 then till else 0
end

-- Writes the match into the ticket, unless it was cancelled, expired or has another one. Returns the ticket if it
-- surely has the match now, and whether the call worked.
local function mark(ticket: Ticket, match: string, place: number): (Ticket?, boolean)
	local taken: Ticket? = nil
	local ok = pcall(function()
		queue(ticket.level):UpdateAsync(ticket.id, function(raw: unknown): (any, any)
			taken = nil
			local stored = readTicket(raw, ticket.level)
			if not stored or (stored.match and stored.match ~= match) then
				return nil
			end
			stored.match, stored.place = match, place
			taken = stored
			return stored, SPENT
		end, MARK_LIFE)
	end)
	return if ok then taken else nil, ok
end

-- Puts the squad in the queue, or keeps it there. Returns the match it has by now, whether the call worked, and the
-- match's Roblox place. A cancelled ticket stays cancelled, so a squad that queues again needs a new id.
function TicketStore.refresh(ticket: Ticket): (string?, boolean, number?)
	local match: string?, place: number? = nil, nil
	local ok = pcall(function()
		queue(ticket.level):UpdateAsync(ticket.id, function(raw: unknown): (any, any)
			-- Roblox runs this again when another server wrote first, so nothing may stay from the earlier try.
			match, place = nil, nil
			if type(raw) == "table" and (raw :: { [string]: unknown }).cancelled then
				return nil
			end
			local stored = readTicket(raw, ticket.level)
			if stored and stored.match then
				match, place = stored.match, stored.place
				return nil
			end
			return ticket, ticket.since
		end, TICKET_LIFE)
	end)
	if not ok then
		return nil, false, nil
	end
	return match, true, place
end

-- Takes the ticket out of the queue. Returns its match and that one's place instead if it has one by now, so it is too
-- late to leave. It stays behind marked as cancelled until it expires, so a refresh that was already on its way can't
-- bring it back.
function TicketStore.cancel(id: string, of: string?): (string?, number?)
	local match: string?, place: number? = nil, nil
	local ok = pcall(function()
		queue(of):UpdateAsync(id, function(raw: unknown): (any, any)
			match, place = nil, nil
			local stored = readTicket(raw, of)
			if stored and stored.match then
				match, place = stored.match, stored.place
				return nil
			end
			return { cancelled = true }, SPENT
		end, TICKET_LIFE)
	end)
	if not ok then
		return nil, nil
	end
	return match, place
end

-- Whether this server makes the matches of a mode's queue for now. Call again within a few seconds to keep the job.
function TicketStore.takeLead(server: string, of: string?): boolean
	local taken = false
	local ok = pcall(function()
		MemoryStoreService:GetHashMap("Lead"):UpdateAsync(`{of or level}/{bracket}`, function(holder: unknown): any
			taken = type(holder) ~= "string" or holder == server
			return if taken then server else nil
		end, LEAD_LIFE)
	end)
	return ok and taken
end

-- The oldest squads that wait, or nothing if they couldn't be read.
function TicketStore.open(of: string?): { Ticket }?
	local ok, items = pcall(function()
		return queue(of):GetRangeAsync(Enum.SortDirection.Ascending, MOST_READ, nil, { sortKey = SPENT })
	end)
	if not ok then
		return nil
	end
	local tickets: { Ticket } = {}
	for _, item in items :: { { key: string, value: unknown } } do
		local ticket = readTicket(item.value, of)
		if ticket and ticket.id == item.key and not ticket.match then
			table.insert(tickets, ticket)
		end
	end
	return tickets
end

-- Gives these squads their match, which runs in this Roblox place. Returns whether any of them surely got it.
-- The plan is written before any ticket is marked, so whoever sees their mark finds it, also if this server dies halfway.
-- The match's server must therefore not count on everyone in it to come.
function TicketStore.start(match: MatchMaker.Match, place: number): boolean
	local id = TicketStore.newId()
	-- All of them wait for the same mode.
	local of = match.tickets[1].level or level
	local function write(tickets: { Ticket }): boolean
		return (
			pcall(function()
				plans():SetAsync(id, { level = of, bracket = bracket, tickets = tickets }, PLAN_LIFE)
			end)
		)
	end
	if not write(match.tickets) then
		return false
	end
	local coming: { Ticket } = {}
	local marked = false
	for _, ticket in match.tickets do
		local taken, ok = mark(ticket, id, place)
		if not ok then
			-- The mark may be stored with only the answer lost. Expecting someone who never comes does less harm than
			-- turning away someone who does.
			table.insert(coming, ticket)
		elseif taken then
			table.insert(coming, taken)
			marked = true
		end
	end
	if #coming == 0 then
		TicketStore.finish(id)
	else
		write(coming)
		local room = MatchMaker.MOST - MatchMaker.mechs(coming)
		if room > 0 then
			-- Without the listing the match only gets no late players.
			pcall(function()
				local value, sortKey = listing(room, os.time() + OPEN_LIFE, place)
				listings(of):SetAsync(id, value, LISTING_LIFE, sortKey)
			end)
		end
	end
	return marked
end

-- The matches of a mode that still take squads, or nothing if they couldn't be read.
function TicketStore.openMatches(of: string?): { MatchMaker.Open }?
	local ok, items = pcall(function()
		return listings(of):GetRangeAsync(Enum.SortDirection.Ascending, MOST_READ, { sortKey = os.time() })
	end)
	if not ok then
		return nil
	end
	local open: { MatchMaker.Open } = {}
	for _, item in items :: { { key: string, value: unknown } } do
		local room = readListing(item.value)
		if isId(item.key) and room and room > 0 then
			table.insert(open, { id = item.key, room = room })
		end
	end
	return open
end

-- Takes the places in an open match for this squad. Returns whether the squad surely has that match now. A place taken
-- for a squad that left meanwhile stays empty, which only means a bot stays.
function TicketStore.join(ticket: Ticket, id: string): boolean
	local placed: number? = nil
	local ok = pcall(function()
		listings(ticket.level):UpdateAsync(id, function(raw: unknown): (any, any)
			placed = nil
			local room, till, place = readListing(raw)
			if not room or room < #ticket.users or till <= os.time() then
				return nil
			end
			placed = place
			return listing(room - #ticket.users, till, place)
		end, LISTING_LIFE)
	end)
	if not ok or not placed then
		return false
	end
	return mark(ticket, id, placed) ~= nil
end

-- For the match's own server when the fight starts: the match stays open this many more seconds.
function TicketStore.keepOpen(id: string, seconds: number)
	pcall(function()
		listings():UpdateAsync(id, function(raw: unknown): (any, any)
			local room, till, place = readListing(raw)
			if not room or room == 0 or till <= os.time() then
				return nil
			end
			return listing(room, os.time() + seconds, place)
		end, LISTING_LIFE)
	end)
end

-- The match takes nobody anymore. It is written as closed rather than removed: Roblox says that an update is run again
-- when another server wrote meanwhile, but not that it is after a removal.
function TicketStore.close(id: string)
	pcall(function()
		local value, sortKey = listing(0, 0, 0)
		listings():SetAsync(id, value, LISTING_LIFE, sortKey)
	end)
end

local function readPlan(raw: unknown): Plan?
	if type(raw) ~= "table" then
		return nil
	end
	local data = raw :: { [string]: unknown }
	local of, within, list = data.level, data.bracket, data.tickets
	if type(of) ~= "string" or not GameConfig.Levels[of] or not isId(within) or type(list) ~= "table" then
		return nil
	end
	local tickets: { Ticket } = {}
	for _, entry in list :: { unknown } do
		local ticket = readTicket(entry, of)
		if not ticket or MatchMaker.mechs(tickets) + #ticket.users > MatchMaker.MOST then
			return nil
		end
		table.insert(tickets, ticket)
	end
	return { level = of, bracket = within :: string, tickets = tickets }
end

-- Who is coming to this match, or nothing if there is no such plan. The second value is false if it couldn't be read, so
-- the caller can try again instead of taking it that there is none.
function TicketStore.plan(id: string): (Plan?, boolean)
	local ok, raw = pcall(function(): unknown
		return plans():GetAsync(id)
	end)
	if not ok then
		return nil, false
	end
	return readPlan(raw), true
end

local function notes(): MemoryStoreHashMap
	return MemoryStoreService:GetHashMap("Notes")
end

local function tryNote(run: () -> unknown): (boolean, unknown)
	for _ = 2, NOTE_TRIES do
		local ok, result = pcall(run)
		if ok then
			return true, result
		end
		task.wait(NOTE_AGAIN_AFTER)
	end
	return pcall(run)
end

-- Leaves when a player's server boosts end for the server they move to. Teleport data can be faked, so it can't go there.
function TicketStore.leaveNote(userId: number, boosts: { [string]: number })
	local ok, problem = tryNote(function(): unknown
		notes():SetAsync(tostring(userId), boosts, NOTE_LIFE)
		return nil
	end)
	if not ok then
		warn(`Leaving the boosts of {userId} failed: {problem}`)
	end
end

-- The boosts left for this player that are still on, or nothing. It only reads, so a second look still finds them.
function TicketStore.takeNote(userId: number): { [string]: number }?
	local ok, raw = tryNote(function(): unknown
		return notes():GetAsync(tostring(userId))
	end)
	if not ok then
		warn(`Reading the boosts of {userId} failed: {raw}`)
		return nil
	end
	if type(raw) ~= "table" then
		return nil
	end
	local data = raw :: { [string]: unknown }
	local now = os.time()
	local boosts: { [string]: number } = {}
	for _, kind in ServerBoost.KINDS do
		local at = data[kind]
		if type(at) == "number" and at > now and at <= now + MOST_AHEAD then
			boosts[kind] = at
		end
	end
	return if next(boosts) then boosts else nil
end

local function histories(): MemoryStoreHashMap
	return MemoryStoreService:GetHashMap("Maps")
end

-- The maps this player was on, the latest one last. Not knowing them only means that one can come back early.
function TicketStore.seen(userId: number): { string }
	local ok, raw = pcall(function(): unknown
		return histories():GetAsync(tostring(userId))
	end)
	return if ok then readMaps(raw) or {} else {}
end

-- Remembers that this player is on `map` now.
function TicketStore.saw(userId: number, map: string)
	pcall(function()
		histories():UpdateAsync(tostring(userId), function(raw: unknown): any
			local maps = readMaps(raw) or {}
			table.insert(maps, map)
			if #maps > MAPS_KEPT then
				table.remove(maps, 1)
			end
			return maps
		end, MAPS_LIFE)
	end)
end

function TicketStore.finish(id: string)
	pcall(function()
		plans():RemoveAsync(id)
	end)
end

return TicketStore
