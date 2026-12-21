--!strict
local SquadRoster = require("../src/server/SquadRoster")

local solo: SquadRoster.Roster<string> = { size = 1, squadOf = {}, held = {} }
assert(SquadRoster.join(solo, "A", 0) == 1 and SquadRoster.join(solo, "B", 0) == 2 and SquadRoster.count(solo) == 2)

local trio: SquadRoster.Roster<string> = { size = 3, squadOf = {}, held = {} }
for index, name in { "A", "B", "C", "D", "E" } do
	assert(SquadRoster.join(trio, name, 0) == (if index <= 3 then 1 else 2), `{name} is in the wrong squad`)
end
assert(SquadRoster.join(trio, "A", 0) == 1 and SquadRoster.count(trio) == 2, "Joining twice changed something")

-- A new player fills the squad that is closest to full, and nobody else moves.
SquadRoster.leave(trio, "A")
SquadRoster.leave(trio, "B")
assert(SquadRoster.join(trio, "F", 0) == 2 and SquadRoster.join(trio, "G", 0) == 1)
assert(trio.squadOf.C == 1 and trio.squadOf.D == 2)

-- The number of an empty squad is used again.
SquadRoster.leave(trio, "C")
SquadRoster.leave(trio, "G")
assert(SquadRoster.count(trio) == 1 and SquadRoster.join(trio, "H", 0) == 1)

-- A party that traveled together gets a squad with room for everyone.
local duo: SquadRoster.Roster<string> = { size = 2, squadOf = {}, held = {} }
assert(SquadRoster.join(duo, "A", 0) == 1)
assert(SquadRoster.join(duo, "B", 0, 2) == 2 and SquadRoster.join(duo, "D", 0) == 1)
assert(SquadRoster.join(duo, "C", 0, 2, { "B" }) == 2, "The party was split")
assert(SquadRoster.join(duo, "E", 0, 3, { "B", "C" }) == 3, "A full squad took a third member")

-- An invited friend joins the squad of whoever invited them while it has room, and any other squad once it is full.
local invited: SquadRoster.Roster<string> = { size = 3, squadOf = {}, held = {} }
for _, name in { "X", "Y", "Z" } do
	assert(SquadRoster.join(invited, name, 0) == 1)
end
assert(SquadRoster.join(invited, "A", 0) == 2 and SquadRoster.join(invited, "B", 0) == 2)
SquadRoster.leave(invited, "Z")
assert(SquadRoster.join(invited, "C", 1, 0, { "A" }) == 2, "An invited friend isn't with their host")
assert(SquadRoster.join(invited, "D", 2, 0, { "A" }) == 1, "A full squad took an invited friend")
-- When the host's squad is full, the host and the friend move to a squad with room for both. Nobody else moves.
local full: SquadRoster.Roster<string> = { size = 2, squadOf = {}, held = {} }
assert(SquadRoster.join(full, "Host", 0) == 1 and SquadRoster.join(full, "Stranger", 0) == 1)
assert(SquadRoster.join(full, "Friend", 1, 0, { "Host" }) == 2 and SquadRoster.join(full, "Other", 2) == 2)
local together = SquadRoster.regroup(full, { "Host", "Friend" }, 3)
assert(together == 3 and full.squadOf.Host == 3 and full.squadOf.Friend == 3, "Friends weren't brought together")
assert(full.squadOf.Stranger == 1 and full.squadOf.Other == 2, "Regrouping moved someone else")
assert(SquadRoster.join(full, "Late", 4) ~= 3, "A stranger joined the friends' full squad")
-- A friend who waits alone in a squad with room is where the host goes, and earlier friends come along.
local trios: SquadRoster.Roster<string> =
	{ size = 3, squadOf = { Host = 1, First = 1, Stranger = 1, Friend = 2 }, held = {} }
assert(SquadRoster.regroup(trios, { "Host", "Friend", "First" }, 0) == 2)
assert(
	trios.squadOf.Host == 2 and trios.squadOf.Friend == 2 and trios.squadOf.First == 2 and trios.squadOf.Stranger == 1
)

