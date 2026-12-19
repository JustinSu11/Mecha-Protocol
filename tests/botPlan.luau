--!strict
-- How many bots join, what they are called, and that the weekly leaderboard leaves them out.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local BotPlan = require("../src/server/BotPlan")
local GameConfig = require("../src/shared/GameConfig")
local Rewards = require("../src/shared/Rewards")

-- A new player who is the only one ready gets enough bots for a match on every level.
for name, level in GameConfig.Levels do
	assert(1 + BotPlan.count(1, 1, 1, 32) >= level.minReadySquads, `One new player can't start a {name} match`)
end
-- Never more than the design doc's share of a match, and fewer with every step up.
for below, share in { [5] = 0.75, [10] = 0.5, [15] = 0.25 } do
	for ready = 1, 8 do
		local bots = BotPlan.count(ready, ready, below - 1, 32)
		assert(bots / (bots + ready) <= share + 1e-9, `{bots} bots with {ready} squads under level {below}`)
		assert(bots >= BotPlan.count(ready, ready, below, 32))
	end
end
assert(BotPlan.count(2, 2, 4, 32) == 6 and BotPlan.count(2, 2, 9, 32) == 2 and BotPlan.count(3, 3, 14, 32) == 1)
assert(BotPlan.count(8, 8, 15, 32) == 0 and BotPlan.count(0, 5, 1, 32) == 0)
-- Every squad on the server keeps an airlock, also the ones that aren't ready.
assert(BotPlan.count(10, 20, 1, 32) == 12 and BotPlan.count(16, 16, 1, 16) == 0)

-- Names differ within a match, fit Roblox's length, and have the space that no username can have.
local taken: { [string]: boolean } = {}
for number = 1, 32 do
	local name = BotPlan.name(taken, (number % 4) / 4)
	assert(not taken[name] and #name <= 20 and string.match(name, "^%a+ %a+$"), `{name} isn't a good name`)
	taken[name] = true
end

-- The real counting code. Its mechs only need attributes.
local Fights = luau.load(fs.readFile("src/server/Fights.luau"), {
	environment = {
		game = {
			GetService = function()
				return { Shared = { Rewards = Rewards, Achievements = {} } }
			end,
		},
		require = function(module)
			return module
		end,
	},
})()
local function mech()
	return {
		GetAttribute = function()
			return 500
		end,
		SetAttribute = function() end,
	}
end
local me, player, bot = mech(), mech(), mech()
Fights.unrank(bot)
Fights.begin(me)
Fights.record(me, bot, 300, "Shot", 500)
assert(Fights.score(me) == 800 and #Fights.feats(me, false).kills == 1, "A destroyed bot counts in the match")
assert(Fights.rankedScore(me) == 0, "A bot counted for the weekly leaderboard")
Fights.record(me, player, 100, "Shot", 500)
assert(Fights.score(me) == 1400 and Fights.rankedScore(me) == 600)
Fights.clear()
assert(Fights.score(me) == 0 and Fights.rankedScore(me) == 0)
print("ok: the share of bots by level, room for players, names, and bots kept off the leaderboard")
