--!strict
-- Weapon energy, from "Weapon energy" in docs/DESIGN.md.
local Energy = require("../src/shared/Energy")
local Parts = require("../src/shared/Parts")
local Reload = require("../src/shared/Reload")

local function near(a: number, b: number): boolean
	return math.abs(a - b) < 1e-6
end

assert(Energy.left(nil, nil, 50) == Energy.FULL, "A mech that hasn't fired has a full pool")
-- Empty to full in 10 seconds, also while the guns fire.
assert(near(Energy.left(0, 0, 0.3), Energy.FULL * 0.03), "It refills right after a shot")
assert(near(Energy.left(0, 0, 5), Energy.FULL / 2), "Half after 5 seconds")
assert(near(Energy.left(0, 0, 10), Energy.FULL), "Full after 10 seconds")
assert(Energy.left(90, 0, 60) == Energy.FULL, "Never more than full")

-- How long a full pool lasts with `count` guns of one kind that fire without a pause, in seconds. DESIGN: four machine
-- guns run dry after about 21 seconds, four scatterguns after 5 and four launchers after 4.
local function lasts(id: string, count: number): number
	local gun = assert(Parts.list[id].gun, id)
	local each = Reload.time(gun.cooldown, Reload.charge(gun), 1 / Reload.crowd(count, gun), false) + Reload.charge(gun)
	local drain = Energy.cost(gun) * count / each - Energy.FULL / Energy.REFILL
	return if drain > 0 then Energy.FULL / drain else math.huge
end
for id, seconds in { JunkMachineGun = 21, JunkScattergun = 5, JunkLauncher = 4 } do
	assert(math.abs(lasts(id, 4) - seconds) <= 0.5, `Four {id} run dry after {lasts(id, 4)} seconds, not {seconds}`)
end
for _, id in { "JunkMachineGun", "JunkSeeker", "JunkDrone" } do
	assert(lasts(id, 1) == math.huge, `One {id} runs dry`)
end
-- A style that fires faster or slower costs as much a second as the plain one.
for id, part in Parts.list do
	local gun, plain = part.gun, Parts.list[`Junk{Parts.jobs[id]}`].gun
	if gun and plain then
		local perSecond = Energy.cost(gun) / (gun.cooldown + Reload.charge(gun))
		assert(near(perSecond, Energy.cost(plain) / (plain.cooldown + Reload.charge(plain))), `{id} costs more or less`)
	end
end
print("ok: weapon energy")