-- Teaming up in the hangar: the guest moves to the host, and nobody else moves.
local hangar: SquadRoster.Roster<string> = { size = 3, squadOf = { Host = 1, Pal = 1, Guest = 2, Left = 2 }, held = {} }
assert(table.concat(SquadRoster.bring(hangar, "Host", "Guest", { "Pal" }, 0)) == "Guest", "More than the guest moved")
assert(hangar.squadOf.Guest == 1 and hangar.squadOf.Host == 1 and hangar.squadOf.Pal == 1 and hangar.squadOf.Left == 2)
assert(#SquadRoster.bring(hangar, "Host", "Guest", {}, 0) == 0, "Squadmates moved again")
assert(#SquadRoster.bring(hangar, "Gone", "Left", {}, 0) == 0 and hangar.squadOf.Left == 2)
-- Strangers fill the host's squad: host, guest and the pilot the host chose earlier move, and the stranger stays.
local crowd: SquadRoster.Roster<string> =
	{ size = 3, squadOf = { Host = 1, Pal = 1, Stranger = 1, Guest = 2, Left = 2, Third = 2 }, held = {} }
assert(#SquadRoster.bring(crowd, "Host", "Guest", { "Pal" }, 0) == 3)
local new = crowd.squadOf.Host
assert(crowd.squadOf.Guest == new and crowd.squadOf.Pal == new, "The host lost a pilot they chose")
assert(crowd.squadOf.Stranger == 1 and crowd.squadOf.Left == 2 and crowd.squadOf.Third == 2 and new ~= 1 and new ~= 2)
-- A squad is full once the host chose everyone in it. Friends who are still loading count until a minute is over.
local function canHost(size: number, company: { string }, seats: number?, now: number?): boolean
	local roster: SquadRoster.Roster<string> = { size = size, squadOf = {}, held = {} }
	SquadRoster.join(roster, "Host", 0, seats)
	for _, name in company do
		roster.squadOf[name] = 1
	end
	return SquadRoster.canHost(roster, "Host", company, now or 0)
end
assert(canHost(2, {}) and not canHost(2, { "Pal" }))
assert(canHost(3, { "Pal" }) and not canHost(3, { "Pal", "Third" }))
assert(not canHost(2, {}, 2, 1) and canHost(2, {}, 2, 60), "A guest can take the place of a friend who is loading")
assert(not canHost(1, {}), "Solo has no squads")

-- An invite carries the user ID of whoever sent it, and nothing else counts.
assert(SquadRoster.inviter("1234567") == 1234567 and SquadRoster.inviter("0042") == 42)
for _, fake in { "", "12a", "-5", "1e9", "1234567890123456", " 12" } do
	assert(SquadRoster.inviter(fake) == nil, `"{fake}" passed as an invite`)
end
assert(SquadRoster.inviter(nil) == nil and SquadRoster.inviter(1234567) == nil)

-- Friends who are still loading keep their places. Strangers go to another squad, also when it would be a new one.
local held: SquadRoster.Roster<string> = { size = 3, squadOf = {}, held = {} }
assert(SquadRoster.join(held, "A", 0, 3) == 1)
assert(SquadRoster.join(held, "X", 1) == 2, "A stranger took a friend's place")
assert(SquadRoster.join(held, "B", 20, 3, { "A", "B" }) == 1 and SquadRoster.join(held, "Y", 21) == 2)
assert(SquadRoster.join(held, "Z", 22) == 2 and SquadRoster.join(held, "W", 23) == 3, "The last place wasn't held")
assert(SquadRoster.join(held, "C", 59, 3, { "A", "B", "C" }) == 1)
-- A friend who never arrives gives up their place after a minute.
local late: SquadRoster.Roster<string> = { size = 2, squadOf = {}, held = {} }
assert(SquadRoster.join(late, "A", 0, 2) == 1 and SquadRoster.join(late, "X", 59) == 2)
SquadRoster.leave(late, "X")
assert(SquadRoster.join(late, "Y", 60) == 1, "The place was held for too long")
-- An empty squad holds nothing.
local gone: SquadRoster.Roster<string> = { size = 2, squadOf = {}, held = {} }
SquadRoster.join(gone, "A", 0, 2)
SquadRoster.leave(gone, "A")
assert(SquadRoster.join(gone, "X", 1) == 1 and SquadRoster.join(gone, "Y", 2) == 1)

-- Riders are split into parties that fit the level they go to.
local function sizes(roster: SquadRoster.Roster<string>, riders: { string }, size: number): string
	local found: { string } = {}
	for _, party in SquadRoster.parties(roster, riders, size) do
		table.insert(found, table.concat(party))
	end
	table.sort(found)
	return table.concat(found, " ")
end
assert(sizes(solo, { "A", "B" }, 2) == "AB", "Friends from Solo become a squad")
local pairsOf: SquadRoster.Roster<string> = { size = 2, squadOf = { A = 1, B = 2, C = 1, D = 2, E = 3 }, held = {} }
local trios = sizes(pairsOf, { "E", "A", "B", "C", "D" }, 3)
assert(trios == "ACE BD" or trios == "AC BDE", `A squad was split: {trios}`)
assert(sizes(pairsOf, { "A", "C" }, 1) == "A C" and sizes(pairsOf, {}, 3) == "")
print("ok: parties, filling squads, staying together and leaving")
