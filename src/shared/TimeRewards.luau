--!strict
-- A row of rewards for the minutes played in a day, next to the one for matches. Players see all of it up front.
-- Missing a day costs nothing, and the count starts again at midnight UTC, with the contracts.
local Contracts = require("./Contracts")

local TimeRewards = {}

-- `minutes` is how long the player has to play that day. It gives Scrap or one crate, by crate ID.
export type Reward = { minutes: number, scrap: number?, crate: string? }

-- The day's seconds live next to the contracts' progress, under a key no contract ID can have, since those end in a
-- number.
TimeRewards.KEY = "PlayedSeconds"

-- Justin asked for the row on 2026-12-22. The steps and amounts are Claude's choice, in "Time played" in the design doc.
TimeRewards.list = {
	{ minutes = 5, scrap = 100 },
	{ minutes = 10, scrap = 200 },
	{ minutes = 20, crate = "Rustbox" },
	{ minutes = 30, scrap = 300 },
	{ minutes = 45, scrap = 500 },
	{ minutes = 60, crate = "Rustbox" },
} :: { Reward }

-- How many seconds the player has played on `day`. A count from another day is gone.
function TimeRewards.played(daily: Contracts.Daily, day: number): number
	return if daily.day == day then daily.progress[TimeRewards.KEY] or 0 else 0
end

-- Counts more seconds on `day`. Returns the rewards they earned, which the caller gives once.
function TimeRewards.count(daily: Contracts.Daily, day: number, seconds: number): { Reward }
	if daily.day ~= day then
		daily.day = day
		daily.progress = {}
	end
	local before = TimeRewards.played(daily, day)
	local now = before + seconds
	daily.progress[TimeRewards.KEY] = now
	local earned: { Reward } = {}
	for _, reward in TimeRewards.list do
		local goal = reward.minutes * 60
		if before < goal and now >= goal then
			table.insert(earned, reward)
		end
	end
	return earned
end

-- Finds a reward by its minutes.
function TimeRewards.at(minutes: number): Reward?
	for _, reward in TimeRewards.list do
		if reward.minutes == minutes then
			return reward
		end
	end
	return nil
end

return TimeRewards
