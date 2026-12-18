--!strict
-- How a build moves. Speed comes from its movement parts against its weight, and turning from how far apart they sit.
local BuildRules = require("./BuildRules")
local MechLayout = require("./MechLayout")
local Parts = require("./Parts")

local MechStats = {}

-- Speed is in studs per second and turnRate in radians per second.
-- Height is how far the CPU's middle sits above the ground.
export type Stats = { speed: number, turnRate: number, weight: number, height: number }

local SLOWEST_LOAD = 0.3
local MAX_TURN_RATE = 2

function MechStats.of(build: BuildRules.Build): Stats
	local spots = MechLayout.place(build)
	local low = MechLayout.bounds(build, spots)
	local weight, carry, spread = 0, 0, 1
	local speed = math.huge
	for index, placed in build do
		local part = Parts.list[placed.id]
		weight += part.weight
		if part.speed and part.carry then
			-- A mix of types moves at the speed of its slowest one.
			speed = math.min(speed, part.speed)
			carry += part.carry
			local spot = spots[index].position
			spread = math.max(spread, math.abs(spot.x), math.abs(spot.z))
		end
	end
	if carry == 0 then
		return { speed = 0, turnRate = 0, weight = weight, height = -low.y }
	end
	speed *= math.clamp(carry / weight, SLOWEST_LOAD, 1)
	return { speed = speed, turnRate = math.min(speed / spread, MAX_TURN_RATE), weight = weight, height = -low.y }
end

return MechStats
