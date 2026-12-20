--!strict
local Gait = require("../src/shared/Gait")

local LEG = 48
local stride = Gait.stride(LEG)
assert(math.abs(Gait.stride(50) - 60) < 0.5, "A leg of 50 studs covers 60 studs in a full cycle")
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

-- A step: the foot stands on the ground while it carries the mech, then lifts, swings forward and lands.
local STEPS = 2000
local landed, lifted, highestAt, highest = 0, 0, 0, 0
local lastReach, lastLift, lastRoll = Gait.step((STEPS - 1) / STEPS)
for look = 0, STEPS - 1 do
	local phase = look / STEPS
	local reach, lift, roll = Gait.step(phase)
	assert(lift >= 0 and lift <= 1, "A foot went through the ground or over its top height")
	assert(math.abs(reach) < 1.1, `A foot reached {reach} steps from its hip`)
	-- The first look is where the swing ends and the next step starts.
	assert(math.abs(reach - lastReach) < 0.01, `The foot jumped at {phase}`)
	assert(math.abs(lift - lastLift) < 0.01 and math.abs(roll - lastRoll) < 0.01, `The foot jumped at {phase}`)
	if lift == 0 and lastLift > 0 then
		landed += 1
		assert(math.abs(reach - 1) < 0.01 and roll > 0, "A foot should land out in front, heel first")
	elseif lift > 0 and lastLift == 0 then
		lifted += 1
		assert(math.abs(reach + 1) < 0.01 and roll < 0, "A foot should lift off behind, toes last")
	end
	if lift == 0 and lastLift == 0 then
		assert(reach < lastReach, "A foot on the ground should fall behind as the mech walks on")
	end
	if lift > highest then
		highest, highestAt = lift, phase
	end
	-- Every other leg is half a step behind, so one foot is always down.
	local _, other = Gait.step((phase + 0.5) % 1)
	assert(lift == 0 or other == 0, `Both feet were in the air at {phase}`)
	lastReach, lastLift, lastRoll = reach, lift, roll
end
assert(landed == 1 and lifted == 1, "A foot should lift and land once in every step")
local liftedAt = 0.6
assert(highest > 0.99 and highestAt > (1 + liftedAt) / 2, "A foot should rise slowly and come down fast")
local middle = Gait.step(0.3)
local _, _, flat = Gait.step(0.3)
assert(math.abs(middle) < 1e-6 and flat == 0, "Halfway through its time on the ground, a foot is flat under its hip")

-- A foot on the ground stands still: it falls behind by exactly as far as the mech walks.
local early, late = Gait.step(0.1), Gait.step(0.4)
local walkedBetween = 0.3 * stride
assert(math.abs((early - late) * Gait.STEP * LEG - walkedBetween) < 1e-6, "A planted foot slid")
assert(math.abs(Gait.phase(3.25, 2) - 0.25) < 1e-9 and Gait.phase(0, 1) == 0.5)
-- Legs next to each other take full steps. Legs in a line take shorter ones, but never tiny ones.
assert(Gait.room(0, 28, 16, 12, LEG) == 1 and Gait.room(200, 0, 12, 16, LEG) == 1)
local close = Gait.room(28, 0, 12, 16, LEG)
assert(close < 1 and 28 - 2 * close * Gait.STEP * LEG > 12, "Feet in a line should stay clear of each other")
assert(Gait.room(5, 0, 12, 16, LEG) == 0.4)
-- Walking on an exact 3:4 diagonal, rounding puts the feet a hair to either side of just passing.
for _, off in { -1e-6, 0, 1e-6 } do
	assert(Gait.room(22.4, 16.8 + off, 16.8, 16.8, 24) == 0.4, "The stride changes on a constant heading")
end
assert(Gait.room(22.4, 16.79, 16.8, 16.8, 24) == 0.4 and Gait.room(22.4, 16.81, 16.8, 16.8, 24) == 1)

