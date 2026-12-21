--!strict
local BuildRules = require("../src/shared/BuildRules")
local Damage = require("../src/shared/Damage")
local LoadTestBuild = require("../src/shared/LoadTestBuild")
local MechLayout = require("../src/shared/MechLayout")
local Parts = require("../src/shared/Parts")
local StarterKit = require("../src/shared/StarterKit")

local function near(a: number, b: number): boolean
	return math.abs(a - b) < 1e-6
end

-- The collision table in the design doc.
local struck, striker = Damage.collision(Parts.list.JunkLeg, 15)
assert(struck == 0 and striker == 0, "A slow bump is free")
struck, striker = Damage.collision(Parts.list.JunkLeg, 60)
assert(near(struck, 80) and near(striker, 24), "A kick with a plain foot")
struck, striker = Damage.collision(Parts.list.JunkRamPlate, 60)
assert(near(struck, 120) and near(striker, 12), "A charge with a ram plate")
struck, striker = Damage.collision(Parts.list.JunkBlade, 60)
assert(struck > 120 and near(striker, struck * 0.1), "A blade hits hardest and takes 10% back")

-- Only a part that moves in counts as striking. When both charge, both do.
local leg, ram = Parts.list.JunkLeg, Parts.list.JunkRamPlate
local toRam, toLeg = Damage.clash(ram, leg, 60, 0, 1, 1)
assert(near(toRam, 12) and near(toLeg, 120), "A charge into a standing mech")
toRam, toLeg = Damage.clash(ram, leg, 30, 30, 1, 1)
assert(near(toRam, 12 + 80) and near(toLeg, 120 + 24), "Two mechs charging each other")
toRam, toLeg = Damage.clash(ram, leg, 60, -50, 1, 1)
assert(toRam == 0 and toLeg == 0, "Catching up slowly with a fleeing mech is a free bump")
toRam, toLeg = Damage.clash(ram, leg, 15, 15, 1, 1)
assert(toRam == 0 and toLeg == 0, "Two slow mechs bumping")
-- A spiked tail hits three times as hard as a plain one, whatever its grade and whichever of the two parts it is.
for _, id in { "StreetTail", "WarlordTail", "CataclysmTail" } do
	local tail, plain, cpu = Parts.list[id], Parts.list.JunkTail, Parts.list.JunkCpu
	for _, speed in { 20, 60 } do
		local back, hit = Damage.clash(tail, cpu, speed, 0, 1, 1)
		local plainBack, plainHit = Damage.clash(plain, cpu, speed, 0, 1, 1)
		assert(math.abs(hit - 3 * plainHit) < 1e-6 and math.abs(back - 3 * plainBack) < 1e-6, `{id} deals {hit}`)
		local otherHit, otherBack = Damage.clash(cpu, tail, 0, speed, 1, 1)
		assert(otherHit == hit and otherBack == back, `{id} hits differently from the other side`)
	end
	assert(math.abs(select(2, Damage.clash(tail, cpu, 60, 0, 1, 1)) - 240) < 1e-6, id)
end
toRam, toLeg = Damage.clash(ram, leg, 60, 0, 1.1, 2)
assert(near(toLeg, 132) and near(toRam, 12), "A mech that deals more doesn't hurt itself more")

