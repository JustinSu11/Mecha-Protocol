--!strict
local CrateDrops = require("../src/server/CrateDrops")

-- Monday 2026-12-14 at 00:00 UTC.
local MONDAY = 1797206400
local DAY = 86400

local function fresh(): CrateDrops.Drops
	return { fights = 0, dry = 0, day = 0, week = 0, weekFights = 0 }
end
local function finish(drops: CrateDrops.Drops, roll: number, now: number): string
	return table.concat(CrateDrops.finishFight(drops, roll, now), " ")
end

-- Every third fight gives a crate, and the first one each day is at least a Lockbox.
local drops = fresh()
assert(finish(drops, 0.9, MONDAY) == "" and finish(drops, 0.9, MONDAY) == "")
assert(finish(drops, 0.9, MONDAY) == "Lockbox", "The first crate of the day was a Rustbox")
for _ = 1, 2 do
	assert(finish(drops, 0.9, MONDAY) == "")
end
assert(finish(drops, 0.9, MONDAY) == "Rustbox")
for _ = 1, 2 do
	finish(drops, 0.9, MONDAY + DAY)
end
assert(finish(drops, 0.9, MONDAY + DAY) == "Lockbox", "A new day starts again")

-- The odds, including both ends of each.
local counts: { [string]: number } = {}
for step = 0, 999 do
	local one: CrateDrops.Drops =
		{ fights = 2, dry = 0, day = MONDAY // DAY, week = (MONDAY // DAY + 3) // 7, weekFights = 2 }
	local id = finish(one, (step + 0.5) / 1000, MONDAY)
	counts[id] = (counts[id] or 0) + 1
end
assert(counts.Rustbox == 620 and counts.Lockbox == 280 and counts.Warden == 80 and counts.Doomsday == 20)

-- The 15th fight of a week adds a Warden Crate, once. Sunday night and Monday are different weeks.
local busy = fresh()
local wardens = 0
for _ = 1, 40 do
	for _, id in CrateDrops.finishFight(busy, 0.9, MONDAY) do
		wardens += if id == "Warden" then 1 else 0
	end
end
assert(wardens == 1 and busy.weekFights == 40)
CrateDrops.finishFight(busy, 0.9, MONDAY + 7 * DAY - 1)
assert(busy.weekFights == 41, "The week ended early")
CrateDrops.finishFight(busy, 0.9, MONDAY + 7 * DAY)
assert(busy.weekFights == 1, "A new week starts on Monday")

-- However bad the luck, the 40th crate is a Doomsday Crate, and the count starts again.
local unlucky = fresh()
local crates = 0
for _ = 1, 240 do
	for _, id in CrateDrops.finishFight(unlucky, 0.9, MONDAY) do
		if id ~= "Warden" then
			crates += 1
			assert((id == "Doomsday") == (crates % 40 == 0), `Crate {crates} was a {id}`)
		end
	end
end
assert(crates == 80)
print("ok: every third fight, daily Lockbox, odds, weekly Warden Crate and the guarantee")
