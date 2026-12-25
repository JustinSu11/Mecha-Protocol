--!nocheck
local fs, serde = require("@lune/fs"), require("@lune/serde")
local builds = serde.decode("json", fs.readFile("/tmp/duel-builds.json"))
local MechStats = require("../../../src/shared/MechStats")
local Damage = require("../../../src/shared/Damage")
for n, b in builds do local s, d = MechStats.of(b), Damage.new(b)
print(n, #b, "Power", d.power, "health", Damage.wholeHealth(d), "speed", s.speed, "weight", s.weight, "/", s.carry, "push", s.push.x, s.push.z, "turn", s.turnRate, "hold", s.hold, "heft", s.heft, s.steer) end
