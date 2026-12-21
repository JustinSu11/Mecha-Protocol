--!strict
-- Titles over a pilot's head (Justin, 2026-12-21): earned as cosmetics, the free and premium season tracks give
-- different ones, the weekly leaderboard gives its own, and a player wears one at a time.
local Season = require("../src/shared/Season")
local Titles = require("../src/shared/Titles")

-- Every title has its own id, name and number.
local ids, names, numbers = {}, {}, {}
for _, title in Titles.list do
	assert(not ids[title.id] and not names[title.name] and not numbers[title.number], `{title.id} isn't unique`)
	ids[title.id], names[title.name], numbers[title.number] = true, true, true
end

-- Every title a season gives is a real title, and the two tracks never give the same one.
local free: { [string]: boolean } = {}
for level = 1, Season.LEVELS do
	local extra = Season.freeReward(level).extra
	if extra then
		assert(string.sub(extra, 1, 5) == "Title", `The free track gives {extra}`)
		free[extra] = true
	end
end
assert(next(free), "The free track gives no titles")
local premium = 0
for _, theme in Season.themes do
	for _, reward in theme.premium do
		local extra = reward.extra
		if extra and string.sub(extra, 1, 5) == "Title" then
			assert(Titles.byId[string.sub(extra, 6)], `{extra} isn't a title`)
			assert(not free[extra], `{extra} is on both tracks`)
			premium += 1
		end
	end
end
assert(premium > 0, "The premium track gives no titles")
for key in free do
	assert(Titles.byId[string.sub(key, 6)], `{key} isn't a title`)
end

local function shownId(extras: { [string]: number }, hasWeekly: boolean): string
	local title = Titles.shown(extras, hasWeekly)
	return if title then title.id else ""
end

-- Nothing is worn without a title.
local extras: { [string]: number } = {}
assert(Titles.shown(extras, false) == nil)
assert(not Titles.wear(extras, "YardBoss", false), "Wore a title the player doesn't have")
assert(not Titles.wear(extras, "Nonsense", false))

-- A new title shows by itself.
extras[Titles.key("YardHand")] = 1
assert(shownId(extras, false) == "YardHand")
extras[Titles.key("YardBoss")] = 1
assert(shownId(extras, false) == "YardBoss")

-- The player picks one, and it stays picked.
assert(Titles.wear(extras, "YardHand", false))
assert(shownId(extras, false) == "YardHand")

-- The weekly title only while they hold it.
assert(not Titles.wear(extras, "TopOfTheHeap", false))
assert(Titles.wear(extras, "TopOfTheHeap", true))
assert(shownId(extras, true) == "TopOfTheHeap")
assert(shownId(extras, false) == "YardBoss", "Kept a weekly title after losing it")

-- "" goes back to the default.
assert(Titles.wear(extras, "", false))
assert(shownId(extras, false) == "YardBoss")

print("titles: ok")
