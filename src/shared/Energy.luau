--!strict
-- Weapon energy, as in Robocraft: every shot draws from one pool that each mech has, and it refills on its own while the
-- mech holds its fire. A pilot can fire a few guns for long or many guns for a short while, so stacking guns pays off in
-- bursts. Every number here is Claude's choice, to tune in playtests, except the 10 seconds from empty to full, which is
-- Robocraft's.
local Parts = require("./Parts")

local Energy = {}

-- A full pool.
Energy.FULL = 100
-- Seconds from empty to full.
Energy.REFILL = 10
-- One gun firing without a pause uses this much a second, whatever its kind: one gun empties the pool in 20 seconds,
-- four guns in 5.
Energy.PER_SECOND = 5
-- It only refills once the guns have been quiet for this many seconds.
Energy.PAUSE = 0.3

-- What one shot of a gun costs: its share of a second of steady fire.
function Energy.cost(gun: Parts.Gun): number
	return Energy.PER_SECOND * (gun.cooldown + (gun.charge or 0))
end

-- How much a mech has at `now`, if it had `left` right after its last shot at `spentAt`. A mech that hasn't fired yet
-- has a full pool.
function Energy.left(left: number?, spentAt: number?, now: number): number
	if left == nil or spentAt == nil then
		return Energy.FULL
	end
	local quiet = math.max(now - spentAt - Energy.PAUSE, 0)
	return math.min(Energy.FULL, left + Energy.FULL / Energy.REFILL * quiet)
end

-- Reads the pool from the attributes the server sets on a mech.
function Energy.of(mech: Instance, now: number): number
	local left, spentAt = mech:GetAttribute("EnergyLeft"), mech:GetAttribute("EnergySpentAt")
	return Energy.left(
		if typeof(left) == "number" then left else nil,
		if typeof(spentAt) == "number" then spentAt else nil,
		now
	)
end

-- Starts a fight with a full pool.
function Energy.refill(mech: Instance)
	mech:SetAttribute("EnergyLeft", nil)
	mech:SetAttribute("EnergySpentAt", nil)
end

return Energy
