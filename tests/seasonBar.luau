--!strict
-- The Season tab's bar: a season has 50 levels of 600 XP each (DESIGN, Season pass), and bought levels count too.
local Season = require("../src/shared/Season")

local function state(xp: number, skips: number): Season.State
	return { number = 1, xp = xp, skips = skips, passes = 0, free = 0, premium = 0 }
end

-- 1,300 XP is two whole levels and 100 toward the third.
assert(Season.level(state(1300, 0)) == 2, "1,300 XP is level 2")
assert(Season.intoLevel(state(1300, 0)) == 100, "100 XP into level 3")
-- Three bought levels move the level, not the bar.
assert(Season.level(state(1300, 3)) == 5, "with three bought levels, level 5")
assert(Season.intoLevel(state(1300, 3)) == 100, "bought levels leave the bar as it was")
-- At the last level the bar is full, however the player got there.
assert(Season.level(state(50 * 600, 0)) == 50, "30,000 XP is the last level")
assert(Season.intoLevel(state(50 * 600, 0)) == 600, "the bar is full at the last level")
assert(Season.intoLevel(state(1300, 48)) == 600, "the bar is full when bought levels reach the end")
-- A fresh season starts empty.
assert(Season.intoLevel(state(0, 0)) == 0, "a new season starts at 0")
