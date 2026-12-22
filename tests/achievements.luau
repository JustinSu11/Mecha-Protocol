--!strict
local Achievements = require("../src/shared/Achievements")
local Crates = require("../src/shared/Crates")
local Parts = require("../src/shared/Parts")

-- Every achievement has its own ID and name, a feat that is counted and one reward that exists.
local seen: { [string]: boolean } = {}
for _, item in Achievements.list do
	assert(not seen[item.id] and not seen[item.name], `{item.id} is in the list twice`)
	seen[item.id], seen[item.name] = true, true
	assert(Achievements.FEATS[item.feat] and item.goal >= 1 and item.goal % 1 == 0, `{item.id} has a bad goal`)
	assert((item.part == nil) ~= (item.crate == nil), `{item.id} needs exactly one reward`)
	assert(not item.part or (Parts.list[item.part] and Parts.list[item.part].grade <= 6), `{item.id} has a bad part`)
	local crate = item.crate and Crates.list[item.crate]
	assert(not item.crate or (crate and not crate.paid), `{item.id} has a bad crate`)
	assert(Achievements.describe(item) ~= "" and Achievements.get(item.id) == item)
end
assert(Achievements.get("NoSuchThing") == nil)

local function match(damage: number, kills: { Achievements.Kill }, won: boolean): Achievements.Match
	return { power = 800, damage = damage, kills = kills, won = won }
end
local feats: { [string]: number } = {}
Achievements.count(feats, match(0, {}, true))
assert(next(feats) == nil, "Standing still counted")
local kills: { Achievements.Kill } = {
	{ targetPower = 800, means = "Shot" },
	{ targetPower = 1599, means = "Ram" },
	{ targetPower = 1600, means = "Blade" },
}
Achievements.count(feats, match(320.7, kills, true))
Achievements.count(feats, match(100, {}, false))
assert(feats.Fights == 2 and feats.Damage == 420 and feats.Wins == 1 and feats.Kills == 3)
Achievements.count(feats, match(90, { { targetPower = 100, means = "Punch" } }, false))
assert(feats.PunchKills == 1 and feats.Kills == 4 and feats.Fights == 3)
assert(feats.ShotKills == 1 and feats.RamKills == 1 and feats.BladeKills == 1 and feats.GiantKills == 1)

-- Each reward is given once, at its goal and not before.
local progress: Achievements.Progress = { feats = { RamKills = 9 }, achieved = {}, owned = {}, crates = {} }
assert(#Achievements.claim(progress) == 0)
progress.feats.RamKills = 10
assert(table.concat(Achievements.claim(progress), " ") == "RamKills10" and progress.owned.StreetRamPlate == 1)
assert(#Achievements.claim(progress) == 0 and progress.owned.StreetRamPlate == 1, "A reward was given twice")
progress.feats.Wins = 100
assert(table.concat(Achievements.claim(progress), " ") == "Wins1 Wins10 Wins100")
assert(progress.crates.Doomsday == 1 and progress.owned.MilitaryShield == 1)
print("ok: the achievement list, counting a match and giving each reward once")