-- A leg folds so that its thigh and shin meet at the knee.
for _, distance in { 10, 25, 39.9 } do
	local angle, slide = Gait.bend(distance, 24, 16)
	local kneeX, kneeY = 24 * math.sin(angle), 24 * math.cos(angle)
	assert(slide == 0 and math.abs(math.sqrt(kneeX ^ 2 + (distance - kneeY) ^ 2) - 16) < 1e-6, "The knee came apart")
end
local straight, none = Gait.bend(40, 24, 16)
assert(straight == 0 and none == 0, "A leg at full reach should be straight")
local _, some = Gait.bend(41, 24, 16)
local _, most = Gait.bend(60, 24, 16)
assert(math.abs(some - 1) < 1e-9 and math.abs(most - 2.4) < 1e-9, "A leg slides out, but only so far")

-- A body that gets kicked drops as far as it was meant to, swings back past rest once and settles.
local offset, speed = 0, -Gait.kick(3.5, 1)
local lowest, highest, lowestAt = 0, 0, 0
for look = 1, 2000 do
	offset, speed = Gait.settle(offset, speed, 1 / 1000, 1)
	if offset < lowest then
		lowest, lowestAt = offset, look / 1000
	end
	highest = math.max(highest, offset)
end
assert(math.abs(lowest + 3.5) < 1e-3 and lowestAt < 0.2, `The body dropped {-lowest} studs after {lowestAt} seconds`)
assert(highest > 0.3 and highest < 1, `The body swung {highest} studs back up`)
assert(math.abs(offset) < 1e-3 and math.abs(speed) < 1e-2, "The body should come to rest within 2 seconds")
-- However often the game looks, the body is in the same place.
local oneOffset, oneSpeed = Gait.settle(2, -30, 0.1, 1)
local manyOffset, manySpeed = 2, -30
for _ = 1, 50 do
	manyOffset, manySpeed = Gait.settle(manyOffset, manySpeed, 0.002, 1)
end
assert(
	math.abs(oneOffset - manyOffset) < 1e-9 and math.abs(oneSpeed - manySpeed) < 1e-9,
	"The bounce depends on the frame rate"
)
local stillOffset, stillSpeed = Gait.settle(0, 0, 0.5, 1)
assert(stillOffset == 0 and stillSpeed == 0, "A body at rest should stay there")
-- A mech with more heft drops just as far as it was meant to, only later.
local heavy, heavySpeed = 0, -Gait.kick(3.5, 1.5)
local heavyLowest, heavyAt = 0, 0
for look = 1, 2000 do
	heavy, heavySpeed = Gait.settle(heavy, heavySpeed, 1 / 1000, 1.5)
	if heavy < heavyLowest then
		heavyLowest, heavyAt = heavy, look / 1000
	end
end
assert(math.abs(heavyLowest + 3.5) < 1e-3 and math.abs(heavyAt - lowestAt * 1.5) < 2e-3, "Heft should slow the bounce")

-- A leg in the usual proportions keeps its foot planted for the whole step: knee halfway up, ankle at 14% and a foot
-- 32% as long as the leg is tall. The foot tips around its lowest edge.
local KNEE, ANKLE, HALF_FOOT = 0.5, 0.14, 0.16
for look = 0, STEPS - 1 do
	local reach, lift, roll = Gait.step(look / STEPS)
	local ahead = Gait.STEP * reach - ANKLE * math.sin(roll)
	local up = Gait.LIFT * lift + HALF_FOOT * math.sin(math.abs(roll)) + ANKLE * math.cos(roll)
	local distance = math.sqrt(ahead ^ 2 + (1 - up) ^ 2)
	local _, slide = Gait.bend(distance, 1 - KNEE, KNEE - ANKLE)
	assert(distance - (1 - ANKLE) - slide < 1e-9, `The foot was out of reach at {look / STEPS}`)
end
assert(Gait.shake(0) == 1 and Gait.shake(300) == 0 and Gait.shake(5000) == 0)
assert(Gait.shake(50) > Gait.shake(140) and Gait.shake(140) > 0, "Closer shaking should be stronger")
print("ok: steps, planted feet, knees, shaking, opposite legs, swing limit, full cycles, standing still and wheels")
