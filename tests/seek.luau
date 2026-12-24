--!strict
local Parts = require("../src/shared/Parts")

local missile, seeker = Parts.list.JunkMissile.gun, Parts.list.JunkSeeker.gun
local rivet, cannon = Parts.list.JunkMachineGun.gun, Parts.list.JunkCannon.gun
assert(missile and seeker and rivet and cannon)
-- A missile launcher needs a lock that everyone sees, 2.5 seconds long, and then fires for as long as the trigger is held.
assert(missile.charge == 2.5 and missile.cooldown == 0.556 and missile.seek == 12)
-- A seeker needs no lock, and pays for its aim with less damage and less reach than a machine gun.
local function fourOf(gun: Parts.Gun): number
	return gun.damage / gun.cooldown / gun.alone
end
assert(not seeker.charge and seeker.seek == 8 and seeker.range < rivet.range)
assert(fourOf(seeker) < fourOf(rivet) * 0.7, `Four seekers deal {fourOf(seeker)} damage a second`)

-- A faster lock doesn't change how often a missile fires, and the other styles keep the lock.
local fast, heavy = Parts.list.SalvageMissile.gun, Parts.list.StreetMissile.gun
assert(fast and fast.charge == 1.3 and fast.cooldown == missile.cooldown)
assert(heavy and heavy.charge == 2.5 and math.abs(heavy.cooldown - 0.7) < 0.01)
-- Guns that charge because of their style still fire as often as the plain one.
local charger = Parts.list.StreetCannon.gun
assert(charger and charger.charge == 0.9 and math.abs(charger.cooldown + 0.9 - cannon.cooldown) < 1e-9)
-- Only these two types turn their shots.
for id, part in Parts.list do
	local job = Parts.jobs[id]
	assert((part.gun ~= nil and part.gun.seek ~= nil) == (job == "Missile" or job == "Seeker"), id)
end
print("ok: missiles lock and seekers don't, and both pay for their aim")
