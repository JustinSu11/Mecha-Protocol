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
print("ok: opposite legs, swing limit, full cycles, standing still and wheels")
