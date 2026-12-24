--!strict
local Ability = require("../src/shared/Ability")
local BuildRules = require("../src/shared/BuildRules")
local Parts = require("../src/shared/Parts")
local StarterKit = require("../src/shared/StarterKit")

local blink, emp = Parts.list.JunkBlink.ability, Parts.list.JunkEmp.ability
assert(blink and blink.name == "Blink" and blink.far == 150 and blink.wait == 26 and not blink.lasts)
assert(emp and emp.name == "Emp" and emp.far == 200 and emp.wait == 16 and emp.lasts == 3)
-- An EMP is ready far less often than it jams, so a mech can't keep another one silent.
for id, part in Parts.list do
	local ability = part.ability
	assert(not ability or ability.name ~= "Emp" or (ability.lasts or 0) * 4 < ability.wait, `{id} jams too often`)
	assert(not ability or part.kind == "Utility", `{id} isn't a utility part`)
end
-- A higher grade reaches further, and a style changes how often it works: 5% for the grade, and 40% for a long jump.
local long, quick = Parts.list.SalvageBlink.ability, Parts.list.StreetBlink.ability
assert(long and math.abs(long.far - 220.5) <= 0.5 and math.abs(long.wait - 33.8) < 1e-9)
assert(quick and math.abs(quick.wait - 18.2) < 1e-9 and quick.far < blink.far)

assert(Ability.of({ "JunkFrame", "JunkLeg" }) == nil and Ability.of({ "JunkFrame", "JunkEmp", "JunkLeg" }) == emp)
assert(Ability.isOver(nil, 5) and Ability.isOver(5, 5) and not Ability.isOver(5.1, 5))
-- A blink goes its whole way in the open, stops short of a wall, and never goes backward.
assert(Ability.jump(150, nil) == 150 and Ability.jump(150, 400) == 150)
assert(Ability.jump(150, 60) == 58 and Ability.jump(150, 1) == 0)

-- One ability part is fine, and two are not, whether they are the same kind or not.
local function with(extra: { string }): string
	local build = table.clone(StarterKit.build)
	local owned = table.clone(StarterKit.owned)
	-- Free sides of the starter mech's top frame: its top, front and back.
	local free = { { 0, 2, 0, 1 }, { 0, 1, -1, 5 }, { 0, 1, 1, 6 } }
	for at, id in extra do
		local spot = free[at]
		table.insert(build, { id = id, cell = { x = spot[1], y = spot[2], z = spot[3] }, face = spot[4] })
		owned[id] = (owned[id] or 0) + 1
	end
	return table.concat(BuildRules.problems(build, owned), "\n")
end
local RULE = "A mech can only carry one ability part"
assert(not string.find(with({ "JunkBlink" }), RULE, 1, true), with({ "JunkBlink" }))
assert(string.find(with({ "JunkBlink", "JunkEmp" }), RULE, 1, true), "Blink and EMP on one mech")
assert(string.find(with({ "JunkBlink", "JunkBlink" }), RULE, 1, true), "Two blinks on one mech")
-- The builder says so in its Parts check, so its five checks still agree with the rules.
local BuildSummary = require("../src/shared/BuildSummary")
local doubled = table.clone(StarterKit.build)
table.insert(doubled, { id = "JunkBlink", cell = { x = 0, y = 2, z = 0 }, face = 1 })
table.insert(doubled, { id = "JunkEmp", cell = { x = 0, y = 1, z = -1 }, face = 5 })
local parts = BuildSummary.of(doubled, {}).checks[4]
assert(parts.name == "Parts" and not parts.ok and parts.text == "Only one ability part")
-- The countdown never says 0 while there is still something to wait for.
assert(Ability.left(nil, 5) == 0 and Ability.left(4, 5) == 0 and Ability.left(5, 5) == 0)
assert(Ability.left(5.01, 5) == 1 and Ability.left(17, 5) == 12)
print("ok: one ability part per mech, blinks stop at walls and an EMP can't jam for good")
