--!strict
-- A row of rewards for playing more matches in a day. Players see every reward and the match that earns it up front.
-- Missing a day costs nothing, and the count starts again at midnight UTC, with the contracts.
local Achievements = require("./Achievements")
local Contracts = require("./Contracts")
local Crates = require("./Crates")
local UiText = require("./UiText")

local MatchRewards = {}

-- `matches` is how many matches of the day earn it. It gives Scrap or one crate, by crate ID.
export type Reward = { matches: number, scrap: number?, crate: string? }

-- The day's count lives next to the contracts' progress, under a key no contract ID can have, since those end in a
-- number.
MatchRewards.KEY = "Matches"

-- Every match up to the 10th gives something. Justin chose Clash Royale's and RIVALS' share on 2026-12-21: crates
-- come from the day's goals, not from single fights. The amounts are Claude's choice, set so that this row and the
-- contracts are about 60% of what 10 decent fights pay.
MatchRewards.list = {
	{ matches = 1, scrap = 300 },
	{ matches = 2, crate = "Rustbox" },
	{ matches = 3, scrap = 500 },
	{ matches = 4, crate = "Rustbox" },
	{ matches = 5, scrap = 800 },
	{ matches = 6, crate = "Lockbox" },
	{ matches = 7, crate = "Rustbox" },
	{ matches = 8, scrap = 1500 },
	{ matches = 9, crate = "Rustbox" },
	{ matches = 10, crate = "Lockbox" },
} :: { Reward }

-- How many matches the player has played on `day`. A count from another day is gone.
function MatchRewards.played(daily: Contracts.Daily, day: number): number
	return if daily.day == day then daily.progress[MatchRewards.KEY] or 0 else 0
end

-- Counts one finished match on `day`. Only matches where the player dealt damage count, as for contracts.
-- Returns the rewards it earned, which the caller gives once.
function MatchRewards.count(daily: Contracts.Daily, day: number, match: Achievements.Match): { Reward }
	if match.damage <= 0 then
		return {}
	end
	if daily.day ~= day then
		daily.day = day
		daily.progress = {}
	end
	local now = MatchRewards.played(daily, day) + 1
	daily.progress[MatchRewards.KEY] = now
	local earned: { Reward } = {}
	for _, reward in MatchRewards.list do
		if reward.matches == now then
			table.insert(earned, reward)
		end
	end
	return earned
end

-- The next reward still to earn on `day`, or nothing once all are earned.
function MatchRewards.nextOne(played: number): Reward?
	for _, reward in MatchRewards.list do
		if reward.matches > played then
			return reward
		end
	end
	return nil
end

-- What a reward gives, in words.
function MatchRewards.describe(reward: { scrap: number?, crate: string? }): string
	if reward.crate then
		return Crates.list[reward.crate].name
	end
	return `{UiText.number(reward.scrap or 0)} Scrap`
end

-- Finds a reward by its match count.
function MatchRewards.at(matches: number): Reward?
	for _, reward in MatchRewards.list do
		if reward.matches == matches then
			return reward
		end
	end
	return nil
end

return MatchRewards
