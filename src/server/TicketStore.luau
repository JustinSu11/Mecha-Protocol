--!strict
-- The queue that all hangar servers share, in Roblox's memory stores. Nothing else talks to MemoryStoreService.
-- Every call can fail, and what comes back is checked like a save before it is used.
local HttpService = game:GetService("HttpService")
local MemoryStoreService = game:GetService("MemoryStoreService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local GameConfig = require(ReplicatedStorage.Shared.GameConfig)
local MatchMaker = require(script.Parent.MatchMaker)

local TicketStore = {}

export type Ticket = MatchMaker.Ticket
-- What a match's server is told: who is coming, and from which queue.
export type Plan = { level: string, bracket: string, tickets: { Ticket } }

-- A ticket whose server stops refreshing it is gone after this many seconds, so a crashed server holds nobody.
local TICKET_LIFE = 15
-- A leader that stops renewing is replaced after this many seconds.
local LEAD_LIFE = 6
local PLAN_LIFE = 600
local MOST_READ = 100
local LONGEST_ID = 64
-- The sort key of tickets that have a match or were cancelled. It is far above any time, so reading the waiting ones
-- never returns them, and they cost no request units.
local SPENT = 1e12

local level, bracket = "", ""

-- Call once before anything else but `plan` and `finish`: which queue this hangar server is in.
function TicketStore.setup(ownLevel: string, ownBracket: string)
	assert(GameConfig.Levels[ownLevel], "No such level")
	level, bracket = ownLevel, ownBracket
end

local function queue(): MemoryStoreSortedMap
	assert(level ~= "", "TicketStore.setup wasn't called")
	return MemoryStoreService:GetSortedMap(`Fight/{level}/{bracket}`)
end

local function plans(): MemoryStoreHashMap
	return MemoryStoreService:GetHashMap("Matches")
end

local function isId(value: unknown): boolean
	return type(value) == "string" and #value > 0 and #value <= LONGEST_ID
end

local function isCount(value: unknown): boolean
	return type(value) == "number" and value >= 0 and value < SPENT and value % 1 == 0
end

local function readTicket(raw: unknown, squadSize: number): Ticket?
	if type(raw) ~= "table" then
		return nil
	end
	local data = raw :: { [string]: unknown }
	local id, users, since, server, match = data.id, data.users, data.since, data.server, data.match
	if not isId(id) or not isId(server) or not isCount(since) or (match ~= nil and not isId(match)) then
		return nil
	end
	if type(users) ~= "table" then
		return nil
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
	return {
		id = id :: string,
		users = list,
		since = since :: number,
		server = server :: string,
		match = match :: string?,
	}
end

local function squadSize(): number
	return GameConfig.Levels[level].squadSize
end

-- Puts the squad in the queue, or keeps it there. Returns the match it has by now, and whether the call worked. A
-- cancelled ticket stays cancelled, so a squad that queues again needs a new id.
function TicketStore.refresh(ticket: Ticket): (string?, boolean)
	local match: string? = nil
	local ok = pcall(function()
		queue():UpdateAsync(ticket.id, function(raw: unknown): (any, any)
			-- Roblox runs this again when another server wrote first, so nothing may stay from the earlier try.
			match = nil
			if type(raw) == "table" and (raw :: { [string]: unknown }).cancelled then
				return nil
			end
			local stored = readTicket(raw, squadSize())
			if stored and stored.match then
				match = stored.match
				return nil
			end
			return ticket, ticket.since
		end, TICKET_LIFE)
	end)
	return if ok then match else nil, ok
end

-- Takes the ticket out of the queue. Returns its match instead if it has one by now, so it is too late to leave. It
-- stays behind marked as cancelled until it expires, so a refresh that was already on its way can't bring it back.
function TicketStore.cancel(id: string): string?
	local match: string? = nil
	local ok = pcall(function()
		queue():UpdateAsync(id, function(raw: unknown): (any, any)
			match = nil
			local stored = readTicket(raw, squadSize())
			if stored and stored.match then
				match = stored.match
				return nil
			end
			return { cancelled = true }, SPENT
		end, TICKET_LIFE)
	end)
	return if ok then match else nil
end

-- Whether this server makes the matches of its queue for now. Call again within a few seconds to keep the job.
function TicketStore.takeLead(server: string): boolean
	local taken = false
	local ok = pcall(function()
		MemoryStoreService:GetHashMap("Lead"):UpdateAsync(`{level}/{bracket}`, function(holder: unknown): any
			taken = type(holder) ~= "string" or holder == server
			return if taken then server else nil
		end, LEAD_LIFE)
	end)
	return ok and taken
end

-- The oldest squads that wait, or nothing if they couldn't be read.
function TicketStore.open(): { Ticket }?
	local ok, items = pcall(function()
		return queue():GetRangeAsync(Enum.SortDirection.Ascending, MOST_READ, nil, { sortKey = SPENT })
	end)
	if not ok then
		return nil
	end
	local tickets: { Ticket } = {}
	for _, item in items :: { { key: string, value: unknown } } do
		local ticket = readTicket(item.value, squadSize())
		if ticket and ticket.id == item.key and not ticket.match then
			table.insert(tickets, ticket)
		end
	end
	return tickets
end

-- Gives these squads their match. Returns whether any of them surely got it.
-- The plan is written before any ticket is marked, so whoever sees their mark finds it, also if this server dies halfway.
-- The match's server must therefore not count on everyone in it to come.
function TicketStore.start(match: MatchMaker.Match): boolean
	local id = HttpService:GenerateGUID(false)
	local function write(tickets: { Ticket }): boolean
		return (
			pcall(function()
				plans():SetAsync(id, { level = level, bracket = bracket, tickets = tickets }, PLAN_LIFE)
			end)
		)
	end
	if not write(match.tickets) then
		return false
	end
	local coming: { Ticket } = {}
	local marked = false
	for _, ticket in match.tickets do
		local taken: Ticket? = nil
		local ok = pcall(function()
			queue():UpdateAsync(ticket.id, function(raw: unknown): (any, any)
				taken = nil
				local stored = readTicket(raw, squadSize())
				if not stored or (stored.match and stored.match ~= id) then
					return nil
				end
				stored.match = id
				taken = stored
				return stored, SPENT
			end, TICKET_LIFE)
		end)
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
	end
	return marked
end

-- Who is coming to this match, or nothing if there is no such plan or it couldn't be read.
function TicketStore.plan(id: string): Plan?
	local ok, raw = pcall(function(): unknown
		return plans():GetAsync(id)
	end)
	if not ok or type(raw) ~= "table" then
		return nil
	end
	local data = raw :: { [string]: unknown }
	local of, within, list = data.level, data.bracket, data.tickets
	if type(of) ~= "string" or not GameConfig.Levels[of] or not isId(within) or type(list) ~= "table" then
		return nil
	end
	local size = GameConfig.Levels[of].squadSize
	local tickets: { Ticket } = {}
	for _, entry in list :: { unknown } do
		local ticket = readTicket(entry, size)
		if not ticket or #tickets >= MatchMaker.MOST // size then
			return nil
		end
		table.insert(tickets, ticket)
	end
	return { level = of, bracket = within :: string, tickets = tickets }
end

function TicketStore.finish(id: string)
	pcall(function()
		plans():RemoveAsync(id)
	end)
end

return TicketStore
