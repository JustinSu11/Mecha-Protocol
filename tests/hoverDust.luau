-- Checks that hover pads blow dust outward all around, less from higher up, and a little while they float on the spot.
local HoverAir = require("../src/shared/HoverAir")
local Parts = require("../src/shared/Parts")

-- A mech on nothing but pads starts 8 studs up and rises to 40.
assert(HoverAir.strength(8, 238) == 1 and HoverAir.strength(2, 238) == 1, "Low pads blow as hard as they can")
assert(HoverAir.strength(40, 238) == 0 and HoverAir.strength(60, 0) == 0, "From 40 studs up no dust flies")
local last = 1
for gap = 9, 40 do
	local now = HoverAir.strength(gap, 238)
	assert(now < last, `The air is weaker {gap} studs up`)
	last = now
end
assert(HoverAir.strength(8, 0) == 0.5, "A mech that floats on the spot blows half as much")
assert(HoverAir.strength(8, 238) > HoverAir.strength(8, 10), "A moving mech blows more")

-- 40 puffs, less than one second of dust, leave no side of the pad without any.
local width = Parts.list.JunkHoverPad.size[1]
local sides: { [number]: number } = {}
for index = 1, 40 do
	local x, z = HoverAir.spot(index, width)
	local out = math.sqrt(x * x + z * z)
	assert(out > width / 2 and out < width, `A puff starts {out} studs from the middle of a pad {width} studs wide`)
	local side = math.floor((math.atan2(z, x) + math.pi) / (2 * math.pi) * 8) % 8
	sides[side] = (sides[side] or 0) + 1
end
for side = 0, 7 do
	assert((sides[side] or 0) >= 3, `Side {side} of the pad gets dust`)
end
print("ok: hover pads blow dust outward all around, less from higher up")
