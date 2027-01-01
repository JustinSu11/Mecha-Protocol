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
assert(near(struck, 80) and near(striker, 8), "A charge with a blade: blades are for cutting, ram plates for ramming")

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
local result = Damage.hit(state, CANNON, 304)
assert(#result.lost == 0 and state.health[CANNON] == 1 and result.dealt == 304)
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
-- DESIGN: the strongest shield counts in full, and each of the next 4 adds 25% of its own.
assert(near(state.shield, 600 * 1.55 + 150), "A weaker shield adds a quarter of its own")
local many: BuildRules.Build = { shielded[1] }
for count = 1, 12 do
	table.insert(many, { id = "JunkShield", parent = 1, snap = 1 })
	local wanted = 600 + 150 * math.min(count - 1, 4)
	assert(near(Damage.shieldOf(many), wanted), `{count} shields soak up {Damage.shieldOf(many)}, not {wanted}`)
end
local fewer = Damage.new({ shielded[1], shielded[4], shielded[2] })
fewer.attached[2] = false
assert(near(Damage.fullShield(fewer), 600), "A shield that broke off still counts")
state = Damage.new({ shielded[1], shielded[2], shielded[3] })
result = Damage.hit(state, 3, 550)
assert(result.dealt == 550 and state.shield == 50 and state.health[3] == 305 and not result.shieldBroke)
assert(not Damage.restoreShield(state), "A shield that holds can't be restored")
result = Damage.hit(state, 3, 80)
assert(result.dealt == 80 and result.shieldBroke and state.shield == 0 and state.health[3] == 275)
assert(result.soaked == 50, "The shield took the first 50 of it")
result = Damage.hit(state, 3, 10)
assert(result.dealt == 10 and result.soaked == 0)
assert(not Damage.hit(state, 3, 10).shieldBroke, "A shield broke twice")

-- DESIGN, "Good parts protect from bots": 3% less for each grade above Junk, by the Power of the parts. Blocks don't count.
assert(Damage.botShare(StarterKit.build) == 1, "Junk parts protect from nothing")
assert(near(Damage.botShare({ shielded[1], shielded[4] }), 0.67), "A body block counts as a Junk part")
local junk, top = Parts.list.JunkShield.power, Parts.list.ForbiddenShield.power
assert(
	near(Damage.botShare(shielded), 1 - 0.33 * top / (top + junk + Parts.list.JunkCannon.power)),
	"Parts count by Power"
)
assert(Damage.botShare({ shielded[1] }) == 1)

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
Damage.hit(state, 3, 200)
assert(not Damage.refillShield(state, 9.9, 1) and state.shield == 400, "It refilled within 10 seconds of a hit")
assert(Damage.refillShield(state, 10, 1) and near(state.shield, 520), "A fifth of the whole shield comes back a second")
assert(Damage.refillShield(state, 11, 1) and state.shield == 600 and not Damage.refillShield(state, 12, 1))
assert(Damage.hit(state, 3, 650).shieldBroke and state.shield == 0)
for second = 1, 5 do
	assert(
		Damage.refillShield(state, 9 + second, 1) and near(state.shield, 120 * second),
		"A broken shield stayed broken"
	)
end
assert(Damage.hit(state, 3, 600).shieldBroke and state.health[3] == 255, "The refilled shield soaks up damage again")
-- Repairs never fill it, and without a shield part nothing comes back until a repair brings the part back.
Damage.hit(state, 2, 1000)
assert(not state.attached[2] and not Damage.refillShield(state, 60, 1) and state.shield == 0)
state.attached[2] = true
assert(Damage.refillShield(state, 60, 1) and near(state.shield, 120), "A repaired shield part doesn't refill")
assert(not Damage.refillShield(Damage.new(StarterKit.build), 60, 1), "A mech without a shield grew one")

-- Random fights: the attached parts always form one piece, and a fight ends in exactly one explosion.
local heavy = LoadTestBuild()
assert(#heavy == BuildRules.MAX_PARTS, "The load test needs a full mech")
-- The builder would refuse a part inside another one or one that nothing holds.
local _, dropped = MechLayout.tidy(heavy)
assert(dropped == 0, "A part of the load test is inside another or held by nothing")
local links = MechLayout.links(heavy)
-- Each fight keeps hitting random parts until well past the point where few are left. In every other one, damage carries on.
for fight = 1, 20 do
	state = Damage.new(heavy)
	local explosions = 0
	for _ = 1, 4 * #heavy do
		local index, amount = math.random(#heavy), math.random(0, 400)
		result = if fight % 2 == 0
			then Damage.carry(state, index, amount, math.random(0, 6))
			else Damage.hit(state, index, amount)
		assert(result.dealt <= amount + 1e-6, "A hit dealt more than it had")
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

-- What is left of a hit when a part breaks goes on into the parts joined to it. By the design doc a Junk punch deals 150
-- damage, into at most four more parts, guns go on until nothing is left, and a medium cube has 32 health.
local fist = Parts.list.JunkFist.gun
assert(fist and fist.damage == 150 and fist.carries == 4, "A Junk punch goes into up to four more parts")
for id, part in Parts.list do
	local gun = part.gun
	local wanted = if not gun or gun.mend then nil elseif gun.punch then 4 else math.huge
	assert((gun and gun.carries) == wanted, `{id} carries on wrong`)
end
-- A solid block of 3 x 5 x 5 cubes on the right side of a frame.
local solid: BuildRules.Build = { { id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 } }
for x = 1, 3 do
	for _, z in { 0, 1, 2, -1, -2 } do
		for _, y in { 0, 1, 2, -1, -2 } do
			local face = if x > 1 or (y == 0 and z == 0)
				then 4
				elseif y ~= 0 then (if y > 0 then 1 else 2)
				elseif z > 0 then 6
				else 5
			table.insert(solid, { id = "JunkCube", cell = { x = x, y = y, z = z }, face = face })
		end
	end
end
local tidied, loose = MechLayout.tidy(solid)
assert(loose == 0 and #tidied == 76, "The block of cubes has loose parts")
solid = tidied
state = Damage.new(solid)
local middle = at(solid, "JunkCube", 3, 0, 0)
result = Damage.carry(state, middle, 150, 4)
assert(#result.lost == 4 and result.lost[1] == middle, `A punch broke {#result.lost} cubes`)
assert(near(result.dealt, 150), `Only {result.dealt} of a punch counted`)
local hurt = 0
for index, health in state.health do
	if health < Parts.list[solid[index].id].health then
		hurt += 1
		local cell = solid[index].cell :: { x: number, y: number, z: number }
		assert(math.abs(cell.x - 3) + math.abs(cell.y) + math.abs(cell.z) <= 1, "The hole isn't around the hit")
	end
end
assert(hurt == 5, "Four cubes and a dent in the fifth take all of it")
result = Damage.carry(Damage.new(solid), middle, 5000, 4)
assert(#result.lost == 5 and near(result.dealt, 5 * 32), "One hit went into more than four more parts")
-- A Junk cannon's 224 damage breaks exactly seven cubes.
result = Damage.carry(Damage.new(solid), middle, 224, math.huge)
assert(#result.lost == 7 and near(result.dealt, 224), `A cannon shot broke {#result.lost} cubes`)

-- It never jumps a gap: of a string of cubes, the end that falls off takes nothing, and the rest goes toward the body.
local string4: BuildRules.Build = { { id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 } }
for x = 1, 4 do
	table.insert(string4, { id = "JunkCube", cell = { x = x, y = 0, z = 0 }, face = 4 })
end
state = Damage.new(string4)
result = Damage.carry(state, 3, 100, 4)
table.sort(result.lost)
assert(table.concat(result.lost, " ") == "2 3 4 5" and near(result.dealt, 100), "The string broke in the wrong places")
assert(near(state.health[1], Parts.list.JunkFrame.health - 36), "The body takes what two cubes left over")

-- A shield soaks up its share first, and only what it lets through goes on.
state = Damage.new({ shielded[1], shielded[2], shielded[3] })
result = Damage.carry(state, 2, 600, 4)
assert(result.soaked == 600 and result.shieldBroke and #result.lost == 0, "A punch got past a shield that held")
result = Damage.carry(state, 2, Parts.list.JunkShield.health + 50, 4)
assert(
	result.lost[1] == 2
		and result.dealt == Parts.list.JunkShield.health + 50
		and near(state.health[1], Parts.list.JunkFrame.health - 50)
)
-- A part that is gone passes nothing on, and the hit that makes a mech explode stops there.
state = Damage.new({
	{ id = "JunkFrame" },
	{ id = "JunkFrame", parent = 1, snap = 2 },
	{ id = "JunkFrame", parent = 1, snap = 3 },
	{ id = "JunkFrame", parent = 1, snap = 1 },
})
Damage.hit(state, 2, 1000)
assert(Damage.carry(state, 2, 500, 4).dealt == 0, "A hit on a part that is gone hurt others")
Damage.hit(state, 3, 1000)
result = Damage.carry(state, 4, 5000, 4)
assert(result.exploded and #result.lost == 1, "It exploded, and the hit went on")
assert(state.health[1] == Parts.list.JunkFrame.health, "The last part of a mech that exploded took damage")

-- Asking whether a hit would destroy a mech changes nothing on it.
state = Damage.new({ { id = "JunkFrame" }, { id = "JunkFrame", parent = 1, snap = 2 } })
assert(
	not Damage.isLethal(state, 1, 1, 4) and Damage.isLethal(state, 1, 5000, 4),
	"A hit is lethal or not, and it's wrong"
)
assert(state.attached[1] and state.attached[2] and state.health[1] == Parts.list.JunkFrame.health)
