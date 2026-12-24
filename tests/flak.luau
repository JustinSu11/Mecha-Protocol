--!strict
local Flak = require("../src/shared/Flak")
local Parts = require("../src/shared/Parts")

-- A hop on a Spring doesn't make a mech a target, and a jump on reverse-joint legs or flying does.
assert(not Flak.isAirborne(15) and not Flak.isAirborne(25) and Flak.isAirborne(25.1))

-- A shell bursts where it comes closest to the mech, and flies past one that is too far to the side.
assert(Flak.fuse(500, 40, 2500, 60) == 500 and Flak.fuse(500, 61, 2500, 60) == nil)
-- It also bursts on one just behind a wall it hit, or just behind the gun, but not on one far behind either.
assert(Flak.fuse(830, 10, 800, 60) == 800 and Flak.fuse(900, 10, 800, 60) == nil)
assert(Flak.fuse(-30, 10, 800, 60) == 0 and Flak.fuse(-90, 10, 800, 60) == nil)

-- A shell goes off within 50 studs of a mech in the air, and its burst reaches 85.
local flak = Parts.list.JunkFlak.gun
assert(flak and flak.flak == 85 and math.abs(flak.flak * Flak.TRIGGER - 50) < 1e-6)
-- Against a mech on the ground, a set of four is weaker than four of any other gun. A mech in the air is what it is for.
local function fourOf(gun: Parts.Gun): number
	return gun.damage * (gun.pellets or 1) / gun.cooldown / gun.alone
end
for id, part in Parts.list do
	local gun = part.gun
	if gun and not gun.mend and part.grade == 1 and id ~= "JunkFlak" then
		assert(fourOf(flak) < fourOf(gun), `Flak beats {id} on the ground`)
	end
end
assert(flak.range == 3000, "Flak has to reach a mech that flies high")
local wide = Parts.list.SalvageFlak.gun
assert(wide and wide.flak == 128)
print("ok: flak bursts near mechs in the air and is weak on the ground")

-- Flak that keeps hitting hits harder: 50% more per burst that landed within 1.5 s of the last, up to six times.
local stack: Flak.Stack? = nil
assert(Flak.boost(Flak.steps(stack, 0)) == 1, "The first burst deals its usual damage")
stack = Flak.landed(stack, 0)
assert(math.abs(Flak.boost(Flak.steps(stack, 0.6)) - 1.5) < 1e-9, "The second 50% more")
for t = 1, 10 do
	stack = Flak.landed(stack, t * 0.6)
end
assert(math.abs(Flak.boost(Flak.steps(stack, 6.5)) - 4) < 1e-9, "Never more than six steps")
assert(Flak.boost(Flak.steps(stack, 6 + 1.6)) == 1, "A pause of more than 1.5 s starts again")
print("ok: flak stacks on bursts that keep landing")

-- Each target has its own stack: seven bursts on seven different mechs all deal their usual damage.
local stacks: { [string]: Flak.Stack } = {}
for t = 1, 7 do
	local target = `mech{t}`
	assert(Flak.boost(Flak.steps(stacks[target], t * 0.6)) == 1, `the first burst on {target} deals its usual damage`)
	Flak.record(stacks, { [target] = true }, t * 0.6)
end
assert(math.abs(Flak.boost(Flak.steps(stacks.mech7, 4.5)) - 1.5) < 1e-9, "a second burst on the same mech stacks")
Flak.record(stacks, { mech7 = true }, 4.5)
assert(stacks.mech1 == nil, "stacks that ran out are forgotten")
print("ok: flak stacks per target")
