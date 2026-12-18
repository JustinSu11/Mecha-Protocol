--!strict
local Charge = require("../src/shared/Charge")
local Parts = require("../src/shared/Parts")

-- Holding the trigger, 8 times a second so the times are exact.
local state: Charge.State? = nil
local firedAt: number? = nil
for step = 0, 40 do
	local fires: boolean
	state, fires = Charge.hold(state, step / 8, 1.5, 1)
	if fires then
		firedAt = step / 8
		break
	end
end
assert(firedAt == 1.5, "It should fire once it is fully charged")

-- Letting go starts over, but one late message doesn't.
local started = Charge.hold(nil, 10, 1.5, 1)
local late = Charge.hold(started, 10.25, 1.5, 1)
assert(late.since == 10, "A late message lost the charge")
assert(Charge.isHeld(late, 10.5) and not Charge.isHeld(late, 11))
local again, fires = Charge.hold(late, 12, 1.5, 1)
assert(again.since == 12 and not fires, "It kept charging after the trigger was let go")

-- A quick second press starts over too, however soon it comes.
local pressed, early = Charge.hold(Charge.hold(nil, 20, 0.25, 1), 20.25, 0.25, 2)
assert(pressed.since == 20.25 and not early, "A new press kept the old charge")

-- The World-Breaker is the only gun that charges. It fires as often as the other cannons, charge included.
for id, part in Parts.list do
	local gun = part.gun
	assert((gun ~= nil and gun.charge ~= nil) == (id == "ForbiddenCannon"), `{id} has the wrong charge`)
end
local breaker, god = Parts.list.ForbiddenCannon.gun, Parts.list.GodCannon.gun
assert(breaker and god and breaker.charge and breaker.charge + breaker.cooldown == god.cooldown)
assert(breaker.damage > god.damage and breaker.range == god.range)
print("ok: full charges, letting go, late messages and the World-Breaker")
