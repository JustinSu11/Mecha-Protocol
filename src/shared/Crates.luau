--!strict
-- The crates and their odds from docs/DESIGN.md. The odds screen and the server both read this one table.
local Crates = {}

-- `odds` maps a grade to its chance in percent.
export type Crate = { name: string, paid: boolean, odds: { [number]: number } }

local list: { [string]: Crate } = {
	Rustbox = {
		name = "Rustbox",
		paid = false,
		odds = { [1] = 40, [2] = 30, [3] = 18, [4] = 9, [5] = 3 },
	},
	Lockbox = {
		name = "Lockbox",
		paid = false,
		odds = { [3] = 38, [4] = 31, [5] = 21, [6] = 9.5, [7] = 0.5 },
	},
	Warden = {
		name = "Warden Crate",
		paid = false,
		odds = { [4] = 34, [5] = 36, [6] = 27, [7] = 2.5, [8] = 0.5 },
	},
	Doomsday = {
		name = "Doomsday Crate",
		paid = false,
		odds = { [5] = 35, [6] = 53, [7] = 7, [8] = 3, [9] = 1.4, [10] = 0.4, [11] = 0.15, [12] = 0.05 },
	},
	Contraband = {
		name = "Contraband Crate",
		paid = true,
		odds = { [8] = 45, [9] = 35, [10] = 16, [11] = 3.5, [12] = 0.5 },
	},
	Kingpin = {
		name = "Kingpin Crate",
		paid = true,
		odds = { [9] = 40, [10] = 38, [11] = 17, [12] = 5 },
	},
}

Crates.list = list

-- The grade a crate gives for `roll`, a random number from 0 up to but not including 1. Only the server rolls.
function Crates.gradeFor(crate: Crate, roll: number): number
	assert(roll >= 0 and roll < 1, "A roll goes from 0 up to 1")
	local passed, lowest = 0, 0
	for grade = 12, 1, -1 do
		local chance = crate.odds[grade]
		if chance then
			passed += chance
			lowest = grade
			if roll * 100 < passed then
				return grade
			end
		end
	end
	-- Only reachable if adding up the odds lost a sliver to rounding.
	return lowest
end

return Crates
