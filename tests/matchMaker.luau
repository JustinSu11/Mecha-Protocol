-- Squads of all hangar servers go into matches: 32 mechs at most, no squad split, and nobody waits longer than 20
-- seconds. The numbers are from the request of 2026-12-24.
local MatchMaker = require("../src/server/MatchMaker")

local function squads(count: number, size: number, since: number, prefix: string): { MatchMaker.Ticket }
	local list = {}
	for at = 1, count do
		local users = {}
		for one = 1, size do
			table.insert(users, at * 10 + one)
		end
		table.insert(list, { id = `{prefix}{1000 + at}`, users = users, since = since, avoid = {} })
	end
	return list
end

local function mechs(match: MatchMaker.Match): number
	local total = 0
	for _, ticket in match.tickets do
		total += #ticket.users
	end
	return total
end

assert(#MatchMaker.make({}, 100) == 0, "A match was made of nobody")

-- One player alone gets a match after 20 seconds, not before.
local alone = squads(1, 1, 100, "a")
assert(#MatchMaker.make(alone, 119) == 0, "The match didn't wait 20 seconds for more players")
assert(#MatchMaker.make(alone, 120) == 1, "A player alone waited longer than 20 seconds")

-- The oldest squad decides, and those who came later go with it.
local mixed = squads(1, 1, 119, "new")
table.insert(mixed, squads(1, 1, 100, "old")[1])
local together = MatchMaker.make(mixed, 120)
assert(#together == 1 and #together[1].tickets == 2, "A new squad didn't join the match of a waiting one")
assert(together[1].tickets[1].since == 100, "The oldest squad isn't first")

-- A full match starts at once. The overflow stays for the next one, the newest waiting longest.
local crowd = squads(40, 1, 100, "c")
for at, ticket in crowd do
	ticket.since = 100 + at // 10
end
local full = MatchMaker.make(crowd, 105)
assert(#full == 1 and mechs(full[1]) == 32, "A full match didn't start at once with 32 mechs")
for _, ticket in full[1].tickets do
	assert(ticket.since <= 103, "A newer squad went before an older one")
end
assert(#MatchMaker.make(squads(64, 1, 100, "d"), 100) == 2, "Two full matches didn't both start")
local late = MatchMaker.make(crowd, 130)
assert(#late == 2 and mechs(late[2]) == 8, "The overflow never got its own match")

-- Squads are never split: 16 of two are a full match, and 10 of three are not, since an 11th would be 33 mechs. Two
-- who play together fill that one up.
local duos = MatchMaker.make(squads(17, 2, 100, "e"), 100)
assert(#duos == 1 and #duos[1].tickets == 16 and mechs(duos[1]) == 32, "16 pairs aren't a full match")
local trios = squads(11, 3, 100, "f")
assert(#MatchMaker.make(trios, 100) == 0, "A match with two places left didn't wait for them")
table.insert(trios, squads(1, 2, 105, "pair")[1])
local filled = MatchMaker.make(trios, 105)
assert(#filled == 1 and #filled[1].tickets == 11 and mechs(filled[1]) == 32, "A pair didn't take the last two places")
for _, ticket in filled[1].tickets do
	assert(#ticket.users == 3 or ticket.since == 105, "A squad was split")
end
local both = MatchMaker.make(trios, 120)
assert(#both == 2 and mechs(both[2]) == 3, "The 11th squad of three never got its own match")

-- Whoever has a match is left alone.
local taken = squads(1, 1, 100, "h")
taken[1].match = "m"
assert(#MatchMaker.make(taken, 200) == 0, "A squad got a second match")

-- A match that already started takes waiting squads, the one with the most players first, oldest squad first.
local queued = squads(4, 1, 100, "new")
table.insert(queued, squads(1, 1, 90, "old")[1])
local open = { { id = "empty", room = 20 }, { id = "full", room = 0 }, { id = "busy", room = 2 } }
local placed, rest = MatchMaker.fill(queued, open)
assert(#placed == 5 and #rest == 0, "A squad waited although a started match had room")
assert(placed[1].ticket.since == 90, "The oldest squad didn't go first")
assert(placed[1].match == "busy" and placed[2].match == "busy", "The fullest match didn't get the next squads")
for at = 3, 5 do
	assert(placed[at].match == "empty", "A match took more squads than it had room for")
end
assert(open[1].id == "empty" and open[3].room == 2, "Filling changed the list it was given")

-- Who doesn't fit stays for a new match, and a squad that has a match is left alone.
queued = squads(3, 3, 100, "t")
queued[1].match = "m"
placed, rest = MatchMaker.fill(queued, { { id = "one", room = 5 } })
assert(#placed == 1 and placed[1].ticket == queued[2], "A match with room for one squad didn't get the next one")
assert(#rest == 1 and rest[1] == queued[3], "The squad without a place isn't left for a new match")
placed = MatchMaker.fill(queued, { { id = "two", room = 2 } })
assert(#placed == 0, "Three went to a match with two places")
-- One life: whoever comes from a match never gets back into it.
queued = squads(2, 1, 100, "again")
queued[1].avoid = { "before", "over" }
placed, rest = MatchMaker.fill(queued, { { id = "over", room = 5 } })
assert(#placed == 1 and placed[1].ticket == queued[2], "A destroyed player got back into the same match")
assert(#rest == 1 and rest[1] == queued[1], "Someone who fights again doesn't wait for another match")
queued = squads(3, 3, 100, "t")
queued[1].match = "m"
placed, rest = MatchMaker.fill(queued, {})
assert(#placed == 0 and #rest == 2, "A squad got into a match that isn't there")

print("matchMaker: ok")