-- A part breaks only when its health runs out.
local state = Damage.new(StarterKit.build)
local result = Damage.hit(state, 8, 199)
assert(#result.lost == 0 and state.health[8] == 1 and result.dealt == 199)
result = Damage.hit(state, 8, 500)
assert(result.dealt == 1, "Only the health that was left counts")
assert(#result.lost == 1 and result.lost[1] == 8 and not result.exploded)
local again = Damage.hit(state, 8, 50)
assert(#again.lost == 0 and again.dealt == 0, "A part can't break twice")
assert(StarterKit.build[8].id == "JunkCannon", "The saved build never changes")

-- Breaking the beam drops both legs too.
state = Damage.new(StarterKit.build)
result = Damage.hit(state, 2, 1000)
assert(table.concat(result.lost, " ") == "2 3 4")

-- The CPU is not a weak point: without it, the strongest piece fights on.
local legsOnly: BuildRules.Build = {
	{ id = "JunkCpu" },
	{ id = "JunkBeam", parent = 1, snap = 2 },
	{ id = "JunkLeg", parent = 2, snap = 1 },
	{ id = "JunkLeg", parent = 2, snap = 2 },
	{ id = "JunkCannon", parent = 1, snap = 4 },
}
state = Damage.new(legsOnly)
result = Damage.hit(state, 1, 1000)
assert(table.concat(result.lost, " ") == "1 5" and not result.exploded, "The legs outweigh the cannon")
assert(near(Damage.powerLeft(state), 200 / 400))

-- It explodes at exactly 25% too.
state = Damage.new({
	{ id = "JunkCpu" },
	{ id = "JunkCannon", parent = 1, snap = 3 },
	{ id = "JunkCannon", parent = 1, snap = 4 },
	{ id = "JunkCannon", parent = 1, snap = 1 },
})
assert(not Damage.hit(state, 2, 1000).exploded and not Damage.hit(state, 3, 1000).exploded)
assert(Damage.hit(state, 4, 1000).exploded and near(Damage.powerLeft(state), 0.25))
assert(not Damage.hit(state, 1, 1000).exploded, "A mech explodes only once")

-- A shield takes damage for every part until it breaks. What is left of that hit goes through, and all of it counts.
local shielded: BuildRules.Build = {
	{ id = "JunkCpu" },
	{ id = "JunkShield", parent = 1, snap = 1 },
	{ id = "JunkCannon", parent = 1, snap = 4 },
	{ id = "ForbiddenShield", parent = 1, snap = 3 },
}
state = Damage.new(shielded)
assert(near(state.shield, 300 * 1.55 * 0.8), "Only the strongest shield counts")
state = Damage.new({ shielded[1], shielded[2], shielded[3] })
result = Damage.hit(state, 3, 250)
assert(result.dealt == 250 and state.shield == 50 and state.health[3] == 200 and not result.shieldBroke)
assert(not Damage.restoreShield(state), "A shield that holds can't be restored")
result = Damage.hit(state, 3, 80)
assert(result.dealt == 80 and result.shieldBroke and state.shield == 0 and state.health[3] == 170)
assert(result.soaked == 50, "The shield took the first 50 of it")
result = Damage.hit(state, 3, 10)
assert(result.dealt == 10 and result.soaked == 0)
assert(not Damage.hit(state, 3, 10).shieldBroke, "A shield broke twice")

-- With Second wind, it comes back once at a quarter of its strength, and only while a shield part is attached.
assert(not Damage.restoreShield(state), "A shield without Second wind came back")
local windy: BuildRules.Build = { shielded[1], { id = "StreetShield", parent = 1, snap = 1 }, shielded[3] }
state = Damage.new(windy)
local full = state.shield
assert(Damage.hit(state, 3, full).shieldBroke and Damage.restoreShield(state) and near(state.shield, full / 4))
assert(Damage.hit(state, 3, full / 4).shieldBroke and not Damage.restoreShield(state), "It came back twice")
state = Damage.new(windy)
Damage.hit(state, 2, full + 500)
assert(not state.attached[2] and not Damage.restoreShield(state), "A lost shield part came back")
assert(Damage.new(StarterKit.build).shield == 0)

-- A new fight starts with a full shield that can come back again, but not without the part.
Damage.renewShield(state)
assert(state.shield == 0, "A lost shield part came back with the new fight")
state = Damage.new(windy)
Damage.hit(state, 3, full)
Damage.restoreShield(state)
Damage.renewShield(state)
assert(state.shield == full, "The last fight's damage carried over")
Damage.hit(state, 3, full)
assert(Damage.restoreShield(state), "The last fight used up the second wind")

-- Random fights: the attached parts always form one piece, and a fight ends in exactly one explosion.
local heavy = LoadTestBuild()
assert(#heavy == 40, "The load test needs a full mech")
-- The builder would refuse a part inside another one.
for index = #StarterKit.build + 1, #heavy do
	local before = table.move(heavy, 1, index - 1, 1, {})
	local placed = heavy[index]
	assert(placed.parent and placed.snap)
	local spots = MechLayout.place(before)
	local spot = MechLayout.spotFor(before, spots, placed.id, placed.parent, placed.snap)
	assert(not MechLayout.overlaps(before, spots, placed.id, spot), `Part {index} of the load test is inside another`)
end
for _ = 1, 500 do
	state = Damage.new(heavy)
	local explosions = 0
	for _ = 1, 400 do
		result = Damage.hit(state, math.random(#heavy), math.random(0, 400))
		explosions += if result.exploded then 1 else 0
		local pieces = 0
		for index, placed in heavy do
			local parent = placed.parent
			if state.attached[index] and not (parent and state.attached[parent]) then
				pieces += 1
			end
		end
		assert(pieces <= 1, "A mech fought on in two pieces")
		assert((explosions == 1) == (Damage.powerLeft(state) <= 0.25), "The 25% rule was missed")
	end
	assert(explosions == 1, `A long fight had {explosions} explosions`)
end
print("ok: collisions, broken parts, losing the CPU, the 25% rule, shields and 500 random fights")

-- A railgun shot goes on through a part it breaks, with what it has left. A shield or a part that holds stops it.
assert(Damage.pierces(300, 180, 0) == 120, "300 through a part with 180 health goes on with 120")
assert(Damage.pierces(300, 300, 0) == 0, "A part that takes it all stops the shot")
assert(Damage.pierces(300, 100, 100) == 0, "A shield stops the shot")
assert(Damage.pierces(300, 0, 0) == 0, "A shot that did nothing, such as on a squadmate, goes no further")
assert(Parts.list.JunkRailgun.gun and Parts.list.JunkRailgun.gun.pierce == 2, "A railgun goes through two more parts")
assert(Parts.list.ForbiddenRailgun.gun and Parts.list.ForbiddenRailgun.gun.pierce == 2, "At every grade")
for id, part in Parts.list do
	if part.gun and part.gun.pierce then
		assert(Parts.jobs[id] == "Railgun", `{id} pierces, but only railguns do`)
	end
end
