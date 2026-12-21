--!strict
-- The save every tester gets in Studio, so they can try every part, crate, color and screen. It is never stored.
local Achievements = require("./Achievements")
local Crates = require("./Crates")
local Levels = require("./Levels")
local Paint = require("./Paint")
local Parts = require("./Parts")
local SaveRecord = require("./SaveRecord")

local TesterKit = {}

-- Enough of each part to fill a whole mech with it, and to fuse.
TesterKit.EACH_PART = 40
TesterKit.EACH_CRATE = 50
TesterKit.SCRAP = 10000000

-- Fills a new save with everything. `save` comes from SaveRecord.open(nil, ...).
function TesterKit.fill(save: SaveRecord.Save)
	for id in Parts.list do
		save.owned[id] = TesterKit.EACH_PART
	end
	for id in Crates.list do
		save.crates[id] = TesterKit.EACH_CRATE
	end
	for _, pack in Paint.packs do
		save.extras[`Palette{pack.id}`] = 1
	end
	for _, finish in Paint.FINISHES do
		save.extras[`Finish{finish}`] = 1
	end
	for _, item in Achievements.list do
		save.feats[item.feat] = math.max(save.feats[item.feat] or 0, item.goal)
	end
	save.scrap = TesterKit.SCRAP
	save.xp = Levels.xpFor(Levels.HIGHEST)
	-- Testers go straight to the hangar. Turn the kit off to try the first fight.
	save.firstFightDone = true
	Levels.claim(save)
	Achievements.claim(save)
end

return TesterKit
