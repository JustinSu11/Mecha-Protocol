--!strict
-- How legs step and wheels turn as a mech moves. Looks only: it never changes speed, hits or balance.
local Pace = require("./Pace")

local Gait = {}

-- How far a foot lands in front of its hip, how high it lifts, and how far it tucks up in the air.
-- All three are shares of the leg's length.
Gait.STEP = 0.36
Gait.LIFT = 0.18
Gait.TUCK = 0.12
-- How far a mech's body drops when a foot lands, as a share of the leg's length, and how far it leans toward that
-- foot, in radians. Both are for a walking step.
Gait.DIP = 0.07
Gait.LEAN = math.rad(2)
-- The body also lags behind when its mech speeds up, stops or gets shoved, like a load on springs. This is how far it
-- would lean, in radians, if the mech changed its speed by 1 stud a second all at once, and the most it ever leans.
Gait.SWAY = math.rad(9) / 60 / Pace
Gait.MOST_LEAN = math.rad(8)
-- The body bounces like a weight on a spring: how fast it swings, in radians per second, and how quickly that dies
-- down, where 1 would stop it without a single swing back. A mech with a `heft` over 1 swings slower, as a heavier
-- weight on the same spring would.
local BOUNCE, DAMPING = 12, 0.5
-- The share of a step that a foot spends on the ground. Over half, so a walking mech always has a foot down.
Gait.DUTY = 0.6
-- A mech that would take more full cycles than this in a second breaks into a run, as animals do: its feet spend less of
-- each step on the ground, so it goes further with every step instead of stepping faster. This is the least they do.
Gait.BRISK = 1.25
local LEAST_DUTY = 1 / 4
-- Legs that go out to the side, such as spider legs, move like the ones in Mech Revolution, traced from video, but reach
-- less far. Lengths are shares of how high the hip is above the ground. `reach` is the furthest a foot gets from its hip,
-- and each leg takes a stroke as long as that allows. `stand` and `standAside` are how far out the feet stand in the
-- middle of a stroke, on the way ahead and to a side. `lift` is how high a foot goes, `bow` how far it swings out on its
-- way, and `least` the closest it comes to its hip in the air. `snap` is how much a leg stretches or folds early, as a
-- share of how much longer it is at one end of its stroke. `lag` is how far the back legs are behind the front ones they
-- step with, as a share of a cycle.
Gait.SPRAWL = {
	duty = 0.57,
	reach = 1.63,
	stand = 1.1,
	standAside = 1.02,
	lift = 0.97,
	bow = 0.21,
	least = 0.66,
	snap = 0.5,
	lag = 0.18,
}
-- How far a foot tips, in radians: toes up when the heel lands and heel up when it pushes off.
local ROLL = math.rad(25)
-- The foot is flat between these shares of its time on the ground.
local FLAT_FROM, FLAT_UNTIL = 0.25, 0.7
-- The most a leg slides out, as a share of its length, to keep a foot planted at the end of a long step.
local STRETCH = 0.06
-- The gap that is left between two feet that pass close to each other, in studs, and the shortest steps legs take to
-- stay clear of each other, as a share of a full one. Shorter ones would look like trembling.
local SPARE, SHORTEST = 1, 0.4
-- The furthest a pilot's leg swings from straight down, in radians.
local SWING = math.rad(24)
-- Below this speed a pilot's leg swings less, so they come to rest with their feet together.
local FULL_SWING_SPEED = 20 * Pace
-- How far the view moves when the ground shakes right next to it, and how far away that can still be felt, in studs.
local BIGGEST_SHAKE = 1
local SHAKE_REACH = 300

-- How far a mech walks in one full cycle. Its feet stand still on the ground while they carry it.
function Gait.stride(legLength: number, duty: number?): number
	return 2 * Gait.STEP * legLength / (duty or Gait.DUTY)
end

-- The share of a step that feet spend on the ground at a speed at which the mech would walk this many `cycles` a second.
-- `duty` is that share while it walks, and `most` how many cycles it takes before it runs.
function Gait.hurry(cycles: number, duty: number, most: number): number
	return duty * math.clamp(most / cycles, LEAST_DUTY / duty, 1)
end

-- The angle of a pilot's leg after their mech has walked `distance`. `order` is 1 for the first leg, 2 for the next
-- and so on, and every other leg swings the opposite way.
function Gait.legAngle(distance: number, speed: number, legLength: number, order: number): number
	local phase = distance / Gait.stride(legLength) * 2 * math.pi + order * math.pi
	return math.sin(phase) * SWING * math.min(speed / FULL_SWING_SPEED, 1)
end

-- How far a leg is through its step, from 0 to 1, after the mech has walked this many full cycles. Every other leg is
-- half a step behind.
function Gait.phase(cycles: number, order: number): number
	return (cycles + order / 2) % 1
end

-- The share of a full step that two legs can take without hitting each other while they swing opposite ways. `along` is
-- how far apart their feet rest in the direction they walk and `aside` how far across it. `long` and `wide` are the
-- size of a foot in those two directions.
function Gait.room(along: number, aside: number, long: number, wide: number, legLength: number): number
	-- Feet that pass with no room at all count as hitting, so rounding can't change the stride on an exact diagonal.
	if aside >= wide + 0.001 then
		return 1
	end
	return math.clamp((along - long - SPARE) / 2 / (Gait.STEP * legLength), SHORTEST, 1)
