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
print("ok: nearby mechs every frame, distant ones less often, and none past the limit")
