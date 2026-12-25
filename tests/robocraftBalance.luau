--!strict
-- Every weapon and movement part stands to the others as in Robocraft's last version, Community Balance Patch 11.0 of 15
-- November 2023. The numbers here are Robocraft's, from the sheet that "Balance from Robocraft" in DESIGN links, not ours.
local Energy = require("../src/shared/Energy")
local Parts = require("../src/shared/Parts")
local Reload = require("../src/shared/Reload")

-- What a full set of lasers of each strength dealt a second. A weapon is compared with the lasers of its own strength.
local LASERS = { [2] = 11352 * 10, [3] = 16222 * 8, [4] = 27667 * 6, [5] = 34125 * 5 }
local POOL = 12550
-- How far one of their distance units is, in studs.
local UNIT = 10

-- `alone` and `set` are shots a second with one gun and with a full set of `full`.
type Theirs = {
	tier: number,
	damage: number,
	alone: number,
	set: number,
	full: number,
	energy: number,
	reach: number,
}
local ROBOCRAFT: { [string]: Theirs } = {
	-- Laser
	MachineGun = { tier = 2, damage = 11352, alone = 3.4, set = 10, full = 4, energy = 184.5, reach = 226 },
	-- Its smaller railgun, because it had no cannon.
	Cannon = { tier = 2, damage = 79510, alone = 0.67, set = 1.33, full = 4, energy = 2230, reach = 226 },
	Railgun = { tier = 5, damage = 191667, alone = 0.46, set = 0.65, full = 2, energy = 4540, reach = 226 },
	-- Ion cannon
	Scattergun = { tier = 4, damage = 212499, alone = 1.15, set = 1.99, full = 4, energy = 1800, reach = 75 },
	-- Plasma launcher
	Launcher = { tier = 2, damage = 27539, alone = 2.77, set = 8, full = 4, energy = 546, reach = 300 },
	Mortar = { tier = 5, damage = 225000, alone = 0.87, set = 1.13, full = 2, energy = 3000, reach = 285 },
	Flak = { tier = 4, damage = 12500, alone = 4.51, set = 7.8, full = 4, energy = 348, reach = 300 },
	Missile = { tier = 4, damage = 48213, alone = 1.8, set = 3.6, full = 4, energy = 1087.5, reach = 300 },
	Seeker = { tier = 3, damage = 6061, alone = 4, set = 13.33, full = 4, energy = 150, reach = 150 },
	-- Nano disruptor
	RepairBeam = { tier = 2, damage = 2283, alone = 13.6, set = 40, full = 4, energy = 56, reach = 100 },
}

local function close(what: string, ours: number, theirs: number, within: number)
	assert(math.abs(ours / theirs - 1) <= within, `{what} is {ours}, and Robocraft's would be {theirs}`)
end

-- Our numbers for a set of `count` guns, a second.
local function shots(gun: Parts.Gun, count: number): number
	return count / Reload.time(gun.cooldown, nil, 1 / Reload.crowd(count, gun), false)
end
local function perSecond(gun: Parts.Gun, count: number): number
	return shots(gun, count) * gun.damage * (gun.pellets or 1)
end

-- Half of Robocraft's pace, where four machine guns deal 240 damage a second, and a third more, from "Balance from
-- Robocraft" in DESIGN.
local rivet = assert(Parts.list.JunkMachineGun.gun)
close("What four machine guns deal", perSecond(rivet, 4), 320, 0.005)
for job, theirs in ROBOCRAFT do
	local gun = assert(Parts.list[`Junk{job}`].gun, job)
	-- Our damage is in whole numbers, which is off by up to 4% for the smallest.
	local strength = theirs.damage * theirs.set / LASERS[theirs.tier]
	close(`{job}: the damage of a set`, perSecond(gun, theirs.full) / perSecond(rivet, 4), strength, 0.04)
	close(`{job}: the share of one gun`, shots(gun, 1) / shots(gun, 4), theirs.alone / theirs.set, 0.03)
	close(`{job}: a set against more`, shots(gun, theirs.full), shots(gun, theirs.full + 4), 1e-9)
	local drain = theirs.energy * theirs.set / POOL
	close(`{job}: energy a second`, Energy.cost(gun) * shots(gun, theirs.full) / Energy.FULL, drain, 0.03)
	close(`{job}: reach`, gun.range, theirs.reach * UNIT, 1e-9)
end

-- Health for each point of what a part costs, from their second strength, or the third where a part starts there. 5 Power
-- is one point, and a medium cube's 32 health is their 2,100 for one.
local HEALTH: { [string]: number } = {
	MachineGun = 1000,
	Cannon = 1000,
	Railgun = 1000,
	Scattergun = 1000,
	Launcher = 1000,
	Mortar = 1000,
	Flak = 1000,
	Missile = 1000,
	Seeker = 1000,
	RepairBeam = 1000,
	Blade = 1000,
	Wheel = 60300 / 30,
	Track = 132500 / 50,
	Leg = 179080 / 74,
	ReverseLeg = 70000 / 50,
	SpiderLeg = 91800 / 34,
	ArchSpiderLeg = 91800 / 34,
	HoverPad = 27600 / 24,
}
for job, health in HEALTH do
	local part = Parts.list[`Junk{job}`]
	close(`{job}: health`, part.health, part.power / 5 * health * 32 / 2100, 0.01)
end

-- Top speeds, with wheels at 110 studs a second, 2.5 times as fast for the arena that is 2.5 times as wide. They are
-- whole numbers.
local SPEED: { [string]: number } = {
	Wheel = 200,
	SpiderLeg = 180,
	ArchSpiderLeg = 180,
	HoverPad = 170,
	Track = 160,
	ReverseLeg = 160,
	Leg = 150,
}
for job, speed in SPEED do
	close(`{job}: speed`, Parts.list[`Junk{job}`].speed or 0, speed / 200 * 110 * 2.5, 0.01)
end
print("ok: guns, health and speeds stand to each other as in Robocraft's last version")
