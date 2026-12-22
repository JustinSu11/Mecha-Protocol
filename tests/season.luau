--!strict
-- The season pass, against the rules in docs/DESIGN.md under "Season pass".
local Paint = require("../src/shared/Paint")
local Parts = require("../src/shared/Parts")
local Season = require("../src/shared/Season")

local FIRST = 21000

local function newSave(): Season.Progress
	return { season = Season.fresh(), scrap = 0, owned = {}, extras = {} }
end

-- Nothing runs until a person sets the first day.
assert(Season.START == nil, "Season 1 started. Update this test together with the day Justin chose")
local idle = newSave()
Season.earn(idle, 5000, FIRST)
assert(Season.on(FIRST) == nil and idle.season.xp == 0 and idle.scrap == 0)

Season.START = FIRST
-- A season takes 8 weeks.
assert(Season.on(FIRST - 1) == nil and Season.on(FIRST) == 1 and Season.on(FIRST + 55) == 1)
-- The first second has the whole 8 weeks left, the last second one, and before the first season there is no clock.
assert(Season.secondsLeft(FIRST * 86400) == 56 * 86400 and Season.secondsLeft((FIRST + 56) * 86400 - 1) == 1)
assert(Season.secondsLeft(FIRST * 86400 - 1) == nil)
assert(Season.on(FIRST + 56) == 2 and Season.on(FIRST + 112) == 3)

-- The free track: parts every fifth level, and 400 Scrap on the 40 others.
local PARTS = {
	[5] = { "RiotRamPlate", 2 },
	[10] = { "MilitaryLeg", 2 },
	[15] = { "RiotMachineGun", 1 },
	[20] = { "MilitaryRailgun", 1 },
	[25] = { "RiotThruster", 2 },
	[30] = { "MilitaryShield", 1 },
	[35] = { "RiotBlade", 2 },
	[40] = { "MilitaryMissile", 1 },
	[45] = { "RiotRamPlate", 2 },
	[50] = { "SiegeCannon", 1 },
} :: { [number]: { any } }
for level = 1, 50 do
	local reward, wanted = Season.freeReward(level), PARTS[level]
	if wanted then
		assert(reward.part == wanted[1] and reward.count == wanted[2] and not reward.scrap, `Season level {level}`)
		assert(Parts.list[wanted[1]], `There is no {wanted[1]}`)
	else
		assert(reward.scrap == 400 and not reward.part, `Season level {level}`)
	end
end

-- Everyone starts on level 2 and gets those rewards after the first fight. A level takes 600 XP, and its reward comes once.
local save = newSave()
Season.earn(save, 599, FIRST)
assert(Season.level(save.season) == 2 and save.scrap == 800, "The first 2 levels aren't a present")
Season.earn(save, 1, FIRST)
assert(Season.level(save.season) == 3 and save.scrap == 1200)
Season.claim(save)
assert(save.scrap == 1200, "A reward came twice")
Season.earn(save, 1200, FIRST + 1)
assert(Season.level(save.season) == 5 and save.scrap == 1600 and save.owned.RiotRamPlate == 2)
Season.earn(save, 1e6, FIRST + 2)
assert(Season.level(save.season) == 50 and save.scrap == 16000 and save.owned.SiegeCannon == 1)
-- The free track gives its own titles, and nothing from the premium track.
assert(save.extras.TitleYardHand and save.extras.TitleCraneJockey and save.extras.TitleMechyardRegular)
for key in save.extras do
	assert(string.sub(key, 1, 5) == "Title", `{key} came from the premium track without a pass`)
end
assert(not save.extras.TitleHotWelder and not save.extras.TitleYardBoss, "The premium track was free")

-- Buying the pass late gives everything of the levels already reached: 5 palettes, 4 titles, and 400 Scrap on the 41
-- levels without one of those.
save.season.passes = 1
Season.claim(save)
assert(save.scrap == 16000 + 41 * 400, `The premium track gave {save.scrap - 16000} Scrap`)
assert(save.extras.PaletteFreshWeld and save.extras.PaletteChromeWorks and save.extras.PaletteForemansGold)
assert(save.extras.PaletteBluedSteel and save.extras.PaletteNightShift)
Season.claim(save)
assert(save.scrap == 32400, "A premium reward came twice")
assert(
	save.extras.TitleHotWelder
		and save.extras.TitleChromePolisher
		and save.extras.TitleForeman
		and save.extras.TitleYardBoss
)

-- A new season starts on level 2 without a pass, and keeps what the player got.
Season.earn(save, 600, FIRST + 56)
assert(save.season.number == 2 and Season.level(save.season) == 3 and save.season.passes == 0)
assert(save.scrap == 33600 and save.extras.PaletteFreshWeld and save.owned.SiegeCannon == 1)

-- Bought levels that don't fit count in the next season, and playing on never adds to them.
local late = newSave()
Season.earn(late, 46 * 600, FIRST)
late.season.skips += 10
Season.claim(late)
Season.earn(late, 60000, FIRST)
assert(Season.level(late.season) == 50)
Season.refresh(late.season, FIRST + 56)
assert(Season.level(late.season) == 8 + 2, "Bought levels were lost or doubled")
local used = newSave()
Season.earn(used, 0, FIRST)
used.season.skips = 10
Season.earn(used, 1e6, FIRST)
Season.refresh(used.season, FIRST + 56)
assert(Season.level(used.season) == 2, "Bought levels counted twice")

-- What was made for a season is only for looks so far, and none of it is sold in the shop.
local seasonal: { [string]: boolean } = {}
for _, pack in Paint.packs do
	if pack.season then
		seasonal[`Palette{pack.id}`] = true
	end
end
for number, theme in Season.themes do
	for level, reward in theme.premium do
		assert(level >= 1 and level <= 50 and not reward.part and not reward.scrap, `Season {number}, level {level}`)
		local extra = assert(reward.extra)
		assert(string.sub(extra, 1, 7) ~= "Palette" or seasonal[extra], `{extra} isn't a season palette`)
	end
end
-- No level of season 1 is empty, and a season without a theme has no premium track.
for level = 1, 50 do
	local reward = assert(Season.premiumReward(1, level), `Premium level {level} is empty`)
	assert(reward.extra or reward.scrap == 400, `Premium level {level}`)
end
assert(Season.premiumReward(2, 1) == nil)
assert(not Season.isSold(FIRST), "The pass is sold before its premium track is finished")
print("ok: 8 weeks, 50 levels, both tracks, late passes, and bought levels that carry over")
