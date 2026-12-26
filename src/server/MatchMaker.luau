--!strict
-- Which queued squads of all hangar servers go into a match together. Justin decided on 2026-12-24 that every match gets
-- its own server, filled from all of them. No Roblox objects, so Lune can test it.
local MatchMaker = {}

-- One queued squad. `since` is os.time() of the press on FIGHT and `avoid` are the matches they come from. `seen` has the
-- last maps of each of them, the latest one last. `match` and its Roblox place are set once they have one.
export type Ticket = {
	id: string,
	users: { number },
	since: number,
	avoid: { string },
	seen: { { string } }?,
	match: string?,
	place: number?,
}
export type Match = { tickets: { Ticket } }
-- A match that already started and still takes squads. `room` is how many.
export type Open = { id: string, room: number }

-- The most mechs in a match.
MatchMaker.MOST = 32
-- A match that isn't full starts once its oldest squad has waited this many seconds. Bots fill the rest.
MatchMaker.PATIENCE = 20

-- The squads without a match, in the order they pressed FIGHT.
local function inOrder(tickets: { Ticket }): { Ticket }
	local waiting: { Ticket } = {}
	for _, ticket in tickets do
		if not ticket.match then
			table.insert(waiting, ticket)
		end
	end
	table.sort(waiting, function(a: Ticket, b: Ticket)
		if a.since ~= b.since then
			return a.since < b.since
		end
		return a.id < b.id
	end)
	return waiting
end

-- Puts waiting squads into matches that already started, the fullest first. Call before `make`, which gets the rest. A
-- squad never gets back into a match it was already in.
function MatchMaker.fill(tickets: { Ticket }, open: { Open }): ({ { ticket: Ticket, match: string } }, { Ticket })
	-- The one with the least room has the most players.
	local fullest = table.clone(open)
	table.sort(fullest, function(a: Open, b: Open)
		if a.room ~= b.room then
			return a.room < b.room
		end
		return a.id < b.id
	end)
	local waiting = inOrder(tickets)
	local placed: { { ticket: Ticket, match: string } } = {}
	for _, match in fullest do
		local room = match.room
		local left: { Ticket } = {}
		for _, ticket in waiting do
			if room > 0 and not table.find(ticket.avoid, match.id) then
				room -= 1
				table.insert(placed, { ticket = ticket, match = match.id })
			else
				table.insert(left, ticket)
			end
		end
		waiting = left
	end
	return placed, waiting
end

-- The matches to start now. A squad is never split, and one without a match here stays for the next one.
function MatchMaker.make(tickets: { Ticket }, now: number, squadSize: number): { Match }
	local waiting = inOrder(tickets)
	-- Counted in squads, so there is room for each of them to be full.
	local room = MatchMaker.MOST // squadSize
	local matches: { Match } = {}
	for first = 1, #waiting, room do
		local squads = table.move(waiting, first, math.min(first + room - 1, #waiting), 1, {})
		if #squads == room or now - squads[1].since >= MatchMaker.PATIENCE then
			table.insert(matches, { tickets = squads })
		end
	end
	return matches
end

return MatchMaker
