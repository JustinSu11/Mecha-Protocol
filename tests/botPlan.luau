--!strict
-- How many bots join, what they are called, and that the weekly leaderboard leaves them out.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local BotPlan = require("../src/server/BotPlan")
local GameConfig = require("../src/shared/GameConfig")
local Rewards = require("../src/shared/Rewards")

-- Justin decided on 2026-12-24 to do what Fortnite does: bots fill the match. A match has at least 16 mechs.
local function bots(mechs: number, squads: number, size: number, everyone: number?, places: number?): number
	return BotPlan.count(mechs, squads, size, everyone or squads, places or 32, 4)
end
-- A player who is alone gets a match on every level of the game. Justin approved this on 2026-12-22.
for name, level in GameConfig.Levels do
	local filled = 1 + bots(1, 1, level.squadSize) * level.squadSize
	assert(filled >= 16 and 1 + bots(1, 1, level.squadSize) >= level.minReadySquads, `A lone player on {name}`)
end
-- Solo: as many bots as are missing to 16.
for players, missing in { [1] = 15, [4] = 12, [15] = 1, [16] = 0, [20] = 0 } do
	assert(bots(players, players, 1) == missing, `{players} players get {bots(players, players, 1)} bots`)
end
-- In pairs and trios the bots come in whole squads, and the mechs together reach 16.
assert(bots(1, 1, 2) == 8 and bots(2, 1, 2) == 7 and bots(5, 3, 2) == 6 and bots(16, 8, 2) == 0)
assert(bots(1, 1, 3) == 5 and bots(3, 1, 3) == 5 and bots(4, 2, 3) == 4)
-- Bots alone never start a match.
assert(bots(0, 0, 1, 5) == 0)
-- Never more squads than there are places, and every squad on the server keeps one, also those that aren't queued.
assert(bots(1, 1, 1, 1, 8) == 7 and bots(1, 1, 1, 20) == 12 and bots(16, 16, 1, 16, 16) == 0)
-- A lone player on a full server still gets the squads that a match needs.
assert(bots(1, 1, 1, 32) == 3, "A full server leaves a lone player without a match")

-- Bots are built one by one, at most 4 seconds apart. The launch takes those that are surely there, and never builds more
-- at once than a match needs to start.
assert(BotPlan.stock(0, 20, 15) == 5 and BotPlan.stock(5, 400, 15) == 15 and BotPlan.stock(15, 0, 6) == 6)
assert(BotPlan.boarding(15, 15, 3) == 15 and BotPlan.boarding(15, 5.5, 3) == 5, "It built bots at the launch")
assert(BotPlan.boarding(15, 0, 3) == 3 and BotPlan.boarding(2, 0, 3) == 2 and BotPlan.boarding(0, 9, -1) == 0)

-- A bot makes room for a mech that heads for its door, not for one that passes by, leaves or stands still.
local WIDTH = 120
assert(BotPlan.isComing(0, 400, 0, -60, WIDTH, WIDTH) and BotPlan.isComing(-200, 400, 50, -60, WIDTH, WIDTH))
assert(BotPlan.isComing(10, 120, 0, -30, WIDTH, WIDTH), "It is already in the door")
assert(not BotPlan.isComing(0, 400, 60, -20, WIDTH, WIDTH) and not BotPlan.isComing(0, 400, 60, -60, WIDTH, WIDTH))
assert(not BotPlan.isComing(0, 100, 0, 60, WIDTH, WIDTH) and not BotPlan.isComing(0, 0, 0, 0, WIDTH, WIDTH))
assert(not BotPlan.isComing(0, 900, 0, -60, WIDTH, WIDTH), "Too far away to tell")
assert(not BotPlan.isComing(-125, 210, 57, -19, WIDTH, WIDTH), "It crosses the door and drives past the platform")

-- A bot only goes out of the door if it is gone before the player gets there. Today's platforms are 136 wide and 144 deep.
local function canLeave(x, z, speed, isParked, otherZ, otherSpeed)
	return BotPlan.canLeave(x, z, speed, isParked, otherZ, otherSpeed, 136, 144, 0)
end
assert(canLeave(0, 0, 60, true, 700, 60) and not canLeave(0, 0, 60, true, 371, 60))
assert(not canLeave(0, 0, 45, true, 600, 60), "A slow bot needs longer")
assert(canLeave(110, 168, 45, false, 260, 60) and canLeave(0, 100, 45, false, 60, 60))
-- A pilot who walks at 45 but skates in on a boost at 140 closes in at 140. A bot of 110 that leaves now would still be in
-- the way when they get there, as it is when the pilot walks in at 140.
local closing = BotPlan.closing(45, -140)
assert(closing == 140, "A boosted skater counts at its walking speed")
assert(not canLeave(0, 0, 110, true, 400, closing), "A bot leaves in front of a boosted skater")
local slow = BotPlan.closing(45, -30)
assert(canLeave(0, 0, 110, true, 400, slow), "A slow pilot counts faster than they walk")
assert(BotPlan.closing(45, 20) == 45, "A pilot driving away counts slower than they walk")
assert(BotPlan.closing(45, nil) == 45, "A pilot without a root counts slower than they walk")

-- The hangar for mechs of 330 studs (docs/maps/giant-bay.md) has platforms of 360 by 360 and docks 784 from their middle. A
-- bot at 60 studs a second needs over 7 seconds to the door and out of the way of a mech that fills it. Until then a mech
-- at 45 that sets off from its dock doesn't reach the door, but one of 330 studs does, because its front is further ahead.
local BIG, PAST = 360, 105
local function leavesBig(speed, otherSpeed, past)
	return BotPlan.canLeave(0, 0, speed, true, 784, otherSpeed, BIG, BIG, past)
end
assert(leavesBig(60, 45, 0) and not leavesBig(60, 45, PAST), "A bot meets one of the biggest mechs in the door")
assert(leavesBig(60, 20, PAST) and not leavesBig(60, 90, 0))
assert(BotPlan.isComing(0, 784, 0, -90, BIG, BIG) and BotPlan.isComing(170, 784, 0, -90, BIG, BIG))
assert(not BotPlan.isComing(-400, 784, 0, -90, BIG, BIG), "It drives past the big door")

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
-- Bots are easy in a player's first three matches, also when someone else in the match has fought many.
for fought = 0, 2 do
	assert(BotPlan.isEasy({ fought }), `Hard bots after {fought} matches`)
	assert(BotPlan.isEasy({ 500, fought }) and BotPlan.isEasy({ fought, 500 }), "A veteran makes the bots hard")
end
assert(not BotPlan.isEasy({ 3 }) and not BotPlan.isEasy({ 3, 500 }), "Bots stay easy after three matches")

print("ok: bots that fill a match, doors, names, and bots kept off the leaderboard")
