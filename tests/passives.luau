--!strict
local BuildRules = require("../src/shared/BuildRules")
local Parts = require("../src/shared/Parts")
local Passives = require("../src/shared/Passives")

-- Every grade of a part has the same passive, and each passive belongs to a real part.
for _, passive in Passives.list do
	assert(Parts.list[`Junk{passive.job}`], `{passive.name} is on no part`)
end
for id in Parts.list do
	local junk = Passives.of(`Junk{Parts.jobs[id]}`)
	assert(Passives.of(id) == junk, `{id} has another passive than its Junk version`)
end
assert(not Passives.of("JunkLeg") and not Passives.of("Nothing"))

-- A passive works while one part that has it is attached, and more copies add nothing.
local build: BuildRules.Build = {
	{ id = "JunkCpu" },
	{ id = "JunkPlate", parent = 1, snap = 1 },
	{ id = "JunkPlate", parent = 1, snap = 3 },
}
assert(Passives.count(build, "Cloak") == 2 and Passives.count(build, "Brace") == 0)
assert(Passives.count(build, "Cloak", { true, false, true }) == 1)
assert(Passives.count(build, "Cloak", { true, false, false }) == 0)
local lines = Passives.describe(build)
assert(#lines == 1 and string.find(lines[1], "More copies add nothing", 1, true))

assert(Passives.canCloak(nil) and Passives.canCloak(20) and not Passives.canCloak(19.9))
assert(Passives.brace(60) == 0.8 and Passives.brace(20) == 1 and Passives.brace(-60) == 1)
assert(Passives.overpressure(nil) == 1.15 and Passives.overpressure(5) == 1.15 and Passives.overpressure(4.9) == 1)
print("ok: one passive per part, no stacking, cloak, brace and overpressure")
