--!strict
-- Justin asked on 2026-12-21 that testers in Studio have everything, so every part and screen can be tried.
local ColorLocks = require("../src/shared/ColorLocks")
local Crates = require("../src/shared/Crates")
local Levels = require("../src/shared/Levels")
local Paint = require("../src/shared/Paint")
local Parts = require("../src/shared/Parts")
local SaveRecord = require("../src/shared/SaveRecord")
local TesterKit = require("../src/shared/TesterKit")

local _, record = SaveRecord.open(nil, "studio", 0)
assert(record, "A new save opens")
local save = record.save
TesterKit.fill(save)

-- Every part, enough of it to fill a whole mech of 40 parts and to fuse 10 into one.
for id in Parts.list do
	assert((save.owned[id] or 0) >= 40, `{id} is missing from the tester kit`)
end
-- Every crate, more than one so opening many at once can be tried.
for id in Crates.list do
	assert((save.crates[id] or 0) >= 10, `{id} crates are missing from the tester kit`)
end
-- The last account level, with its rewards given.
assert(save.level == Levels.HIGHEST, `Level {save.level} is not the last one`)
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
-- Testers start in the hangar, not in the first fight.
assert(save.firstFightDone, "The first fight would start")
-- The kit is still a save the game can read.
local raw = { save = save }
local status, again = SaveRecord.open(raw, "studio", 0)
assert(status ~= "broken" and again ~= nil, "The tester save can't be read back")
