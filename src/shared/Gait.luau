--!strict
-- How legs step and wheels turn as a mech moves. Looks only: it never changes speed, hits or balance.
local Gait = {}

-- How far a foot lands in front of its hip, how high it lifts, and how far it tucks up in the air.
-- All three are shares of the leg's length.
Gait.STEP = 0.45
Gait.LIFT = 0.18
Gait.TUCK = 0.12
-- The share of a step that a foot spends on the ground. Over half, so a mech always has a foot down.
local DUTY = 0.6
-- How far a foot tips, in radians: toes up when the heel lands and heel up when it pushes off.
local ROLL = math.rad(25)
-- The foot is flat between these shares of its time on the ground.
local FLAT_FROM, FLAT_UNTIL = 0.25, 0.7
-- The most a leg slides out, as a share of its length, to keep a foot planted at the end of a long step.
local STRETCH = 0.06
-- The furthest a pilot's leg swings from straight down, in radians.
local SWING = math.rad(24)
-- Below this speed a pilot's leg swings less, so they come to rest with their feet together.
local FULL_SWING_SPEED = 20
-- How far the view moves when the ground shakes right next to it, and how far away that can still be felt, in studs.
local BIGGEST_SHAKE = 1
local SHAKE_REACH = 300

-- How far a mech walks in one full cycle. Its feet stand still on the ground while they carry it.
function Gait.stride(legLength: number): number
	return 2 * Gait.STEP * legLength / DUTY
end

-- The angle of a pilot's leg after their mech has walked `distance`. `order` is 1 for the first leg, 2 for the next
-- and so on, and every other leg swings the opposite way.
function Gait.legAngle(distance: number, speed: number, legLength: number, order: number): number
	local phase = distance / Gait.stride(legLength) * 2 * math.pi + order * math.pi
	return math.sin(phase) * SWING * math.min(speed / FULL_SWING_SPEED, 1)
end

-- How far a leg is through its step, from 0 to 1, after the mech has walked `distance`. Every other leg is half a
-- step behind.
function Gait.phase(distance: number, legLength: number, order: number): number
	return (distance / Gait.stride(legLength) + order / 2) % 1
end

local function ease(share: number): number
	return share * share * (3 - 2 * share)
end

-- Where a foot is at `phase` of its step. Returns how far it is ahead of the hip, from 1 to -1 of `STEP`, how high it
-- is, from 0 to 1 of `LIFT`, and how far its toes point up, in radians.
-- A step starts when the heel lands. The foot stays on the ground and carries the mech, rolls onto its toes, lifts off
-- slowly, swings forward and comes down fast.
function Gait.step(phase: number): (number, number, number)
	if phase < DUTY then
		local done = phase / DUTY
		local roll = 0
		if done < FLAT_FROM then
			roll = ROLL * (1 - ease(done / FLAT_FROM))
		elseif done > FLAT_UNTIL then
			roll = -ROLL * ease((done - FLAT_UNTIL) / (1 - FLAT_UNTIL))
		end
		return 1 - 2 * done, 0, roll
	end
	local done = (phase - DUTY) / (1 - DUTY)
	-- Leaves and lands at the speed of the ground, so the foot never skids.
	local slope = -2 * (1 - DUTY) / DUTY
	local square, cube = done * done, done * done * done
	local reach = 6 * square - 4 * cube - 1 + (2 * cube - 3 * square + done) * slope
	return reach, math.sin(math.pi * square), ROLL * (2 * ease(done) - 1)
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

-- How far shaking ground moves the view of someone `distance` studs away. Only a charging gun shakes the ground.
function Gait.shake(distance: number): number
	return BIGGEST_SHAKE * math.max(1 - distance / SHAKE_REACH, 0) ^ 2
end

-- The angle of a wheel after rolling `distance`.
function Gait.wheelAngle(distance: number, diameter: number): number
	return distance / (diameter / 2) % (2 * math.pi)
end

return Gait
