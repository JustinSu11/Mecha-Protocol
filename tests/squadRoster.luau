--!strict
local SquadRoster = require("../src/server/SquadRoster")

local solo: SquadRoster.Roster<string> = { size = 1, squadOf = {}, held = {} }
assert(SquadRoster.join(solo, "A", 0) == 1 and SquadRoster.join(solo, "B", 0) == 2 and SquadRoster.count(solo) == 2)

-- Nobody shares a squad with a stranger. Justin chose big teams with friends on 2027-01-02, so the server puts nobody in one.
local trio: SquadRoster.Roster<string> = { size = 3, squadOf = {}, held = {} }
for index, name in { "A", "B", "C" } do
	assert(SquadRoster.join(trio, name, 0) == index, `{name} is in the wrong squad`)
end
assert(SquadRoster.join(trio, "A", 0) == 1 and SquadRoster.count(trio) == 3, "Joining twice changed something")
-- The number of an empty squad is used again.
SquadRoster.leave(trio, "B")
assert(SquadRoster.count(trio) == 2 and SquadRoster.join(trio, "D", 0) == 2)

-- A party that traveled together is one squad.
assert(SquadRoster.join(trio, "P", 0, 3) == 4 and SquadRoster.join(trio, "Q", 0, 3, { "P" }) == 4)
assert(SquadRoster.join(trio, "R", 50, 3, { "P", "Q" }) == 4, "The party was split")
-- An invited friend joins the squad of whoever invited them while it has room, and gets their own once it is full.
assert(SquadRoster.join(trio, "S", 1, 0, { "P" }) == 5, "A full squad took an invited friend")
assert(SquadRoster.join(trio, "T", 1, 0, { "S" }) == 5, "An invited friend isn't with their host")
-- Friends who are brought together get a squad with room for both. Nobody else moves.
local together = SquadRoster.regroup(trio, { "A", "C" }, 3)
assert(trio.squadOf.A == together and trio.squadOf.C == together, "Friends weren't brought together")
assert(trio.squadOf.D == 2 and trio.squadOf.P == 4 and trio.squadOf.T == 5, "Regrouping moved someone else")
-- Earlier friends come along.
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

-- An invite carries the user ID of whoever sent it, and nothing else counts.
assert(SquadRoster.inviter("1234567") == 1234567 and SquadRoster.inviter("0042") == 42)
for _, fake in { "", "12a", "-5", "1e9", "1234567890123456", " 12" } do
	assert(SquadRoster.inviter(fake) == nil, `"{fake}" passed as an invite`)
end
assert(SquadRoster.inviter(nil) == nil and SquadRoster.inviter(1234567) == nil)

-- Riders are split into parties that fit the level they go to.
local function sizes(roster: SquadRoster.Roster<string>, riders: { string }, size: number): string
	local found: { string } = {}
	for _, party in SquadRoster.parties(roster, riders, size) do
		table.insert(found, table.concat(party))
	end
	table.sort(found)
	return table.concat(found, " ")
end
assert(sizes(solo, { "A", "B" }, 2) == "AB", "Two who ride together become a squad")
local pairsOf: SquadRoster.Roster<string> = { size = 2, squadOf = { A = 1, B = 2, C = 1, D = 2, E = 3 }, held = {} }
local trios = sizes(pairsOf, { "E", "A", "B", "C", "D" }, 3)
assert(trios == "ACE BD" or trios == "AC BDE", `A squad was split: {trios}`)
assert(sizes(pairsOf, { "A", "C" }, 1) == "A C" and sizes(pairsOf, {}, 3) == "")
print("ok: parties, staying together and leaving")
