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
print("ok: filling squads, staying together and leaving")
