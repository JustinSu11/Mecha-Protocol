--!strict
local BuildRules = require("../src/shared/BuildRules")
local Flight = require("../src/shared/Flight")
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
assert(
	starter.speed == 205 and starter.weight == 16 * 6 + 25 * 2 + 25 and starter.height == 60,
	"The starter mech isn't the sum of its parts"
)
assert(starter.turnRate == 2, "Legs close together turn at the fastest rate")

assert(starter.feetLow.x == -31 and starter.feetHigh.x == 31, "The feet reach as wide as both legs")
assert(starter.feetLow.z == -8 and starter.feetHigh.z == 8, "The feet don't include the frames")

local function with(change: (BuildRules.Build) -> ()): MechStats.Stats
	local build = table.clone(StarterKit.build)
	change(build)
	return MechStats.of(build)
end

-- Losing a leg overloads the other one.
local limping = with(function(build)
	table.remove(build, 8)
end)
assert(limping.speed < starter.speed and limping.speed > 0, "Losing a movement part slows the mech")
local attached: { boolean } = {}
for index in StarterKit.build do
	attached[index] = index < 7 or index > 8
end
local legless = MechStats.of(StarterKit.build, attached)
assert(legless.speed == 0 and legless.height == 10, "A mech that lost its hips is stuck on the ground")
assert(legless.feetLow.y == -10, "Without feet it rests on its lowest part")
assert(starter.bodyLow.y == -10, "The box around the body leaves out the legs")
-- A mix moves at the speed of its slowest type.
local mixed = with(function(build)
	build[8] = { id = "JunkTrack", parent = 3, cell = { x = -1, y = -1, z = 0 }, face = 2 }
end)
assert(mixed.speed == 205, "Legs are slower than tracks")
-- No movement parts left: stuck.
local stuck = MechStats.of({ { id = "JunkFrame" }, { id = "JunkCannon", parent = 1, snap = 3 } })
assert(stuck.speed == 0 and stuck.turnRate == 0)

local heavy = LoadTestBuild()
local plenty: { [string]: number } = {}
for id in Parts.list do
	plenty[id] = 100
