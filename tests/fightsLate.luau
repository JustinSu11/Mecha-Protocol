-- How long a mech survived counts from when it came in, and a bot that was sent off leaves nothing behind.
local fs = require("@lune/fs")
local luau = require("@lune/luau")

local now = 0
local modules = {
	ReplicatedStorage = {
		Shared = {
			Achievements = require("../src/shared/Achievements"),
			BestStat = require("../src/shared/BestStat"),
			Rewards = require("../src/shared/Rewards"),
		},
	},
}
local Fights = luau.load(fs.readFile("src/server/Fights.luau"), {
	environment = {
		game = {
			GetService = function(_, name)
				return modules[name]
			end,
		},
		require = function(module)
			return module
		end,
		os = {
			clock = function()
				return now
			end,
		},
	},
})()

local function mech(): any
	local values: { [string]: any } = { Power = 1000 }
	return {
		Parent = true,
		GetAttribute = function(_, key)
			return values[key]
		end,
		SetAttribute = function(_, key, value)
			values[key] = value
		end,
	}
end

local function survived(of: any): number
	local mine = Fights.stats(of)
	return mine.survived
end

local early, late, second = mech(), mech(), mech()
now = 100
Fights.begin(early)
now = 160
Fights.begin(late, true)
now = 170
Fights.begin(second)
now = 200
assert(survived(early) == 100, "The first mech's time is wrong")
assert(survived(late) == 40, "A late mech's time counts from when it came up")
assert(survived(second) == 100, "Everyone who isn't late counts from the one start")

-- The late one is out after 40 seconds. Someone who still stands, but has stood shorter, keeps their own time.
late.Parent = nil
local fresh = mech()
now = 200.5
Fights.begin(fresh, true)
now = 201
local _, others = Fights.stats(late)
local times = {}
for _, other in others do
	table.insert(times, other.survived)
end
table.sort(times)
assert(times[1] == 0 and times[2] == 101 and times[3] == 101, `Times of the others: {table.concat(times, " ")}`)

-- Pay follows the same time: 20 seconds at 200 Scrap a minute and 100 damage at 1 Scrap for 5, whatever went on before.
Fights.clear()
now = 0
local first, latePaid = mech(), mech()
Fights.begin(first)
now = 60
Fights.begin(latePaid, true)
now = 70
Fights.record(latePaid, first, 100, "Shot")
now = 80
latePaid.Parent = nil
assert(Fights.payout(latePaid, false).scrap == 86, `A late mech got {Fights.payout(latePaid, false).scrap} Scrap`)

-- Of two who started together, the one who still stands outlives the one who is out, also within the same second.
Fights.clear()
local a, b = mech(), mech()
now = 0
Fights.begin(a)
Fights.begin(b)
now = 30.2
b.Parent = nil
Fights.tick()
now = 30.4
local mine, rest = Fights.stats(b)
assert(rest[1].survived == mine.survived + 1)

-- A bot that was sent off is gone from everyone's numbers, and shots at it or from it break nothing.
Fights.clear()
local player, bot = mech(), mech()
Fights.unrank(bot)
Fights.begin(player)
Fights.begin(bot)
Fights.record(bot, player, 50, "Shot")
Fights.forget(bot)
local _, left = Fights.stats(player)
assert(#left == 0, "A bot that left still counts")
assert(Fights.stats(bot) == nil and Fights.score(bot) == 0 and not Fights.dealtDamage(bot))
Fights.record(bot, player, 100, "Shot", 500)
Fights.mended(bot, 5)
Fights.record(player, bot, 300, "Shot", 500)
assert(Fights.score(bot) == 0)
assert(Fights.dealtDamage(player), "A hit on a mech that left doesn't count in the match")
assert(Fights.rankedScore(player) == 0, "A bot that left counted for the weekly leaderboard")

print("ok: a late mech's time is its own, and a bot that was sent off leaves nothing behind")

-- The share of the others that fell first.
Fights.clear()
local a, b, c, d, e = mech(), mech(), mech(), mech(), mech()
for _, one in { a, b, c, d, e } do
	Fights.begin(one)
end
assert(Fights.outlived(a) == 0, "Nobody has fallen yet")
b.Parent = nil
now += 1
Fights.tick()
now += 1
a.Parent = nil
assert(Fights.outlived(a) == 25, "One of four others fell before it")
c.Parent = nil
now += 1
Fights.tick()
assert(Fights.outlived(a) == 25, "Whoever falls later doesn't change it")
assert(Fights.outlived(b) == 0, "The first to fall outlived nobody")
assert(Fights.outlived(d) == 75, "Three of four others fell while it stands")
assert(Fights.outlived(mech()) == nil, "A mech that never fought has no number")
Fights.forget(e)
assert(Fights.outlived(d) == 100, "A bot that was sent off doesn't count")
Fights.clear()
Fights.begin(a)
assert(Fights.outlived(a) == nil, "Alone there is nobody to outlive")
