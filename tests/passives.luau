--!strict
local BuildRules = require("../src/shared/BuildRules")
local Parts = require("../src/shared/Parts")
local Passives = require("../src/shared/Passives")
local Styles = require("../src/shared/Styles")

-- Each passive belongs to one style, so it is on three parts of one type, and it exists if a style names it. Launchers
-- get theirs from their second and third design instead.
local DESIGNS = { [2] = "Direct hit", [3] = "Splinters" }
local found: { [string]: { string } } = {}
for id, part in Parts.list do
	local passive = Passives.of(id)
	local number = tonumber(string.match(id, "%d$")) or 1
	local wanted = if Parts.jobs[id] == "Launcher"
		then DESIGNS[number]
		else Styles.of(Parts.jobs[id], part.grade).passive
	assert((passive and passive.name) == wanted, `{id} has the wrong passive`)
	if passive and Parts.first[id] == id then
		found[passive.name] = found[passive.name] or {}
		-- The two shapes of spider leg have the same stats, so their passives are the same too.
		if Parts.jobs[id] ~= "ArchSpiderLeg" then
			table.insert(found[passive.name], Parts.jobs[id])
		end
	end
end
for _, passive in Passives.list do
	if passive.isOwn then
		continue
	end
	local on = found[passive.name]
	assert(on and #on == 3 and on[1] == on[2] and on[2] == on[3], `{passive.name} is on the wrong parts`)
end
assert(not Passives.of("JunkLeg") and not Passives.of("Nothing"))

-- A passive works while one part that has it is attached, and more copies add nothing.
local build: BuildRules.Build = {
	{ id = "JunkFrame" },
	{ id = "RiotBlink", parent = 1, snap = 1 },
	{ id = "GodBlink", parent = 1, snap = 2 },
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
-- The rest of the numbers in the roster of the design doc. The server uses these as they are.
assert(Passives.CLOAK_TIME == 2 and Passives.BALANCE_TURN == 1.1)
assert(math.abs(Passives.ANCHOR_HOLD - 1 / 0.7) < 1e-9, "Anchor is pushed around 30% less")
assert(Passives.SECOND_WIND_AFTER == 10 and Passives.SECOND_WIND_SHARE == 0.25)
assert(Passives.CRUSH_SHARE == 1.1 and Passives.CRUMPLE_SHARE == 0.9 and Passives.FOLLOW_THROUGH_SHARE == 1.1)
assert(Passives.SHRED_SHARE == 1.1 and Passives.SHRED_TIME == 3)
-- Roblox pulls things down at 196.2 studs per second squared.
local hop = Passives.SPRING_JUMP ^ 2 / (2 * 196.2)
assert(math.abs(hop - 24) < 0.5, `A Spring jumps {hop} studs, not about 24`)
print("ok: one passive per part, no stacking, cloak, brace and overpressure")
