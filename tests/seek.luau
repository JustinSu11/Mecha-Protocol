--!strict
local Parts = require("../src/shared/Parts")

local missile, seeker = Parts.list.JunkMissile.gun, Parts.list.JunkSeeker.gun
local rivet, cannon = Parts.list.JunkMachineGun.gun, Parts.list.JunkCannon.gun
assert(missile and seeker and rivet and cannon)
-- A missile needs a lock that everyone sees, and fires every 4 seconds with it.
assert(missile.charge == 1.5 and missile.cooldown + missile.charge == 4 and missile.seek == 12)
-- A seeker needs no lock, and pays for its aim with half a machine gun's damage and less reach.
assert(not seeker.charge and seeker.seek == 8 and seeker.range < rivet.range)
local share = (seeker.damage / seeker.cooldown) / (rivet.damage / rivet.cooldown)
assert(share == 0.5, `A seeker deals {share} of a machine gun's damage`)
-- A missile deals less over time than a cannon, which has to be aimed.
assert(missile.damage / 4 < cannon.damage / cannon.cooldown)

-- A faster lock doesn't change how often a missile fires, and the other styles keep the lock.
local fast, heavy = Parts.list.SalvageMissile.gun, Parts.list.StreetMissile.gun
assert(fast and fast.charge == 0.8 and math.abs(fast.cooldown + fast.charge - 4) < 1e-9)
assert(heavy and heavy.charge == 1.5 and math.abs(heavy.cooldown + heavy.charge - 5) < 1e-9)
-- Guns that charge because of their style still fire as often as the plain one.
local charger = Parts.list.StreetCannon.gun
assert(charger and charger.charge == 1.5 and charger.cooldown == 1)
-- Only these two types turn their shots.
for id, part in Parts.list do
	local job = Parts.jobs[id]
	assert((part.gun ~= nil and part.gun.seek ~= nil) == (job == "Missile" or job == "Seeker"), id)
end
print("ok: missiles lock and seekers don't, and both pay for their aim")