end
assert(#heavy == BuildRules.MAX_PARTS, `The load test mech has {#heavy} parts`)
assert(#BuildRules.problems(heavy, plenty) == 0 and #MechLayout.problems(heavy) == 0)
-- Weight, as in Robocraft: free up to what the movement parts carry, then speed falls with the square of how far over,
-- down to a tenth. Past about 3.2 times what its legs carry, the square of the share drops under a tenth, and the load
-- test mech is heavier than that, so it crawls at a tenth.
local loaded = MechStats.of(heavy)
assert(loaded.weight > math.sqrt(10) * loaded.carry, "The load test mech is lighter than this test needs")
assert(math.abs(loaded.speed - 205 * 0.1) < 1e-9, "Weight never stops a mech completely")

-- Thrusters. One on the back of a frame pushes forward without turning the mech.
local function pushes(stats: MechStats.Stats): string
	local push = stats.push
	return `{math.round(push.ahead)} {math.round(push.back)} {math.round(push.left)} {math.round(push.right)}`
end
assert(pushes(starter) == "0 0 0 0" and starter.spin == 0)
local boosted = MechStats.of({
	{ id = "JunkFrame" },
	{ id = "JunkLeg", parent = 1, snap = 6 },
	{ id = "JunkThruster", parent = 1, snap = 5 },
})
assert(
	boosted.push.ahead > 20 and pushes(boosted) == `{math.round(boosted.push.ahead)} 0 0 0` and boosted.spin == 0,
	"It should push straight forward"
)
-- DESIGN.md: one Junk-Grade thruster adds about 75 studs a second to the starter mech, on its own side only. One that pushes
-- the other way doesn't take anything from it, since they never fire together. All on one side add at most 200.
do
	-- By the face it sits on: a thruster on the back pushes ahead, and so on.
	local SIDES = { [3] = "right", [4] = "left", [5] = "back", [6] = "ahead" }
	local function thrusters(faces: { number }): any
		return with(function(build)
			for _, face in faces do
				table.insert(build, { id = "JunkThruster", parent = 1, cell = { x = 0, y = 0, z = 1 }, face = face })
			end
		end).push
	end
	for face, side in SIDES do
		local one = thrusters({ face })
		for _, other in SIDES do
			local adds = one[other]
			local isRight = if other == side then adds > 65 and adds < 85 else adds == 0
			assert(isRight, `One thruster that pushes {side} adds {adds} {other}`)
		end
	end
	local opposite = thrusters({ 5, 6 })
	assert(opposite.ahead > 60 and opposite.back == opposite.ahead, "Two opposite thrusters cancel out")
	local many = thrusters({ 6, 6, 6, 6, 6, 6, 5 })
	assert(many.ahead == 200 and many.back < 85, `Six thrusters add {many.ahead}`)
end

-- Legs jump with the jump key, as Robocraft's mech legs do: a plain leg about 20 studs up.
assert(math.abs(starter.jump - math.sqrt(2 * 196.2 * 20)) < 1e-6, "The starter mech's legs jump 20 studs")
assert(boosted.jump > 0, "A thruster on the back doesn't stop the legs jumping")
-- Without legs, only thrusters that push up make it jump. One on top pushes down.
local jumper = MechStats.of({ { id = "JunkFrame" }, { id = "JunkThruster", parent = 1, snap = 6 } })
assert(jumper.jump == 140 and pushes(jumper) == "0 0 0 0", "A light mech jumps at the limit")
local pressed = MechStats.of({ { id = "JunkFrame" }, { id = "JunkThruster", parent = 1, snap = 1 } })
assert(pressed.jump == 0, "Pushing down isn't a jump")
-- DESIGN.md: thrusters that push down do nothing. So one on top takes nothing from the one underneath.
local both = MechStats.of({
	{ id = "JunkFrame" },
	{ id = "JunkThruster", parent = 1, snap = 6 },
	{ id = "JunkThruster", parent = 1, snap = 1 },
})
assert(both.jump > 0 and both.fly > 0, "A thruster on top stopped the one underneath")

-- The same thrusters carry it for as long as they fire. A heavier mech rises more slowly.
assert(starter.fly == 0 and math.abs(boosted.fly) < 1e-6 and pressed.fly == 0)
assert(jumper.fly == 150, "A light mech rises at the limit")
-- DESIGN.md: one Junk-Grade thruster, with a thrust of 5,000, flies up to 250 of weight, so it carries the starter mech.
-- `blocks` more frames go on top.
local function flyer(blocks: number): MechStats.Stats
	return with(function(build)
		for y = 2, blocks + 1 do
			table.insert(build, { id = "JunkFrame", cell = { x = 0, y = y, z = 0 }, face = 1 })
		end
		table.insert(build, { id = "JunkThruster", cell = { x = 0, y = -1, z = 0 }, face = 2 })
	end)
end
local light, heavy = flyer(0), flyer(8)
assert(light.weight < 250 and Flight.canFly(light.fly) and light.fly < 150, "One thruster flies the starter mech")
assert(heavy.weight > 250 and heavy.fly > 0 and not Flight.canFly(heavy.fly), "It doesn't fly a heavy one")

-- A hover mech with a frame on the left and a thruster behind that.
local function spinner(movement: string, extra: string?): BuildRules.Build
	local made: BuildRules.Build = {
		{ id = "JunkFrame" },
		{ id = movement, parent = 1, snap = 6 },
		{ id = "JunkFrame", parent = 1, snap = 2 },
		{ id = "JunkThruster", parent = 3, snap = 5 },
	}
	if extra then
		table.insert(made, { id = extra, parent = 1, snap = 1 })
	end
	return made
end
local free = MechStats.of(spinner("JunkRotor"))
assert(
	free.push.ahead > 0 and free.push.back == 0 and free.spin < 0,
	"A forward thruster on the left spins it clockwise"
)
local gripped = MechStats.of(spinner("JunkLeg"))
assert(math.abs(gripped.spin) < math.abs(free.spin) / 2, "Legs resist spinning")
-- Thrusters fire whenever a mech drives, so one that loses the thruster on its right in a fight still has to aim. Its legs
-- steer against the one on its left.
local twin = spinner("JunkLeg", "JunkFrame")
table.insert(twin, { id = "JunkThruster", parent = 5, snap = 5 })
for name, stats in { whole = MechStats.of(twin), hurt = MechStats.of(twin, { true, true, true, true, true, false }) } do
	assert(stats.push.ahead > 0 and stats.spin == 0, `The {name} walker spins at {stats.spin} while it walks ahead`)
end
assert(math.abs(MechStats.of(spinner("JunkRotor", "JunkHoverStabilizer")).spin) < math.abs(free.spin) / 2)
local without = MechStats.of(spinner("JunkRotor"), { true, true, true, false })
assert(pushes(without) == "0 0 0 0" and without.spin == 0, "A lost thruster stops pushing")

-- Floating mechs drift, and a stabilizer takes some of it away. Anything else on the ground stops the drift.
local drifting = free.hold
local steadied = MechStats.of(spinner("JunkRotor", "JunkHoverStabilizer")).hold
assert(drifting < steadied and steadied < 1 and starter.hold == 1 and stuck.hold == 1)
assert(MechStats.of(spinner("JunkLeg", "JunkHoverStabilizer")).hold == 1, "Legs don't drift")
local rotors: BuildRules.Build = {
	{ id = "JunkFrame" },
	{ id = "JunkRotor", parent = 1, snap = 6 },
	{ id = "JunkRotor", parent = 1, snap = 2 },
	{ id = "JunkLeg", parent = 1, snap = 3 },
}
assert(MechStats.of(rotors).hold == 1 and MechStats.of(rotors, { true, true, true, false }).hold == drifting)

-- Tracks are 20% harder to push, and 30% more with Anchor. A second one with it adds nothing, and losing the last one
-- ends it.
local tracks: BuildRules.Build = {
	{ id = "JunkFrame" },
	{ id = "JunkTrack", parent = 1, snap = 6 },
	{ id = "JunkTrack", parent = 1, snap = 2 },
}
assert(math.abs(1 / MechStats.of(tracks).hold - 0.56) < 1e-6)
assert(MechStats.of(tracks, { true, true, false }).hold == MechStats.of(tracks).hold)
assert(MechStats.of(tracks, { true, false, false }).hold == 1)

-- A spring hops about 15 studs without thrusters, but doesn't fly.
local springs: BuildRules.Build = {
	{ id = "JunkFrame" },
	{ id = "StreetLeg", parent = 1, snap = 6 },
	{ id = "JunkLeg", parent = 1, snap = 2 },
	{ id = "SalvageHoverStabilizer", parent = 1, snap = 3 },
}
local springy = MechStats.of(springs)
-- Legs now jump 20 studs on their own, as Robocraft's do, which is higher than a Spring's hop.
assert(math.abs(springy.jump ^ 2 / (2 * 196.2) - 20) < 0.5 and springy.fly == 0)
local lost = MechStats.of(springs, { true, false, true, true }).jump
assert(math.abs(lost ^ 2 / (2 * 196.2) - 20) < 0.5, "The leg that is left still jumps")

-- A balanced stabilizer turns the mech 10% faster while it is on.
local unbalanced = MechStats.of(springs, { true, true, true, false })
local plain = table.clone(springs)
plain[4] = { id = "JunkHoverStabilizer", parent = 1, snap = 3 }
assert(math.abs(springy.turnRate / MechStats.of(plain).turnRate - 1.1) < 1e-6 and unbalanced.turnRate > 0)
-- Reverse-joint legs jump highest, and lower with other movement parts or too much weight.
local function onLegs(left: string, right: string, load: number?): MechStats.Stats
	local legged: BuildRules.Build = {
		{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 },
		{ id = left, cell = { x = -1, y = -2, z = 0 }, face = 2 },
		{ id = right, cell = { x = 0, y = -2, z = 0 }, face = 2 },
	}
	for _ = 1, load or 0 do
		table.insert(legged, { id = "JunkRamPlate", cell = { x = 0, y = 0, z = -2 }, face = 5 })
	end
	return MechStats.of(legged)
end
local function high(stats: MechStats.Stats): number
	return stats.jump ^ 2 / (2 * 196.2)
end
local hopper = onLegs("JunkReverseLeg", "JunkReverseLeg")
assert(math.abs(high(hopper) - 35) < 1e-6 and hopper.fly == 0 and hopper.float == 0)
assert(math.abs(high(onLegs("RiotReverseLeg", "RiotReverseLeg")) - 49) < 1e-6, "A Leaper jumps 40% higher")
assert(math.abs(high(onLegs("JunkReverseLeg", "JunkLeg")) - 27.5) < 1e-6, "A mix jumps halfway between its legs")
assert(high(onLegs("JunkReverseLeg", "JunkReverseLeg", 6)) < 30, "A heavy mech jumps lower")
assert(math.abs(high(onLegs("JunkLeg", "JunkLeg")) - 20) < 1e-6, "Plain legs jump 20 studs")
assert(onLegs("JunkTrack", "JunkTrack").jump == 0 and onLegs("JunkWheel", "JunkWheel").jump == 0)

-- Quadruped legs hover after a jump and hold their ground, as long as they are at least half of what carries the mech.
local function standing(...: string): MechStats.Stats
	local stand: BuildRules.Build = { { id = "JunkFrame" } }
	for index, id in { ... } do
		table.insert(stand, { id = id, parent = 1, snap = index + 1 })
	end
	return MechStats.of(stand)
end
local quads = standing("JunkQuadLeg", "JunkQuadLeg", "JunkQuadLeg", "JunkQuadLeg")
assert(quads.float == 4 and quads.hold == 1.25 and quads.jump > 0 and quads.jump < hopper.jump)
assert(standing("StreetQuadLeg", "StreetQuadLeg").float == 8, "A Floater hovers twice as long")
assert(standing("JunkQuadLeg", "JunkLeg").float == 4 and standing("JunkQuadLeg", "JunkLeg", "JunkLeg").float == 0)
-- Skating legs are fast and slippery on their wheels, and slow with full grip on foot.
local skater = onLegs("JunkSkateLeg", "JunkSkateLeg")
local rolling = assert(skater.skate, "Skating legs should skate")
assert(skater.speed == 113 and skater.hold == 1 and skater.climb == 0.7)
assert(rolling.speed == 250 and rolling.hold == 0.5 and rolling.climb == 0.3)
local racing = onLegs("RiotSkateLeg", "RiotSkateLeg")
assert(racing.speed == 113 and racing.skate and racing.skate.speed == 300, "A Racer is only faster on wheels")
assert(not onLegs("JunkSkateLeg", "JunkLeg").skate, "A leg without wheels can't skate along")
assert(not onLegs("JunkLeg", "JunkLeg").skate and not onLegs("JunkWheel", "JunkWheel").skate)
local rolled = assert(onLegs("JunkSkateLeg", "JunkWheel").skate, "Wheels can join in")
assert(rolled.speed == 250 and rolled.hold == 0.75)
-- Tracks keep a mech on the ground: no jump from legs or a Spring, only from thrusters.
assert(onLegs("JunkReverseLeg", "JunkTrack").jump == 0 and onLegs("StreetLeg", "JunkTrack").jump == 0)
local lifted = MechStats.of({
	{ id = "JunkFrame" },
	{ id = "JunkTrack", parent = 1, snap = 2 },
	{ id = "JunkThruster", parent = 1, snap = 6 },
})
assert(lifted.jump > 0 and lifted.fly > 0, "Thrusters should lift tracks")

-- A spider mech keeps its full speed until more than half of its legs are gone. Plain legs slow down with the first one.
local function losing(id: string, lost: number): (number, number)
	local crawler: BuildRules.Build = { { id = "JunkFrame" } }
	local left = { true }
	for index = 1, 4 do
		table.insert(crawler, { id = id, parent = 1, snap = index + 1 })
		table.insert(left, index > lost)
	end
	for _ = 1, 9 do
		table.insert(crawler, { id = "JunkRamPlate", parent = 1, snap = 5 })
		table.insert(left, true)
	end
	return MechStats.of(crawler).speed, MechStats.of(crawler, left).speed
end
local whole, after = losing("JunkSpiderLeg", 2)
assert(after >= whole, `Two of four spider legs should carry on at full speed, not {after} of {whole}`)
whole, after = losing("JunkSpiderLeg", 3)
assert(after < whole, "One spider leg of four can't carry it all")

-- A tall mech on a narrow stance is top-heavy. The same one on a wide stance isn't.
local function tower(ahead: boolean): MechStats.Stats
	local tall: BuildRules.Build = {
		{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 },
		{ id = "JunkLeg", cell = { x = -1, y = -2, z = 0 }, face = 2 },
		{ id = "JunkLeg", cell = { x = 0, y = -2, z = 0 }, face = 2 },
	}
	for height = 1, 8 do
		table.insert(tall, { id = "JunkFrame", cell = { x = -1, y = 2 * height - 1, z = 0 }, face = 1 })
	end
	if ahead then
		table.insert(tall, { id = "JunkQuadLeg", cell = { x = 0, y = 0, z = -2 }, face = 5 })
	end
	return MechStats.of(tall)
end
local shaky = tower(false)
assert(shaky.balance < 1 and shaky.balance >= 0.6 and shaky.hold == shaky.balance, `Its balance is {shaky.balance}`)
assert(tower(true).balance > shaky.balance and starter.balance == 1 and stuck.balance == 1)
-- Rotors hold the whole mech 8 studs up wherever they sit. Legs, or legs mixed with rotors, stand on the ground.
local rotorsOnTop = MechStats.of({
	{ id = "JunkFrame" },
	{ id = "JunkFrame", parent = 1, snap = 6 },
	{ id = "JunkFrame", parent = 1, snap = 1 },
	{ id = "JunkRotor", parent = 3, snap = 1 },
	{ id = "JunkRotor", parent = 2, snap = 2 },
	{ id = "JunkCannon", parent = 1, snap = 3 },
})
assert(rotorsOnTop.weight <= rotorsOnTop.carry, "Two rotors carry this mech")
assert(rotorsOnTop.hoverGap == 8, `Rotors on top hold the mech {rotorsOnTop.hoverGap} studs up`)
-- Rotors float along with the body, so the box that may never dip into the ground holds them too.
local onRotors = MechStats.of({ { id = "JunkFrame" }, { id = "JunkRotor", parent = 1, snap = 6 } })
assert(
	onRotors.bodyLow.y < -10 and onRotors.bodyLow.y == onRotors.feetLow.y,
	`The body ends {onRotors.bodyLow.y - onRotors.feetLow.y} studs over its rotors`
)
-- A rotor that carries less than the mech weighs sits on the ground.
local sunk = {
	{ id = "JunkFrame" },
	{ id = "JunkFrame", parent = 1, snap = 6 },
	{ id = "JunkFrame", parent = 1, snap = 1 },
	{ id = "JunkRotor", parent = 3, snap = 1 },
	{ id = "JunkCannon", parent = 1, snap = 3 },
}
for _ = 1, 24 do
	table.insert(sunk, { id = "JunkRamPlate", parent = 1, snap = 4 })
end
local overloaded = MechStats.of(sunk)
assert(overloaded.weight > overloaded.carry and overloaded.hoverGap == 0, "An overloaded rotor sits on the ground")
assert(starter.hoverGap == 0, "Legs stand on the ground")
local mixed = with(function(build)
	build[8] = { id = "JunkRotor", parent = 3, cell = build[8].cell, face = build[8].face }
end)
assert(mixed.hoverGap == 0, "Legs mixed with rotors still stand on the ground")

-- Steering, as in Robocraft: wheels drive like a car, tracks like a tank, legs and fliers strafe.
assert(starter.steer == "strafe", "Legs walk any way")
assert(mixed.steer == "strafe", "A leg in the mix still walks any way")
local car = with(function(build)
	build[7] = { id = "JunkWheel", parent = 2, cell = build[7].cell, face = build[7].face }
	build[8] = { id = "JunkWheel", parent = 3, cell = build[8].cell, face = build[8].face }
end)
assert(car.steer == "car", "Nothing but wheels drives like a car")
local tank = with(function(build)
	build[7] = { id = "JunkWheel", parent = 2, cell = build[7].cell, face = build[7].face }
	build[8] = { id = "JunkTrack", parent = 3, cell = build[8].cell, face = build[8].face }
end)
assert(tank.steer == "tank", "Tracks turn like a tank")
assert(stuck.steer == "strafe")
-- A mech on legs crouches, and rotors on it change nothing: it stands on its legs as before. Wheels don't crouch.
assert(starter.crouch and mixed.crouch and not car.crouch and not stuck.crouch)

-- Stance: a walker's feet are close together for how high its weight is, and a car's are far apart. A taller walker has
-- less, and one with its feet further apart has more.
local BotBuilds = require("../src/server/BotBuilds")
assert(MechStats.of(BotBuilds.list[1]).stance < 0.5, "A walker is easy to knock over")
assert(MechStats.of(BotBuilds.list[3]).stance > 1.5, "A car is hard to knock over")
local taller = with(function(build)
	table.insert(build, { id = "JunkFrame", parent = 4, cell = { x = -1, y = 3, z = 0 }, face = 1 })
end)
assert(taller.stance < starter.stance, `A taller mech is easier to knock over: {taller.stance}, {starter.stance}`)

print(
	"ok: steering, drift, anchor, thrusters, spinning, speed, weight, turning, lost movement parts and the load test mech"
)
