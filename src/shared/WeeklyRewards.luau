--!strict
-- What the top players of a finished leaderboard week get, and which weeks a player still has to be paid for.
local Archive = require("./Archive")
local Crates = require("./Crates")

local WeeklyRewards = {}

export type Reward = { crate: string, count: number }

WeeklyRewards.TITLE = "Top of the Heap"
WeeklyRewards.TITLE_PLACES = 3
-- A match that ends right at the reset can still add its score a little later, and servers keep a board for 5 minutes.
local SETTLES_IN = 600

-- How many scored weeks are remembered. Each one is paid on the first visit after it ends, so a few are plenty.
local MOST_WEEKS = 5

-- This many finished weeks are always looked up, because noting down a scored week can fail. Servers share each board
-- between their players, so this takes few requests.
local ALWAYS_CHECKED = 5

-- A player can't finish another match this soon after one, in seconds.
local NEXT_MATCH_AFTER = 30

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

-- Reads the weeks a player scored in without trusting them. Older records only have `latest`, the last one.
function WeeklyRewards.readWeeks(raw: unknown, latest: number?): { number }
	if type(raw) ~= "table" then
		return if latest then { latest } else {}
	end
	local weeks: { number } = {}
	for _, week in raw :: { [unknown]: unknown } do
		if type(week) == "number" and week % 1 == 0 then
			table.insert(weeks, week)
		end
	end
	return weeks
end

-- The list with one more week in it. The oldest ones drop out.
function WeeklyRewards.addWeek(weeks: { number }, week: number): { number }
	local kept = table.clone(weeks)
	if not table.find(kept, week) then
		table.insert(kept, week)
	end
	table.sort(kept)
	while #kept > MOST_WEEKS do
		table.remove(kept, 1)
	end
	return kept
end

-- Whether a match of `week` gives a player's record a new build to show. `stored` is the week of the build it has now.
-- `age` is how many seconds ago the match ended. A late save can't know which of two builds from the same week is
-- newer, so it leaves the stored one.
function WeeklyRewards.replacesBuild(stored: number?, week: number, age: number): boolean
	return stored == nil or stored < week or (stored == week and age < NEXT_MATCH_AFTER)
end

-- The weeks to look a player up in, oldest first. `paid` is the last week they were paid for, `scored` has the ones
-- they scored in, and `last` is the latest finished one.
function WeeklyRewards.due(paid: number, scored: { number }, last: number): { number }
	local weeks: { number } = {}
	for _, week in scored do
		if week > paid and week <= last - ALWAYS_CHECKED then
			table.insert(weeks, week)
		end
	end
	table.sort(weeks)
	for week = math.max(paid + 1, last - ALWAYS_CHECKED + 1), last do
		table.insert(weeks, week)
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
	return place <= WeeklyRewards.TITLE_PLACES
end

function WeeklyRewards.describe(place: number, reward: Reward): string
	return `Weekly leaderboard: #{place}\nYou got {reward.count} x {Crates.list[reward.crate].name}`
end

return WeeklyRewards
