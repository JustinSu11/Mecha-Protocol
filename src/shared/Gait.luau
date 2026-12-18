--!strict
-- How legs swing and wheels turn as a mech moves. Looks only: it never changes speed, hits or balance.
local Gait = {}

-- The furthest a leg swings from straight down, in radians.
local SWING = math.rad(24)
-- Below this speed a leg swings less, so a mech comes to rest with its feet together.
local FULL_SWING_SPEED = 20

-- How far a mech walks in one full cycle, so the feet roughly keep up with the ground.
function Gait.stride(legLength: number): number
	return 4 * legLength * math.sin(SWING)
end

-- The angle of a leg after the mech has walked `distance`. `order` is 1 for its first leg, 2 for the next and so on,
-- and every other leg swings the opposite way.
function Gait.legAngle(distance: number, speed: number, legLength: number, order: number): number
	local phase = distance / Gait.stride(legLength) * 2 * math.pi + order * math.pi
	return math.sin(phase) * SWING * math.min(speed / FULL_SWING_SPEED, 1)
end

-- The angle of a wheel after rolling `distance`.
function Gait.wheelAngle(distance: number, diameter: number): number
	return distance / (diameter / 2) % (2 * math.pi)
end

return Gait
