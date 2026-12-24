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
toRam, toLeg = Damage.clash(ram, leg, 60, 0, 1.1, 2)
assert(near(toLeg, 132) and near(toRam, 12), "A mech that deals more doesn't hurt itself more")

-- A part breaks only when its health runs out.
local CANNON = 9
assert(StarterKit.build[CANNON].id == "JunkCannon")
local state = Damage.new(StarterKit.build)
local result = Damage.hit(state, CANNON, 199)
assert(#result.lost == 0 and state.health[CANNON] == 1 and result.dealt == 199)
result = Damage.hit(state, CANNON, 500)
assert(result.dealt == 1, "Only the health that was left counts")
assert(#result.lost == 1 and result.lost[1] == CANNON and not result.exploded)
local again = Damage.hit(state, CANNON, 50)
assert(#again.lost == 0 and again.dealt == 0, "A part can't break twice")
assert(StarterKit.build[CANNON].id == "JunkCannon", "The saved build never changes")

-- Breaking the frame on the right drops the leg under it too, and nothing else.
local function at(build: BuildRules.Build, id: string, x: number, y: number, z: number): number
	for index, placed in build do
		local c = placed.cell
		if placed.id == id and c and c.x == x and c.y == y and c.z == z then
			return index
		end
	end
	error(`No {id} there`)
end
local rightFrame, rightLeg = at(StarterKit.build, "JunkFrame", 1, 0, 0), at(StarterKit.build, "JunkLeg", 2, -2, 0)
state = Damage.new(StarterKit.build)
result = Damage.hit(state, rightFrame, 1000)
table.sort(result.lost)
assert(table.concat(result.lost, " ") == `{rightFrame} {rightLeg}`, table.concat(result.lost, " "))

-- Like Robocraft's cubes, a part only falls off once nothing joins it to the rest: shooting out one frame of a
-- ring of cubes leaves the others held from the other side.
local ring: BuildRules.Build = { { id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 } }
for _, c in { { 1, 0, 0, 4 }, { 2, 0, 0, 4 }, { 2, 0, 1, 6 }, { 1, 0, 1, 3 }, { 0, 0, 1, 3 } } do
	table.insert(ring, { id = "JunkCube", cell = { x = c[1], y = c[2], z = c[3] }, face = c[4] })
end
ring = MechLayout.tidy(ring)
assert(#ring == 6)
state = Damage.new(ring)
result = Damage.hit(state, at(ring, "JunkCube", 1, 0, 0), 1000)
assert(#result.lost == 1, "Cubes still joined the other way round fell off")

-- No part is a weak point: without the frame in the middle, the strongest piece fights on.
local legsOnly: BuildRules.Build = {
	{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 },
	{ id = "JunkFrame", cell = { x = 1, y = 0, z = 0 }, face = 4 },
	{ id = "JunkLeg", cell = { x = 1, y = -2, z = 0 }, face = 2 },
	{ id = "JunkLeg", cell = { x = 2, y = -2, z = 0 }, face = 2 },
	{ id = "JunkCannon", cell = { x = -2, y = 0, z = 0 }, face = 3 },
}
state = Damage.new(legsOnly)
result = Damage.hit(state, 1, 1000)
assert(table.concat(result.lost, " ") == "1 5" and not result.exploded, "The legs outweigh the cannon")
assert(near(Damage.powerLeft(state), 200 / 340))

-- It explodes at exactly 25% too.
state = Damage.new({
	{ id = "JunkFrame" },
	{ id = "JunkFrame", parent = 1, snap = 2 },
	{ id = "JunkFrame", parent = 1, snap = 3 },
	{ id = "JunkFrame", parent = 1, snap = 1 },
})
assert(not Damage.hit(state, 2, 1000).exploded and not Damage.hit(state, 3, 1000).exploded)
assert(Damage.hit(state, 4, 1000).exploded and near(Damage.powerLeft(state), 0.25))
assert(not Damage.hit(state, 1, 1000).exploded, "A mech explodes only once")

-- A shield takes damage for every part until it breaks. What is left of that hit goes through, and all of it counts.
local shielded: BuildRules.Build = {
	{ id = "JunkFrame" },
	{ id = "JunkShield", parent = 1, snap = 1 },
	{ id = "JunkCannon", parent = 1, snap = 3 },
	{ id = "ForbiddenShield", parent = 1, snap = 2 },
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

-- A shield refills by itself: it starts after 10 seconds without damage and is full 5 seconds later, broken or not.
state = Damage.new({ shielded[1], shielded[2], shielded[3] })
Damage.hit(state, 3, 100)
assert(not Damage.refillShield(state, 9.9, 1) and state.shield == 200, "It refilled within 10 seconds of a hit")
assert(Damage.refillShield(state, 10, 1) and near(state.shield, 260), "A fifth of the whole shield comes back a second")
assert(Damage.refillShield(state, 11, 1) and state.shield == 300 and not Damage.refillShield(state, 12, 1))
assert(Damage.hit(state, 3, 350).shieldBroke and state.shield == 0)
for second = 1, 5 do
	assert(
		Damage.refillShield(state, 9 + second, 1) and near(state.shield, 60 * second),
		"A broken shield stayed broken"
	)
end
assert(Damage.hit(state, 3, 300).shieldBroke and state.health[3] == 150, "The refilled shield soaks up damage again")
-- Repairs never fill it, and without a shield part nothing comes back until a repair brings the part back.
Damage.hit(state, 2, 1000)
assert(not state.attached[2] and not Damage.refillShield(state, 60, 1) and state.shield == 0)
state.attached[2] = true
assert(Damage.refillShield(state, 60, 1) and near(state.shield, 60), "A repaired shield part doesn't refill")
assert(not Damage.refillShield(Damage.new(StarterKit.build), 60, 1), "A mech without a shield grew one")

-- Random fights: the attached parts always form one piece, and a fight ends in exactly one explosion.
local heavy = LoadTestBuild()
assert(#heavy == BuildRules.MAX_PARTS, "The load test needs a full mech")
-- The builder would refuse a part inside another one or one that nothing holds.
local _, dropped = MechLayout.tidy(heavy)
assert(dropped == 0, "A part of the load test is inside another or held by nothing")
local links = MechLayout.links(heavy)
-- Each fight keeps hitting random parts until well past the point where few are left.
for _ = 1, 20 do
	state = Damage.new(heavy)
	local explosions = 0
	for _ = 1, 4 * #heavy do
		result = Damage.hit(state, math.random(#heavy), math.random(0, 400))
		explosions += if result.exploded then 1 else 0
		-- Every attached part is joined to every other through attached parts.
		local first: number? = nil
		local count = 0
		for index in heavy do
			if state.attached[index] then
				first = first or index
				count += 1
			end
		end
		if first then
			local seen, queue, at = { [first] = true }, { first }, 1
			while queue[at] do
				for _, other in links[queue[at]] do
					if state.attached[other] and not seen[other] then
						seen[other] = true
						table.insert(queue, other)
					end
				end
				at += 1
			end
			assert(#queue == count, "A mech fought on in two pieces")
		end
		assert((explosions == 1) == (Damage.powerLeft(state) <= 0.25), "The 25% rule was missed")
	end
	assert(explosions == 1, `A long fight had {explosions} explosions`)
end
print("ok: collisions, broken parts, losing the first block, the 25% rule, shields and 20 random fights")

-- A blast hits part after part without searching the whole mech each time. On mechs whose cubes hang from each other in
-- strings, where much falls off, it breaks and drops exactly what hit after hit does.
for seed = 1, 60 do
	math.randomseed(seed)
	local stringy = table.clone(StarterKit.build)
	local _, taken = MechLayout.cells(stringy)
	local cell = { x = 0, y = 3, z = 0 }
	for _ = 1, 1500 do
		local face = math.random(1, 6)
		local out = MechLayout.faceOut(face)
		local next = { x = cell.x + out.x, y = cell.y + out.y, z = cell.z + out.z }
		local key = MechLayout.cellKey(next)
		local isInside = math.abs(next.x) <= 5 and next.y >= 3 and next.y <= 8 and math.abs(next.z) <= 5
		if isInside and not taken[key] and #stringy < 40 + seed * 4 then
			table.insert(stringy, { id = "JunkCube", cell = next, face = face })
			taken[key] = #stringy
			cell = next
		elseif math.random(1, 3) == 1 then
			cell = stringy[math.random(1, #stringy)].cell or cell
		end
	end
	local one, all = Damage.new(stringy), Damage.new(stringy)
	local blast: Damage.Blast = { whole = false }
	for hit = 1, 3 * #stringy do
		local index, amount = math.random(1, #stringy), math.random(0, 200)
		local a, b = Damage.hit(one, index, amount), Damage.hit(all, index, amount, blast)
		local same = a.dealt == b.dealt
			and a.exploded == b.exploded
			and table.concat(a.lost, ",") == table.concat(b.lost, ",")
		assert(
			same,
			`Mech {seed}, hit {hit} on part {index}: {table.concat(a.lost, ",")} and {table.concat(b.lost, ",")}`
		)
	end
end

-- A heavy shot goes on through a part it breaks, with what it has left. A shield or a part that holds stops it.
assert(Damage.pierces(300, 180, 0) == 120, "300 through a part with 180 health goes on with 120")
assert(Damage.pierces(300, 300, 0) == 0, "A part that takes it all stops the shot")
assert(Damage.pierces(300, 100, 100) == 0, "A shield stops the shot")
assert(Damage.pierces(300, 0, 0) == 0, "A shot that did nothing, such as on a squadmate, goes no further")
-- That goes for railguns, cannons and missiles, which hit once every few seconds. No part of their shot is lost on a mech
-- built of many plain cubes.
local HEAVY = { Railgun = true, Cannon = true, Missile = true }
for id, part in Parts.list do
	local gun = part.gun
	if gun then
		local isHeavy = HEAVY[Parts.jobs[id]] == true
		assert((gun.pierce ~= nil) == isHeavy, `{id} should {if isHeavy then "" else "not "}go through what it breaks`)
		assert(
			not gun.pierce or gun.damage <= (gun.pierce + 1) * Parts.list.JunkCube.health,
			`{id} stops with damage left`
		)
	end
end
