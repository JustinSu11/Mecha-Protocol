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
		table.insert(list, { id = `{prefix}{1000 + at}`, users = users, since = since, server = "a" })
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

assert(#MatchMaker.make({}, 100, 1) == 0, "A match was made of nobody")

-- One player alone gets a match after 20 seconds, not before.
local alone = squads(1, 1, 100, "a")
assert(#MatchMaker.make(alone, 119, 1) == 0, "The match didn't wait 20 seconds for more players")
assert(#MatchMaker.make(alone, 120, 1) == 1, "A player alone waited longer than 20 seconds")

-- The oldest squad decides, and those who came later go with it.
local mixed = squads(1, 1, 119, "new")
table.insert(mixed, squads(1, 1, 100, "old")[1])
local together = MatchMaker.make(mixed, 120, 1)
assert(#together == 1 and #together[1].tickets == 2, "A new squad didn't join the match of a waiting one")
assert(together[1].tickets[1].since == 100, "The oldest squad isn't first")

-- A full match starts at once. The overflow stays for the next one, the newest waiting longest.
local crowd = squads(40, 1, 100, "c")
for at, ticket in crowd do
	ticket.since = 100 + at // 10
end
local full = MatchMaker.make(crowd, 105, 1)
assert(#full == 1 and mechs(full[1]) == 32, "A full match didn't start at once with 32 mechs")
for _, ticket in full[1].tickets do
	assert(ticket.since <= 103, "A newer squad went before an older one")
end
assert(#MatchMaker.make(squads(64, 1, 100, "d"), 100, 1) == 2, "Two full matches didn't both start")
local late = MatchMaker.make(crowd, 130, 1)
assert(#late == 2 and mechs(late[2]) == 8, "The overflow never got its own match")

-- Squads are never split: 16 of two, and 10 of three, since an 11th would be 33 mechs.
local duos = MatchMaker.make(squads(17, 2, 100, "e"), 100, 2)
assert(#duos == 1 and #duos[1].tickets == 16 and mechs(duos[1]) == 32, "A full Duo match is 16 squads")
local trios = MatchMaker.make(squads(11, 3, 100, "f"), 100, 3)
assert(#trios == 1 and #trios[1].tickets == 10 and mechs(trios[1]) == 30, "A full Trio match is 10 squads")
for _, ticket in trios[1].tickets do
	assert(#ticket.users == 3, "A squad was split")
end
-- Squads that aren't full still count as squads.
local small = MatchMaker.make(squads(16, 1, 100, "g"), 100, 2)
assert(#small == 1 and #small[1].tickets == 16, "A match took more squads than it has places for")

-- Whoever has a match is left alone.
local taken = squads(1, 1, 100, "h")
taken[1].match = "m"
assert(#MatchMaker.make(taken, 200, 1) == 0, "A squad got a second match")

print("matchMaker: ok")
