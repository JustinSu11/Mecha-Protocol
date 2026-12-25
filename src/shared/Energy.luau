--!strict
-- Weapon energy, as in Robocraft: every shot draws from one pool that each mech has, and it refills on its own, also while
-- the mech fires. A pilot can fire a few guns for long or many guns for a short while, so stacking guns pays off in
-- bursts. With an empty pool the guns go on, as fast as energy comes back. What each shot costs is in Parts. The 10
-- seconds and the costs are from Robocraft's last version, of November 2023.
local Parts = require("./Parts")

local Energy = {}

-- A full pool.
Energy.FULL = 100
-- Seconds from empty to full.
Energy.REFILL = 10

-- What one shot of a gun costs.
function Energy.cost(gun: Parts.Gun): number
	return gun.energy
end

-- How much a mech has at `now`, if it had `left` right after its last shot at `spentAt`. A mech that hasn't fired yet
-- has a full pool.
function Energy.left(left: number?, spentAt: number?, now: number): number
	if left == nil or spentAt == nil then
		return Energy.FULL
	end
	return math.min(Energy.FULL, left + Energy.FULL / Energy.REFILL * math.max(now - spentAt, 0))
end

-- Reads the pool from the attributes the server sets on a mech. Nothing comes back while a cloaking part is on, which is
-- when `CloakSeen` is set.
function Energy.of(mech: Instance, now: number): number
	local left, spentAt = mech:GetAttribute("EnergyLeft"), mech:GetAttribute("EnergySpentAt")
	if typeof(left) == "number" and mech:GetAttribute("CloakSeen") ~= nil then
		return left
	end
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
