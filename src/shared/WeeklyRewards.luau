--!strict
-- What the top players of a finished leaderboard week get, and which weeks a player still has to be paid for.
local Archive = require("./Archive")
local Crates = require("./Crates")

local WeeklyRewards = {}

export type Reward = { crate: string, count: number }

WeeklyRewards.TITLE = "Top of the Heap"
local TITLE_PLACES = 3
-- A match that ends right at the reset can still add its score a little later, and servers keep a board for 5 minutes.
local SETTLES_IN = 600

-- `last` is the lowest place that gets the reward.
local PLACES: { { last: number, reward: Reward } } = {
	{ last = 3, reward = { crate = "Doomsday", count = 1 } },
	{ last = 10, reward = { crate = "Warden", count = 2 } },
	{ last = 50, reward = { crate = "Warden", count = 1 } },
}

-- The latest week whose places can't change anymore. `now` is in seconds, as given by os.time.
function WeeklyRewards.lastWeek(now: number): number
	return Archive.week(now - SETTLES_IN) - 1
end

-- The weeks to look a player up in, oldest first. `paid` is the last week they were paid for, `scored` the last one
-- they scored in, and `last` the latest finished one.
function WeeklyRewards.due(paid: number, scored: number?, last: number): { number }
	local weeks: { number } = {}
	if scored and scored > paid and scored < last then
		table.insert(weeks, scored)
	end
	if last > paid then
		-- Someone who played on after the reset already has a score in the new week, so always look here too.
		table.insert(weeks, last)
	end
	return weeks
end

function WeeklyRewards.forPlace(place: number): Reward?
	for _, entry in PLACES do
		if place <= entry.last then
			return entry.reward
		end
	end
	return nil
end

function WeeklyRewards.hasTitle(place: number): boolean
	return place <= TITLE_PLACES
end

function WeeklyRewards.describe(place: number, reward: Reward): string
	return `You finished #{place} on a weekly leaderboard! You got {reward.count} x {Crates.list[reward.crate].name}`
end

return WeeklyRewards
