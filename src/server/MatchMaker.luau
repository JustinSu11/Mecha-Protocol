--!strict
-- Which queued squads of all hangar servers go into a match together. Justin decided on 2026-12-24 that every match gets
-- its own server, filled from all of them. No Roblox objects, so Lune can test it.
local MatchMaker = {}

-- One queued squad. `since` is os.time() of the press on FIGHT, `server` is the hangar server they wait on, and `match`
-- is set once they have one.
export type Ticket = { id: string, users: { number }, since: number, server: string, match: string? }
export type Match = { tickets: { Ticket } }

-- The most mechs in a match.
MatchMaker.MOST = 32
-- A match that isn't full starts once its oldest squad has waited this many seconds. Bots fill the rest.
local PATIENCE = 20

-- The matches to start now. A squad is never split, and one without a match here stays for the next one.
function MatchMaker.make(tickets: { Ticket }, now: number, squadSize: number): { Match }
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
	-- Counted in squads, so there is room for each of them to be full.
	local room = MatchMaker.MOST // squadSize
	local matches: { Match } = {}
	for first = 1, #waiting, room do
		local squads = table.move(waiting, first, math.min(first + room - 1, #waiting), 1, {})
		if #squads == room or now - squads[1].since >= PATIENCE then
			table.insert(matches, { tickets = squads })
		end
	end
	return matches
end

return MatchMaker
