--!strict
-- Expected values come from "Match rewards" in docs/DESIGN.md.
local Contracts = require("../src/shared/Contracts")
local Crates = require("../src/shared/Crates")
local MatchRewards = require("../src/shared/MatchRewards")

-- A reward for each of the first 10 matches, each shown with what it gives.
local expected = {
	{ 1, "300 Scrap" },
	{ 2, "Rustbox" },
	{ 3, "500 Scrap" },
	{ 4, "Rustbox" },
	{ 5, "800 Scrap" },
	{ 6, "Lockbox" },
	{ 7, "Rustbox" },
	{ 8, "1,500 Scrap" },
	{ 9, "Rustbox" },
	{ 10, "Lockbox" },
}
assert(#MatchRewards.list == #expected)
for index, row in expected do
	local reward = MatchRewards.list[index]
	assert(reward.matches == row[1] and MatchRewards.describe(reward) == row[2], `Reward {index} is wrong`)
	assert(MatchRewards.at(row[1]) == reward)
	-- Only free crates, so the rewards never hand out paid-only parts.
	assert(not reward.crate or not Crates.list[reward.crate].paid)
end
-- After the 10th, every 5th match gives 500 Scrap, and nothing in between.
for _, match in { 11, 12, 14, 16, 19, 21 } do
	assert(MatchRewards.at(match) == nil, `Match {match} gives something`)
end
for _, match in { 15, 20, 25, 100 } do
	local reward = MatchRewards.at(match)
	assert(reward and reward.matches == match and MatchRewards.describe(reward) == "500 Scrap", `Match {match}`)
end

local fight = { power = 1000, damage = 1400, kills = {}, won = false }
local idle = { power = 1000, damage = 0, kills = {}, won = false }
local daily: Contracts.Daily = { day = 0, progress = {} }
local day = 20000

-- A match without damage dealt doesn't count, so standing around never pays.
assert(#MatchRewards.count(daily, day, idle) == 0 and MatchRewards.played(daily, day) == 0)

-- Each reward comes once, at its match, and not before.
local got: { number } = {}
for match = 1, 26 do
	for _, reward in MatchRewards.count(daily, day, fight) do
		assert(reward.matches == match, `Match {match} gave the reward for {reward.matches}`)
		table.insert(got, reward.matches)
	end
	assert(MatchRewards.played(daily, day) == match)
end
assert(table.concat(got, " ") == "1 2 3 4 5 6 7 8 9 10 15 20 25", table.concat(got, " "))
assert(MatchRewards.nextOne(3) == MatchRewards.at(4) and MatchRewards.nextOne(9) == MatchRewards.at(10))
-- There is always a next one, and it is known ahead.
for played, match in { [10] = 15, [14] = 15, [15] = 20, [99] = 100 } do
	local reward = MatchRewards.nextOne(played)
	assert(reward.matches == match and reward.scrap == 500, `After {played} comes {reward.matches}`)
end
-- The day's count runs to 10, and after that to the next reward.
for played, goal in { [0] = 10, [9] = 10, [10] = 15, [14] = 15, [15] = 20 } do
	assert(MatchRewards.goal(played) == goal, `After {played} the goal is {MatchRewards.goal(played)}`)
end
assert(not MatchRewards.isRowDone(9) and MatchRewards.isRowDone(10) and MatchRewards.isRowDone(23))

-- It shares the day with the contracts and doesn't disturb their progress.
local shared: Contracts.Daily = { day = 0, progress = {} }
Contracts.count(shared, day, fight)
local before = table.clone(shared.progress)
MatchRewards.count(shared, day, fight)
for id, value in before do
	assert(shared.progress[id] == value, `{id} changed`)
end
for _, tier in Contracts.tiers do
	for _, item in tier do
		assert(item.id ~= MatchRewards.KEY, "A contract has the same ID as the match count")
	end
end

-- A new day starts again from the first reward, and a missed day costs nothing.
assert(MatchRewards.played(daily, day + 2) == 0)
local first = MatchRewards.count(daily, day + 2, fight)
assert(#first == 1 and first[1].matches == 1 and MatchRewards.played(daily, day + 2) == 1)

print("Match rewards: ok")
