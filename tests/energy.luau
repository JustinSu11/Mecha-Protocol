--!strict
-- Weapon energy, from "Weapon energy" in docs/DESIGN.md.
local Energy = require("../src/shared/Energy")
local Parts = require("../src/shared/Parts")

local function near(a: number, b: number): boolean
	return math.abs(a - b) < 1e-6
end

assert(Energy.left(nil, nil, 50) == Energy.FULL, "A mech that hasn't fired has a full pool")
-- Empty to full in 10 seconds, once the guns are quiet.
assert(near(Energy.left(0, 0, 0.3), 0), "Nothing comes back while the guns fire")
assert(near(Energy.left(0, 0, 5.3), Energy.FULL / 2), "Half after 5 quiet seconds")
assert(near(Energy.left(0, 0, 10.3), Energy.FULL), "Full after 10 quiet seconds")
assert(Energy.left(90, 0, 60) == Energy.FULL, "Never more than full")

-- One gun firing without a pause empties a full pool in 20 seconds, whatever its kind; four guns in 5.
for _, id in { "JunkMachineGun", "JunkCannon", "JunkRailgun", "JunkScattergun", "JunkMissile", "ForbiddenRailgun" } do
	local part = Parts.list[id]
	local gun = part and part.gun
	if gun then
		local shotsPerSecond = 1 / (gun.cooldown + (gun.charge or 0))
		local perSecond = Energy.cost(gun) * shotsPerSecond
		assert(near(Energy.FULL / perSecond, 20), `{id} empties a full pool in 20 seconds`)
		assert(near(Energy.FULL / (4 * perSecond), 5), `four of {id} empty it in 5`)
	end
end
print("ok: weapon energy")