end

local function ease(share: number): number
	return share * share * (3 - 2 * share)
end

-- Where a foot is at `phase` of its step. Returns how far it is ahead of the hip, from 1 to -1 of `STEP`, how high it
-- is, from 0 to 1 of `LIFT`, and how far its toes point up, in radians.
-- A step starts when the heel lands. The foot stays on the ground and carries the mech, rolls onto its toes, lifts off
-- slowly, swings forward and comes down fast.
function Gait.step(phase: number, onGround: number?): (number, number, number)
	local duty = onGround or Gait.DUTY
	if phase < duty then
		local done = phase / duty
		local roll = 0
		if done < FLAT_FROM then
			roll = ROLL * (1 - ease(done / FLAT_FROM))
		elseif done > FLAT_UNTIL then
			roll = -ROLL * ease((done - FLAT_UNTIL) / (1 - FLAT_UNTIL))
		end
		return 1 - 2 * done, 0, roll
	end
	local done = (phase - duty) / (1 - duty)
	-- Leaves and lands at the speed of the ground, so the foot never skids.
	local slope = -2 * (1 - duty) / duty
	local square, cube = done * done, done * done * done
	local reach = 6 * square - 4 * cube - 1 + (2 * cube - 3 * square + done) * slope
	return reach, math.sin(math.pi * square), ROLL * (2 * ease(done) - 1)
end

-- Where the foot of a leg that goes out to the side is while it is in the air, besides what `step` says. `folds` is how
-- much shorter the leg is when it lands than when it lifts, below 0 when it is longer. Returns how high the foot is and
-- how much further from the hip the leg stretches, in the same unit as `folds` and `hip`, how high the hip is. Last is
-- how far it swings aside, around the way it steps. `duty` is the share of a step that the foot is on the ground.
-- A back leg lifts stretched out, swings wide and folds in. A front leg lifts folded, tucks in and kicks out.
function Gait.sprawl(phase: number, folds: number, hip: number, duty: number): (number, number, number)
	local sprawl = Gait.SPRAWL
	if phase < duty then
		return 0, 0, 0
	end
	local done = (phase - duty) / (1 - duty)
	-- A mech that walks to the side folds and stretches its legs so far that they would snap. So that is spread over the whole
	-- step, and the foot goes up and down slower where it is close to the hip, and a little less high.
	local far = math.clamp(math.abs(folds) / hip - 0.5, 0, 0.7) * math.sign(folds)
	local up = math.sin(math.pi * (done + far * done * (1 - done))) * (1 - 0.3 * math.abs(far))
	local early = sprawl.snap * math.clamp(folds, -hip / 2, hip / 2) * math.sin(2 * math.pi * done)
	return sprawl.lift * hip * up, early, sprawl.bow * hip * math.sin(math.pi * done)
end

-- How far from its hip a leg can put its ankle when it slides all the way out.
function Gait.longest(thigh: number, shin: number): number
	return (thigh + shin) * (1 + STRETCH)
end

-- How a leg folds to put its ankle `distance` from its hip. Returns the angle between the thigh and the line from hip
-- to ankle, in radians, and how far the leg has to slide out like a piston when the ankle is out of reach.
function Gait.bend(distance: number, thigh: number, shin: number): (number, number)
	local full = thigh + shin
	if distance >= full then
		return 0, math.min(distance - full, STRETCH * full)
	end
	local cos = (thigh * thigh + distance * distance - shin * shin) / (2 * thigh * math.max(distance, 1e-3))
	return math.acos(math.clamp(cos, -1, 1)), 0
end

-- Where a bouncing body is `seconds` later, and how fast it moves then. `offset` is how far it is from rest.
function Gait.settle(offset: number, speed: number, seconds: number, heft: number): (number, number)
	local fade = DAMPING * BOUNCE / heft
	local swing = BOUNCE / heft * math.sqrt(1 - DAMPING * DAMPING)
	local decay = math.exp(-fade * seconds)
	local cos, sin = math.cos(swing * seconds), math.sin(swing * seconds)
	local push = (speed + fade * offset) / swing
	return decay * (offset * cos + push * sin), decay * (speed * cos - (swing * offset + fade * push) * sin)
end

-- How fast a body at rest has to start moving to get `peak` away from rest before it swings back.
function Gait.kick(peak: number, heft: number): number
	local fade = DAMPING * BOUNCE / heft
	local swing = BOUNCE / heft * math.sqrt(1 - DAMPING * DAMPING)
	local turnsAt = math.atan2(swing, fade) / swing
	return peak * swing / (math.exp(-fade * turnsAt) * math.sin(swing * turnsAt))
end

-- How far shaking ground moves the view of someone `distance` studs away. Only a charging gun shakes the ground.
function Gait.shake(distance: number): number
	return BIGGEST_SHAKE * math.max(1 - distance / SHAKE_REACH, 0) ^ 2
end

-- The angle of a wheel after rolling `distance`.
function Gait.wheelAngle(distance: number, diameter: number): number
	return distance / (diameter / 2) % (2 * math.pi)
end

return Gait
