--!strict
-- Expected values come from "How players earn them" in docs/DESIGN.md.
local CrateDrops = require("../src/server/CrateDrops")

-- Monday 2026-12-14 at 00:00 UTC.
local MONDAY = 1797206400
local DAY = 86400

local function fresh(): CrateDrops.Drops
	return { fights = 0, dry = 0, day = 0, week = 0, weekFights = 0 }
end

-- Single fights drop no crates: the day's crates come from the match rewards.
-- The 15th fight of a week gives a Warden Crate, once.
local busy = fresh()
local given: { string } = {}
for _ = 1, 40 do
	for _, id in CrateDrops.finishFight(busy, MONDAY) do
		table.insert(given, id)
	end
end
assert(table.concat(given, " ") == "Warden", `40 fights gave {table.concat(given, " ")}`)
assert(busy.weekFights == 40)
assert(CrateDrops.FIGHTS_FOR_WARDEN == 15 and CrateDrops.fightsThisWeek(busy, MONDAY + 6 * DAY) == 40)
assert(CrateDrops.fightsThisWeek(busy, MONDAY + 7 * DAY) == 0, "Last week's fights still count")

-- Sunday night and Monday are different weeks.
CrateDrops.finishFight(busy, MONDAY + 7 * DAY - 1)
assert(busy.weekFights == 41, "The week ended early")
CrateDrops.finishFight(busy, MONDAY + 7 * DAY)
assert(busy.weekFights == 1, "A new week starts on Monday")
print("ok: no crate from single fights, weekly Warden Crate")
