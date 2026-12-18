--!strict
local Gait = require("../src/shared/Gait")

local LEG = 48
local stride = Gait.stride(LEG)
local widest = 0
for step = 0, 1000 do
	local distance = stride * step / 1000
	local first, second = Gait.legAngle(distance, 60, LEG, 1), Gait.legAngle(distance, 60, LEG, 2)
	assert(math.abs(first + second) < 1e-6, "Two legs should swing opposite ways")
	widest = math.max(widest, math.abs(first))
end
assert(math.abs(widest - math.rad(24)) < 1e-3)
local start, finish = Gait.legAngle(0, 60, LEG, 1), Gait.legAngle(stride, 60, LEG, 1)
assert(math.abs(start - finish) < 1e-6, "A cycle should end where it started")
assert(Gait.legAngle(stride / 4, 0, LEG, 1) == 0, "A standing mech keeps its feet together")
assert(math.abs(Gait.wheelAngle(10 * math.pi, 20) - math.pi) < 1e-6, "Half the rim is half a turn")

-- Two feet land in every cycle, however often the game looks, and each lands when its leg is at its widest.
for _, looks in { 4, 60, 997 } do
	local landed = 0
	for look = 1, looks do
		landed += Gait.footfalls(stride * 10 * (look - 1) / looks, stride * 10 * look / looks, LEG)
	end
	assert(landed == 20, `{landed} steps in 10 cycles`)
end
assert(Gait.footfalls(stride * 0.24, stride * 0.26, LEG) == 1 and Gait.footfalls(stride * 0.26, stride * 0.7, LEG) == 0)
assert(Gait.footfalls(50, 50, LEG) == 0, "A standing mech took a step")
assert(Gait.shake(0) == 1 and Gait.shake(300) == 0 and Gait.shake(5000) == 0)
assert(Gait.shake(50) > Gait.shake(140) and Gait.shake(140) > 0, "Closer steps should shake more")
print("ok: footfalls, shaking, opposite legs, swing limit, full cycles, standing still and wheels")
