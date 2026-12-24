--!strict
-- Expected values come from "Time played" in docs/DESIGN.md.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local Contracts = require("../src/shared/Contracts")
local Crates = require("../src/shared/Crates")
local MatchRewards = require("../src/shared/MatchRewards")
local TimeRewards = require("../src/shared/TimeRewards")

local expected = {
	{ 5, "100 Scrap" },
	{ 10, "200 Scrap" },
	{ 20, "Rustbox" },
	{ 30, "300 Scrap" },
	{ 45, "500 Scrap" },
	{ 60, "Rustbox" },
}
assert(#TimeRewards.list == #expected)
for index, row in expected do
	local reward = TimeRewards.list[index]
	assert(reward.minutes == row[1] and MatchRewards.describe(reward) == row[2], `Reward {index} is wrong`)
	assert(TimeRewards.at(row[1]) == reward)
	assert(not reward.crate or not Crates.list[reward.crate].paid)
end
assert(TimeRewards.at(6) == nil)

-- Two hours in steps of 10 seconds give each reward once, at its minute.
local day = 20000
local daily: Contracts.Daily = { day = 0, progress = {} }
local got: { number } = {}
for step = 1, 720 do
	for _, reward in TimeRewards.count(daily, day, 10) do
		assert(step * 10 == reward.minutes * 60, `{reward.minutes} minutes came after {step * 10} seconds`)
		table.insert(got, reward.minutes)
	end
end
assert(table.concat(got, " ") == "5 10 20 30 45 60")

-- The day's matches and contracts keep their own counts, and a new day starts again.
local fight = { power = 1000, damage = 1400, kills = {}, won = false }
MatchRewards.count(daily, day, fight)
assert(MatchRewards.played(daily, day) == 1 and TimeRewards.played(daily, day) == 7200)
assert(TimeRewards.played(daily, day + 1) == 0 and #TimeRewards.count(daily, day + 1, 10) == 0)
assert(TimeRewards.played(daily, day + 1) == 10 and MatchRewards.played(daily, day + 1) == 0)
for _, tier in Contracts.tiers do
	for _, item in tier do
		assert(item.id ~= TimeRewards.KEY, "A contract has the same ID as the time")
	end
end

-- The time pauses two minutes after a player's last sign of life, and goes on when they are back.
local clock = 0
local counted = 0
local here = { "Pat" }
local leaving: { (string) -> () } = {}
local PlayTime = luau.load(fs.readFile("src/server/PlayTime.luau"), {
	environment = {
		game = {
			GetService = function()
				return {
					GetPlayers = function()
						return here
					end,
					PlayerRemoving = {
						Connect = function(_, run)
							table.insert(leaving, run)
						end,
					},
				}
			end,
		},
		script = {
			Parent = {
				PlayerData = {
					recordTime = function(player, seconds)
						assert(player ~= "Broken", "broken save")
						counted += seconds
					end,
				},
			},
		},
		require = function(module)
			return module
		end,
		os = {
			clock = function()
				return clock
			end,
		},
		task = { spawn = function() end },
		warn = function() end,
	},
})()
PlayTime.start()
local function wait(seconds: number, isThere: boolean)
	for _ = 1, seconds, 10 do
		clock += 10
		if isThere then
			PlayTime.seen("Pat")
		end
		PlayTime.count(10)
	end
end
wait(300, true)
assert(counted == 300, `Counted {counted} of 300 seconds`)
wait(1000, false)
assert(counted == 420, `Someone who stepped away got {counted - 300} seconds`)
wait(60, true)
assert(counted == 480, "It should go on when the player is back")
-- Coming back to the game later starts fresh.
for _, run in leaving do
	run("Pat")
end
clock += 5000
wait(10, false)
assert(counted == 490, "Someone who just joined is there")
-- One player whose time can't be counted doesn't stop the count for the others.
here = { "Broken", "Pat" }
wait(10, true)
assert(counted == 500, "An error for one player stopped the count for the next one")

print("ok: time played")
