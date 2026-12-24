--!strict
-- Everything a tester needs to try every part, crate, color and screen. In Studio every player gets it in a save that is
-- never stored. In a live server only the admins get it, topped up in their real save each time they join.
local Achievements = require("./Achievements")
local BuildRules = require("./BuildRules")
local Crates = require("./Crates")
local FirstBuild = require("./FirstBuild")
local FirstSteps = require("./FirstSteps")
local Levels = require("./Levels")
local Looks = require("./Looks")
local Paint = require("./Paint")
local Parts = require("./Parts")
local SaveRecord = require("./SaveRecord")

local TesterKit = {}

-- Enough of each part to fill a whole mech with it, and to fuse.
TesterKit.EACH_PART = 40
TesterKit.EACH_CRATE = 50
TesterKit.SCRAP = 10000000
-- The level of the last title and border.
TesterKit.LEVEL = 120

-- Tops a save up to everything, and never takes anything away.
function TesterKit.fill(save: SaveRecord.Save)
	for _, item in Achievements.list do
		save.feats[item.feat] = math.max(save.feats[item.feat] or 0, item.goal)
	end
	save.xp = math.max(save.xp, Levels.xpFor(TesterKit.LEVEL))
	-- Marked as paid, so the crate counts below are exactly the kit's and not many more. Claiming still gives the titles.
	save.level = math.max(save.level, Levels.at(save.xp))
	Levels.claim(save)
	Achievements.claim(save)
	for id in Parts.list do
		if not BuildRules.FREE[id] then
			save.owned[id] = math.max(save.owned[id] or 0, TesterKit.EACH_PART)
		end
	end
	for id in Crates.list do
		save.crates[id] = math.max(save.crates[id] or 0, TesterKit.EACH_CRATE)
	end
	for _, pack in Paint.packs do
		save.extras[`Palette{pack.id}`] = 1
	end
	for _, finish in Paint.FINISHES do
		save.extras[`Finish{finish}`] = 1
	end
	for _, look in Looks.list do
		save.extras[Looks.key(look.id)] = 1
	end
	save.scrap = math.max(save.scrap, TesterKit.SCRAP)
	-- Testers go straight to the hangar and know the builder. Turn the kit off to try the first fight, the
	-- tips and the first steps.
	save.firstFightDone = true
	save.extras[FirstBuild.DONE] = 1
	for _, step in FirstSteps.list do
		save.extras[FirstSteps.key(step.id)] = 1
	end
end

return TesterKit
