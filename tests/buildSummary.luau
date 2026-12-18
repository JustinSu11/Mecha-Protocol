--!strict
local BuildEdit = require("../src/shared/BuildEdit")
local BuildRules = require("../src/shared/BuildRules")
local BuildSummary = require("../src/shared/BuildSummary")
local MechLayout = require("../src/shared/MechLayout")
local Parts = require("../src/shared/Parts")
local StarterKit = require("../src/shared/StarterKit")

local function check(summary: BuildSummary.Summary, name: string): BuildSummary.Check
	for _, item in summary.checks do
		if item.name == name then
			return item
		end
	end
	error(`No check named {name}`)
end

-- The starter mech: 8 parts, one cannon, ready to fight.
local starter = BuildSummary.of(StarterKit.build, StarterKit.owned)
assert(starter.ready and #starter.problems == 0)
assert(starter.power == 520 and starter.bracket == "Rookie" and starter.parts == 8)
assert(starter.health == 300 + 300 + 350 * 2 + 250 + 400 * 2 + 200)
assert(starter.weight == 165 and starter.carry == 240 and starter.speed == 60)
assert(math.abs(starter.firepower - 120 / 2.5) < 1e-9 and starter.shield == 0)
assert(starter.size[1] == 42 and starter.size[2] == 98 and starter.size[3] == 36)
for _, item in starter.checks do
	assert(item.ok, `{item.name} should pass on the starter mech`)
end
assert(check(starter, "Movement").text == "Reaches the ground" and check(starter, "Weapon").text == "1 weapon")
assert(check(starter, "Parts").text == "8 of 40" and check(starter, "Size").text == "42 x 98 x 36 studs")

-- Without legs it can't leave the dock, and the check says what to add.
local legless = BuildSummary.of(BuildEdit.remove(StarterKit.build, 2), StarterKit.owned)
assert(not legless.ready and not check(legless, "Movement").ok and check(legless, "Weapon").ok)
assert(check(legless, "Movement").text == "Add legs, wheels, treads or a hover pad")
assert(legless.speed == 0)

-- A leg that sticks out sideways doesn't touch the ground: the beam's own end is lower than the leg on it.
local sideways: BuildRules.Build = {
	{ id = "JunkCpu" },
	{ id = "JunkBeam", parent = 1, snap = 3 },
	{ id = "JunkLeg", parent = 1, snap = 1 },
	{ id = "JunkCannon", parent = 1, snap = 4 },
}
local floating = BuildSummary.of(sideways, { JunkCpu = 1, JunkBeam = 1, JunkLeg = 1, JunkCannon = 1 })
assert(not floating.ready and check(floating, "Movement").text == "No movement part reaches the ground")

-- Parts the player doesn't own, a missing weapon and a shield.
local unarmed = BuildEdit.add(BuildEdit.remove(StarterKit.build, 8), "JunkShield", { parent = 1, snap = 4 })
local borrowed = BuildSummary.of(unarmed, StarterKit.owned)
assert(not borrowed.ready and borrowed.shield == 300 and borrowed.firepower == 0)
assert(check(borrowed, "Weapon").text == "Add a weapon" and check(borrowed, "Owned").text == "1 part you don't own")

-- A fist counts toward firepower, and the World-Breaker's charge counts toward its reload.
local breaker = Parts.list.ForbiddenCannon.gun
assert(breaker and breaker.charge)
local heavy: BuildRules.Build = { { id = "JunkCpu" }, { id = "ForbiddenCannon", parent = 1, snap = 4 } }
local expected = breaker.damage / (breaker.cooldown + breaker.charge)
assert(math.abs(BuildSummary.of(heavy, {}).firepower - expected) < 1e-9)
heavy[1] = { id = "StreetCpu" }
assert(math.abs(BuildSummary.of(heavy, {}).firepower - expected / 0.95) < 1e-9, "Overclock adds firepower")

-- Too tall: the size check fails and names the limit.
local tower: BuildRules.Build = { { id = "JunkCpu" } }
for _ = 1, 6 do
	tower = BuildEdit.add(tower, "JunkFrame", { parent = #tower, snap = 1 })
end
local tall = BuildSummary.of(tower, { JunkCpu = 1, JunkFrame = 6 })
assert(not check(tall, "Size").ok and check(tall, "Size").text == "20 x 140 x 20 studs, the limit is 120")

-- Whatever a player builds, the checks agree with the rules the server uses.
local plenty: { [string]: number } = {}
local ids: { string } = {}
for id, part in Parts.list do
	plenty[id] = 3
	if part.kind ~= "Cpu" then
		table.insert(ids, id)
	end
end
table.sort(ids)
local build = StarterKit.build
local readyOnes = 0
for _ = 1, 3000 do
	local free = BuildEdit.freeSnaps(build)
	if #free > 0 and #build < BuildRules.MAX_PARTS and math.random() < 0.6 then
		build = BuildEdit.add(build, ids[math.random(#ids)], free[math.random(#free)], math.random(0, 3))
	else
		build = BuildEdit.remove(build, math.random(#build))
	end
	local summary = BuildSummary.of(build, plenty)
	local allOk = true
	for _, item in summary.checks do
		allOk = allOk and item.ok
	end
	local rules = BuildRules.problems(build, plenty)
	local valid = #rules == 0 and #MechLayout.problems(build) == 0
	assert(summary.ready == valid, "Ready has to mean what the server means")
	assert(allOk == valid, `The checks disagree with the rules: {table.concat(summary.problems, "; ")}`)
	readyOnes += if valid then 1 else 0
end
assert(readyOnes > 50, "The random builds were hardly ever valid")
print("ok: the starter mech's numbers, each check and 3000 random builds")
