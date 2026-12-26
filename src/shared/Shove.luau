--!strict
-- How hard each gun shoves the mech it hits. It has nothing to do with damage, as in Armored Core 6, where a weapon's
-- impact is a stat of its own. Pure, so Lune can test it.
local Grades = require("./Grades")
local Parts = require("./Parts")
local Reload = require("./Reload")

local Shove = {}

-- `force` is in health, so a mech with more health takes more to knock over. A `light` one only rocks a mech.
export type Shove = { force: number, light: boolean }

-- The guns that can knock a mech over. All others fire too fast for it. A shot shoves with this much health for the
-- square root of each second its gun reloads. They are set so that a walker falls about equally often against each kind.
local FORCES: { [string]: number } = {
	Railgun = 158,
	Missile = 119,
	Mortar = 200,
	Cannon = 130,
	Launcher = 84,
	Scattergun = 195,
	Fist = 91,
}
-- No shot counts for more than this share of a mech's whole health, so a usual walker never falls from a single one.
local MOST = 0.09

-- What one hit of the gun `id` does. Each pellet is a hit of its own.
function Shove.of(id: string): Shove
	local part = Parts.list[id]
	local gun = part.gun
	assert(gun, `{id} isn't a gun`)
	local force = FORCES[Parts.jobs[id]]
	if not force then
		return { force = gun.damage, light = true }
	end
	local strength = 1 + Grades.STEP * (part.grade - 1)
	return {
		force = force * strength * math.sqrt(gun.cooldown + Reload.charge(gun)) / (gun.pellets or 1),
		light = false,
	}
end

-- How strong it is next to a mech's whole health.
function Shove.share(shove: Shove, whole: number): number
	return math.min(shove.force / whole, MOST)
end

return Shove
