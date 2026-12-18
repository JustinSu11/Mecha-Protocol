--!strict
local FightFeel = require("../src/shared/FightFeel")

-- Getting hit flashes, harder for bigger hits, and never close to solid red.
assert(FightFeel.flash(0) == 0 and FightFeel.flash(-0.2) == 0, "Repairs must not flash")
assert(FightFeel.flash(0.001) >= 0.25, "A scratch has to show")
assert(FightFeel.flash(0.1) > FightFeel.flash(0.02))
assert(FightFeel.flash(1) == 0.7 and FightFeel.flash(0.5) == 0.7)

-- A flash is gone in well under a second.
assert(FightFeel.fade(0.7, 0) == 0.7)
assert(FightFeel.fade(0.7, 0.3) > 0 and FightFeel.fade(0.7, 0.3) < 0.7)
assert(FightFeel.fade(0.7, 0.6) < 1e-9 and FightFeel.fade(0.25, 5) == 0)

-- The pulse only runs between the danger line and the explosion.
assert(FightFeel.pulse(1, 0) == 0 and FightFeel.pulse(0.41, 0.3) == 0)
assert(FightFeel.pulse(0.25, 0.3) == 0, "An exploded mech keeps no warning on screen")
for step = 0, 40 do
	local strength = FightFeel.pulse(0.3, step / 10)
	assert(strength >= 0.12 - 1e-9 and strength <= 0.24 + 1e-9, "The pulse left its range")
end
assert(FightFeel.pulse(0.4, 0) > 0, "The pulse starts at the danger line")
assert(FightFeel.pulse(0.3, 0) ~= FightFeel.pulse(0.3, 0.3), "The pulse has to move")
print("ok: hit flashes fade and the low Power pulse stays in range")
