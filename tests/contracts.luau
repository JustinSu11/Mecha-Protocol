--!strict
local Achievements = require("../src/shared/Achievements")
local Contracts = require("../src/shared/Contracts")
local Crates = require("../src/shared/Crates")

-- Every contract has its own ID and name, counts a real feat and gives a free crate without grade 7 or higher.
local seen: { [string]: boolean } = {}
for _, tier in Contracts.tiers do
	for _, item in tier do
		assert(not seen[item.id] and not seen[item.name], `{item.id} is in the list twice`)
		seen[item.id], seen[item.name] = true, true
		assert(Achievements.FEATS[item.feat] and item.goal >= 1 and item.goal % 1 == 0, `{item.id} has a bad goal`)
		local crate = Crates.list[item.crate]
		assert(crate and not crate.paid and Contracts.describe(item) == crate.name, `{item.id} has a bad crate`)
		for grade = 7, 12 do
			assert(not crate.odds[grade], `{item.id} gives a crate that can hold grade {grade}`)
		end
		assert(Contracts.get(item.id) == item)
	end
end
assert(Contracts.get("NoSuchThing") == nil)

-- Every day has three that count different things, the same for everyone, and the days differ.
local kinds: { [string]: boolean } = {}
for day = 20000, 20400 do
	local today = Contracts.on(day)
	assert(#today == 3 and #Contracts.on(day) == 3)
	for index, item in today do
		assert(item == Contracts.on(day)[index], "The same day gave two different contracts")
		for other = 1, index - 1 do
			assert(today[other].feat ~= item.feat, `Day {day} counts {item.feat} twice`)
		end
	end
	kinds[`{today[1].id} {today[2].id} {today[3].id}`] = true
	local next = Contracts.on(day + 1)
	assert(today[1] ~= next[1] or today[2] ~= next[2] or today[3] ~= next[3], `Day {day} came twice in a row`)
end
local count = 0
for _ in kinds do
	count += 1
end
assert(count >= 6, `Only {count} different days`)

local function match(damage: number, kills: number, won: boolean): Achievements.Match
	local list: { Achievements.Kill } = {}
	for _ = 1, kills do
		table.insert(list, { targetPower = 800, means = "Shot" })
	end
	return { power = 800, damage = damage, kills = list, won = won }
end

-- Find a day with "Destroy 3 mechs" and "Win a match" to count on.
local day = 20000
local function has(id: string): boolean
	for _, item in Contracts.on(day) do
		if item.id == id then
			return true
		end
	end
	return false
end
while not (has("Fights2") and has("Kills3") and has("Wins1")) do
	day += 1
	assert(day < 20400, "No day has these three")
end
local kills3 = assert(Contracts.get("Kills3"))
local daily: Contracts.Daily = { day = 0, progress = {} }

-- Standing still counts for nothing.
local finished = Contracts.count(daily, day, match(0, 0, true))
assert(#finished == 0 and Contracts.progress(daily, day, kills3) == 0)

finished = Contracts.count(daily, day, match(500, 2, false))
assert(#finished == 0 and Contracts.progress(daily, day, kills3) == 2)

-- Each one gives its crate once, when it reaches its goal, and never again that day.
finished = Contracts.count(daily, day, match(500, 5, true))
assert(#finished == 3, "Three finished contracts didn't give three crates")
assert(Contracts.progress(daily, day, kills3) == 3, "Progress went past the goal")
finished = Contracts.count(daily, day, match(500, 5, true))
assert(#finished == 0, "A finished contract gave its crate twice")

-- The next day starts from nothing and can pay again. Yesterday's progress is gone, with no penalty.
assert(Contracts.progress(daily, day + 1, kills3) == 0)
finished = Contracts.count(daily, day + 1, match(9000, 9, true))
assert(#finished > 0 and daily.day == day + 1, "A new day gave nothing")
for _, item in Contracts.on(day) do
	local isToday = false
	for _, other in Contracts.on(day + 1) do
		isToday = isToday or other == item
	end
	assert(isToday or daily.progress[item.id] == nil, "Yesterday's progress was kept")
end

print("ok: daily contracts")
