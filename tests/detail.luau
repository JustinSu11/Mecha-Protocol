--!strict
local Detail = require("../src/shared/Detail")

assert(Detail.interval(0) == 0 and Detail.interval(320) == 0, "A pilot's own mech moves every frame")
assert(Detail.interval(1499) ~= nil and Detail.interval(1500) == nil, "Nothing animates past 1,500 studs")
local last = 0
for distance = 0, 1499, 50 do
	local every = Detail.interval(distance)
	assert(every and every >= last, `A mech {distance} studs away moves more often than a closer one`)
	last = every
end
assert(Detail.wake(0, false, false) == "Full" and Detail.wake(399, false, false) == "Full")
assert(Detail.wake(400, false, false) == "Light" and Detail.wake(0, true, false) == "Light")
assert(Detail.wake(800, false, false) == nil and Detail.wake(0, false, true) == nil)
-- An effect that already shows stays a little longer, so a mech at the edge doesn't restart it all the time.
assert(Detail.wake(429, false, false, "Full") == "Full" and Detail.wake(430, false, false, "Full") == "Light")
assert(Detail.wake(401, false, false, "Light") == "Light" and Detail.wake(399, false, false, "Light") == "Full")
assert(Detail.wake(829, false, false, "Light") == "Light" and Detail.wake(830, false, false, "Light") == nil)
assert(Detail.wake(0, true, false, "Full") == "Light" and Detail.wake(0, false, true, "Full") == nil)

-- Grade effects rise with tall blocks and stay put on low ones.
assert(Detail.wakeLift(4) == 0 and Detail.wakeLift(13) == 0 and Detail.wakeLift(50) == 18.5)

-- Map pieces switch at 500 studs and back at 450, or at their own distances.
assert(not Detail.isFar(499, false, nil, nil) and Detail.isFar(500, false, nil, nil))
assert(Detail.isFar(450, true, nil, nil) and not Detail.isFar(449, true, nil, nil))
assert(Detail.isFar(1400, false, 1400, 1300) and not Detail.isFar(1399, false, 1400, 1300))
assert(Detail.isFar(1300, true, 1400, 1300) and not Detail.isFar(1299, true, 1400, 1300))
-- A piece that only sets a short distance must not flicker between the two.
assert(Detail.isFar(300, false, 300, nil) and Detail.isFar(300, true, 300, nil))
print("ok: nearby mechs every frame, distant ones less often, and none past the limit")
