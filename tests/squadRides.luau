--!strict
-- Teaming up in Solo, as Justin approved it on 2026-12-21: both ride to Duo after a countdown, and either can stay.
local SquadRides = require("../src/server/SquadRides")

local rides: { SquadRides.Ride<string> } = {}
local ride = SquadRides.start(rides, "Moth", "Kestrel", 100)
assert(ride and ride.ends == 110, "They have ten seconds to change their mind")
assert(#SquadRides.due(rides, 109.9) == 0 and #rides == 1, "They left early")
assert(SquadRides.start(rides, "Oxide", "Moth", 101) == nil, "A pilot is on two rides")
assert(
	SquadRides.start(rides, "Kestrel", "Oxide", 101) == nil and SquadRides.start(rides, "Oxide", "Oxide", 101) == nil
)
assert(SquadRides.start(rides, "Oxide", "Gearwitch", 105), "Two other pilots can ride too")

local due = SquadRides.due(rides, 110)
assert(#due == 1 and due[1].host == "Moth" and due[1].guest == "Kestrel", "The first two leave")
assert(#SquadRides.due(rides, 110) == 0 and SquadRides.of(rides, "Moth") == nil, "They left twice")

local stopped = SquadRides.stop(rides, "Gearwitch")
assert(stopped and stopped.host == "Oxide", "The guest can stay too")
assert(#rides == 0 and #SquadRides.due(rides, 500) == 0, "They left although one stayed")
assert(SquadRides.stop(rides, "Oxide") == nil)
print("ok: riding from Solo to Duo together")
