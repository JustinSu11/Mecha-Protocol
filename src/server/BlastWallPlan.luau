--!strict
-- How the walls around a lift stand: see BlastWalls.luau.
local Plan = {}

export type Side = { x: number, z: number, turn: number, long: number }

-- How much higher than the tallest mech on the lift the walls stand, and how low they can be, in studs.
local OVER = 15
local LOWEST = 90

-- How far the walls come out of the ground. `most` is how tall they are.
function Plan.rise(tallest: number, most: number): number
	return math.min(math.max(tallest + OVER, LOWEST), most)
end

-- The four walls around a lift that reaches `across` and `along` from its middle. Each one runs past the end of the next,
-- so the corners are closed. `turn` faces the wall's front away from the lift.
function Plan.sides(across: number, along: number, thick: number): { Side }
	local half = thick / 2
	return {
		{ x = half, z = -along - half, turn = 0, long = across * 2 + thick },
		{ x = across + half, z = half, turn = -math.pi / 2, long = along * 2 + thick },
		{ x = -half, z = along + half, turn = math.pi, long = across * 2 + thick },
		{ x = -across - half, z = -half, turn = math.pi / 2, long = along * 2 + thick },
	}
end

return Plan
