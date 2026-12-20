--!strict
local Archive = require("../src/shared/Archive")
local Crates = require("../src/shared/Crates")
local WeeklyRewards = require("../src/shared/WeeklyRewards")

-- Every place on the board gets something, and nobody below it does.
local function given(place: number): string
	local reward = WeeklyRewards.forPlace(place)
	return if reward then `{reward.count} {reward.crate}` else "nothing"
end
assert(given(1) == "1 Doomsday" and given(3) == "1 Doomsday" and given(4) == "2 Warden" and given(10) == "2 Warden")
assert(given(11) == "1 Warden" and given(50) == "1 Warden" and given(51) == "nothing")
assert(Archive.BOARD_SIZE == 50, "The board doesn't show everyone who gets a reward")
for place = 1, 50 do
	local reward = assert(WeeklyRewards.forPlace(place))
	assert(Crates.list[reward.crate] and not Crates.list[reward.crate].paid)
end
assert(WeeklyRewards.hasTitle(3) and not WeeklyRewards.hasTitle(4))

-- A week is only paid once its scores have settled. Monday 14 December 2026 00:00 UTC.
local monday = 1797206400
local week = Archive.week(monday)
assert(WeeklyRewards.lastWeek(monday) == week - 2, "Paid while scores were still coming in")
assert(WeeklyRewards.lastWeek(monday + 600) == week - 1 and WeeklyRewards.lastWeek(monday + 6 * 86400) == week - 1)

local function due(paid: number, ...: number): string
	return table.concat(WeeklyRewards.due(paid, { ... }, 100), " ")
end
assert(due(99, 99) == "100")
assert(due(98) == "99 100", "A scored week that was never noted down went unpaid")
assert(due(0) == "96 97 98 99 100", "Only recent weeks are looked up without a note")
assert(due(100, 100) == "" and due(100, 101) == "" and due(101, 90) == "", "Paid for a week twice")
assert(due(80, 90) == "90 96 97 98 99 100", "A player who was away lost their reward")
assert(due(99, 101) == "100", "Playing on after the reset lost the reward")
assert(due(90, 90) == "96 97 98 99 100", "Paid again for the last week they scored in")
assert(due(98, 99, 100) == "99 100", "Scoring in the new week lost the reward of the one before")
assert(due(98, 100, 99, 97) == "99 100", "Paying a newer week first would skip the older one")

-- The scored weeks survive storage, and older records only had the last one.
local weeks = WeeklyRewards.addWeek(WeeklyRewards.addWeek({}, 99), 100)
assert(table.concat(WeeklyRewards.addWeek(weeks, 100), " ") == "99 100", "A week was added twice")
assert(table.concat(WeeklyRewards.readWeeks(weeks, 100), " ") == "99 100")
assert(table.concat(WeeklyRewards.readWeeks(nil, 99), " ") == "99" and #WeeklyRewards.readWeeks(nil, nil) == 0)
assert(#WeeklyRewards.readWeeks({ "x", 1.5 }, 99) == 0)

-- A note that was only saved much later never takes the place of a newer build.
assert(WeeklyRewards.replacesBuild(nil, 100, 155) and WeeklyRewards.replacesBuild(99, 100, 155))
assert(WeeklyRewards.replacesBuild(100, 100, 5), "A new match didn't update the build")
assert(not WeeklyRewards.replacesBuild(100, 100, 35) and not WeeklyRewards.replacesBuild(101, 100, 0))

for later = 101, 110 do
	weeks = WeeklyRewards.addWeek(weeks, later)
end
assert(table.concat(weeks, " ") == "106 107 108 109 110", "The list kept growing")
print("ok: places, titles, settled weeks, long breaks and no double pay")
