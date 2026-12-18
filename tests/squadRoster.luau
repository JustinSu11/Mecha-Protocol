--!strict
local SquadRoster = require("../src/server/SquadRoster")

local solo: SquadRoster.Roster<string> = { size = 1, squadOf = {} }
assert(SquadRoster.join(solo, "A") == 1 and SquadRoster.join(solo, "B") == 2 and SquadRoster.count(solo) == 2)

local trio: SquadRoster.Roster<string> = { size = 3, squadOf = {} }
for index, name in { "A", "B", "C", "D", "E" } do
	assert(SquadRoster.join(trio, name) == (if index <= 3 then 1 else 2), `{name} is in the wrong squad`)
end
assert(SquadRoster.join(trio, "A") == 1 and SquadRoster.count(trio) == 2, "Joining twice changed something")

-- A new player fills the squad that is closest to full, and nobody else moves.
SquadRoster.leave(trio, "A")
SquadRoster.leave(trio, "B")
assert(SquadRoster.join(trio, "F") == 2 and SquadRoster.join(trio, "G") == 1)
assert(trio.squadOf.C == 1 and trio.squadOf.D == 2)

-- The number of an empty squad is used again.
SquadRoster.leave(trio, "C")
SquadRoster.leave(trio, "G")
assert(SquadRoster.count(trio) == 1 and SquadRoster.join(trio, "H") == 1)

-- A party that traveled together gets a squad with room for everyone.
local duo: SquadRoster.Roster<string> = { size = 2, squadOf = {} }
assert(SquadRoster.join(duo, "A") == 1)
assert(SquadRoster.join(duo, "B", 2) == 2 and SquadRoster.join(duo, "D") == 1)
assert(SquadRoster.join(duo, "C", 2, { "B" }) == 2, "The party was split")
assert(SquadRoster.join(duo, "E", 3, { "B", "C" }) == 3, "A full squad took a third member")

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
local pairsOf: SquadRoster.Roster<string> = { size = 2, squadOf = { A = 1, B = 2, C = 1, D = 2, E = 3 } }
local trios = sizes(pairsOf, { "E", "A", "B", "C", "D" }, 3)
assert(trios == "ACE BD" or trios == "AC BDE", `A squad was split: {trios}`)
assert(sizes(pairsOf, { "A", "C" }, 1) == "A C" and sizes(pairsOf, {}, 3) == "")
print("ok: parties, filling squads, staying together and leaving")
