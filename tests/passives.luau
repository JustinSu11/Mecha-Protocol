--!strict
local BuildRules = require("../src/shared/BuildRules")
local Parts = require("../src/shared/Parts")
local Passives = require("../src/shared/Passives")
local Styles = require("../src/shared/Styles")

-- Each passive belongs to one style, so it is on three parts of one type, and it exists if a style names it.
local found: { [string]: { string } } = {}
for id, part in Parts.list do
	local passive = Passives.of(id)
	assert((passive and passive.name) == Styles.of(Parts.jobs[id], part.grade).passive, `{id} has the wrong passive`)
	if passive then
		found[passive.name] = found[passive.name] or {}
		table.insert(found[passive.name], Parts.jobs[id])
	end
end
for _, passive in Passives.list do
	local on = found[passive.name]
	assert(on and #on == 3 and on[1] == on[2] and on[2] == on[3], `{passive.name} is on the wrong parts`)
end
assert(not Passives.of("JunkLeg") and not Passives.of("Nothing"))

-- A passive works while one part that has it is attached, and more copies add nothing.
local build: BuildRules.Build = {
	{ id = "JunkCpu" },
	{ id = "WarlordPlate", parent = 1, snap = 1 },
	{ id = "StreetPlate", parent = 1, snap = 3 },
}
assert(Passives.count(build, "Cloak") == 2 and Passives.count(build, "Brace") == 0)
assert(Passives.count(build, "Cloak", { true, false, true }) == 1)
assert(Passives.count(build, "Cloak", { true, false, false }) == 0)
local lines = Passives.describe(build)
assert(#lines == 1 and string.find(lines[1], "More copies add nothing", 1, true))

assert(Passives.canCloak(nil) and Passives.canCloak(20) and not Passives.canCloak(19.9))
assert(Passives.brace(60) == 0.8 and Passives.brace(20) == 1 and Passives.brace(-60) == 1)
assert(Passives.overpressure(nil) == 1.15 and Passives.overpressure(5) == 1.15 and Passives.overpressure(4.9) == 1)
-- Only thrusters get a mech past its own speed, and digging in takes 2 seconds without moving.
assert(Passives.ramjet(90, 60) == 1.1 and Passives.ramjet(60, 60) == 1 and Passives.ramjet(0, 60) == 1)
assert(Passives.digIn(2) == 0.9 and Passives.digIn(1.9) == 1)
print("ok: one passive per part, no stacking, cloak, brace and overpressure")
