--!strict
local BuildRules = require("../src/shared/BuildRules")
local LoadTestBuild = require("../src/shared/LoadTestBuild")
local MechLayout = require("../src/shared/MechLayout")
local MechStats = require("../src/shared/MechStats")
local Parts = require("../src/shared/Parts")
local StarterKit = require("../src/shared/StarterKit")

for id, part in Parts.list do
	assert((part.speed ~= nil) == (part.kind == "Movement"), `{id}: only movement parts have a speed`)
	assert((part.carry ~= nil) == (part.kind == "Movement"), `{id}: only movement parts carry weight`)
end

local starter = MechStats.of(StarterKit.build)
assert(starter.speed == 60 and starter.weight == 165 and starter.height == 68, "The starter mech's stats changed")
assert(starter.turnRate == 2, "Legs close together turn at the fastest rate")

assert(starter.feetLow.x == -20 and starter.feetHigh.x == 20, "The feet reach as wide as both legs")
assert(starter.feetLow.z == -8 and starter.feetHigh.z == 8, "The feet don't include the plates")

local function with(change: (BuildRules.Build) -> ()): MechStats.Stats
	local build = table.clone(StarterKit.build)
	change(build)
	return MechStats.of(build)
end

-- Losing a leg overloads the other one.
local limping = with(function(build)
	table.remove(build, 4)
end)
assert(limping.speed < starter.speed and limping.speed > 0, "Losing a movement part slows the mech")
local attached: { boolean } = {}
for index in StarterKit.build do
	attached[index] = index < 2 or index > 4
end
local legless = MechStats.of(StarterKit.build, attached)
assert(legless.speed == 0 and legless.height == 10, "A mech that lost its hips is stuck on the ground")
assert(legless.feetLow.y == -10, "Without feet it rests on its lowest part")
-- A mix moves at the speed of its slowest type.
local mixed = with(function(build)
	build[4] = { id = "JunkTrack", parent = 2, snap = 2 }
end)
assert(mixed.speed == 45)
-- No movement parts left: stuck.
local stuck = MechStats.of({ { id = "JunkCpu" }, { id = "JunkCannon", parent = 1, snap = 4 } })
assert(stuck.speed == 0 and stuck.turnRate == 0)

local heavy = LoadTestBuild()
local plenty: { [string]: number } = {}
for id in Parts.list do
	plenty[id] = 100
end
assert(#heavy == BuildRules.MAX_PARTS, `The load test mech has {#heavy} parts`)
assert(#BuildRules.problems(heavy, plenty) == 0 and #MechLayout.problems(heavy) == 0)
assert(MechStats.of(heavy).speed >= 60 * 0.3, "Weight never stops a mech completely")
print("ok: speed, weight, turning, lost movement parts and the load test mech")
