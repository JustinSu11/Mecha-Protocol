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

-- Three cannons charge, and the World-Breaker is one of them. They fire as often as a plain cannon, charge included.
-- Missiles charge too, to lock on. `tests/seek.luau` checks those.
local plain = Parts.list.JunkCannon.gun
assert(plain)
local charging = 0
for id, part in Parts.list do
	local gun = part.gun
	if gun and gun.charge and Parts.jobs[id] ~= "Missile" then
		charging += if Parts.first[id] == id then 1 else 0
		assert(
			Parts.jobs[id] == "Cannon" and math.abs(gun.charge + gun.cooldown - plain.cooldown) < 1e-9,
			`{id} fires too often`
		)
		-- A charger reaches 30% further and hits as hard as a plain cannon of its grade.
		local strength = 1 + 0.05 * (part.grade - 1)
		assert(math.abs(gun.damage - plain.damage * strength) < 1e-6 and gun.range == math.round(plain.range * 1.3), id)
	end
end
assert(charging == 3 and Parts.list.ForbiddenCannon.gun and Parts.list.ForbiddenCannon.gun.charge == 0.9)
print("ok: full charges, letting go, late messages and the World-Breaker")
