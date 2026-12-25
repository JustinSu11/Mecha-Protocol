--!strict
-- Blades cut for as long as they touch an enemy mech, at any speed, as Robocraft's Tesla blades did. Pure, so Lune can
-- test it.
local Pace = require("./Pace")

local Saw = {}

-- What one cut takes from the weapon energy, of a pool of 100. Robocraft's took 173 of 12,550, which is 1.38. Fights take
-- half as long again here, so a cut takes two thirds of that, and blades last for as much of a fight.
Saw.ENERGY = 0.92
-- Into how many more parts the damage goes on that is left when a cut breaks one, as with a punch.
Saw.CARRIES = 4
-- A blade this close to a part touches it, in studs. The mechs of two players are never quite where the server sees them, and
-- the faster they drive, the more they are off.
Saw.REACH = 3 * Pace
-- Cuts a second of all blades of a mech together, by how many of them touch an enemy: Robocraft's last numbers, of November 15, 2023.
-- More than twelve add nothing.
local RATES = { { 1, 4.48 }, { 4, 14.2 }, { 6, 14.9 }, { 12, 29.85 } }

-- Seconds between two cuts of the same blade while `count` blades of its mech touch an enemy.
function Saw.every(count: number): number
	local last = RATES[1]
	for _, step in RATES do
		if count <= step[1] then
			local share = if step == last then 0 else (count - last[1]) / (step[1] - last[1])
			return count / (last[2] + (step[2] - last[2]) * share)
		end
		last = step
	end
	return count / last[2]
end

return Saw
