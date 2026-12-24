--!strict
-- Justin asked on 2026-12-21 that testers in Studio have everything, so every part and screen can be tried.
local BuildRules = require("../src/shared/BuildRules")
local ColorLocks = require("../src/shared/ColorLocks")
local Crates = require("../src/shared/Crates")
local FirstBuild = require("../src/shared/FirstBuild")
local Levels = require("../src/shared/Levels")
local Looks = require("../src/shared/Looks")
local Paint = require("../src/shared/Paint")
local Parts = require("../src/shared/Parts")
local SaveRecord = require("../src/shared/SaveRecord")
local TesterKit = require("../src/shared/TesterKit")

local _, record = SaveRecord.open(nil, "studio", 0)
assert(record, "A new save opens")
local save = record.save
TesterKit.fill(save)

-- 40 of every part, enough to fill a whole mech of 40 parts and to fuse 10 into one.
for id in Parts.list do
	if BuildRules.FREE[id] then
		assert(not save.owned[id], `{id} is free, so nobody owns copies of it`)
		continue
	end
	assert(save.owned[id] == 40, `{save.owned[id] or 0} of {id} instead of 40`)
end
-- 50 of every crate, even the ones achievements give one of (Danny's agent, D85).
for id in Crates.list do
	assert(save.crates[id] == 50, `{save.crates[id] or 0} {id} crates instead of 50`)
end
-- Level 120, the level of the last title and border, with its titles given.
assert(save.level == 120 and Levels.at(save.xp) == 120, `Level {save.level} is not 120`)
assert(save.extras.TitleTheForbidden == 1, "The last level title is missing")
-- Enough Scrap to buy anything in the store many times.
assert(save.scrap >= 1000000, "Not enough Scrap")
-- Every color and finish can be used.
local progress = { level = save.level, feats = save.feats, extras = save.extras }
for color, entry in Paint.palette do
	assert(ColorLocks.isOpen(color, progress), `The color {entry.name} is locked`)
end
for finish in Paint.FINISHES do
	assert(ColorLocks.hasFinish(finish, progress), `The finish {Paint.FINISHES[finish]} is locked`)
end
for _, look in Looks.list do
	assert(save.extras[Looks.key(look.id)], `The look {look.name} is missing`)
end
-- Testers start in the hangar, not in the first fight.
assert(save.firstFightDone, "The first fight would start")
-- Nor do they get the builder's tips for new players.
assert(save.extras[FirstBuild.DONE] == 1, "A tester would get the first-time tips in the builder")
-- The kit is still a save the game can read.
local raw = { save = save }
local status, again = SaveRecord.open(raw, "studio", 0)
assert(status ~= "broken" and again ~= nil, "The tester save can't be read back")

-- Justin asked on 2026-12-21 for the kit on his and Danny's accounts in the live game. There it lands in a real save
-- each time they join: it tops up what they used and never takes away what they have more of.
save.scrap = 5
save.crates.Rustbox = 0
save.owned.JunkCannon = 300
TesterKit.fill(save)
assert(save.scrap == 10000000, "Scrap wasn't topped up")
assert(save.crates.Rustbox == 50, "Crates weren't topped up")
assert(save.owned.JunkCannon == 300, "The kit took parts away")
