--!strict
-- The results show each player one number from the match in big, as Call of Duty Warzone does.
local BestStat = require("../src/shared/BestStat")

local function shows(pick: BestStat.Pick?, title: string, note: string)
	assert(pick, `Nothing shows instead of {title}`)
	assert(pick.title == title and pick.note == note, `Shows {pick.title}, {pick.note} instead of {title}, {note}`)
end

-- Sixteen fighters: fifteen others who each did 1,000 damage and destroyed one mech.
local function others(): { BestStat.Stats }
	local list: { BestStat.Stats } = {}
	for _ = 1, 15 do
		table.insert(list, { damage = 1000, kills = 1 })
	end
	return list
end

shows(BestStat.pick({ damage = 2140, kills = 1 }, others(), {}), "2,140 DAMAGE", "Most in the match")

-- First place beats second, however far above the average the second is.
local crowd = others()
crowd[1].longest, crowd[2].damage = 900, 3000
shows(BestStat.pick({ damage = 2000, longest = 910 }, crowd, {}), "910 STUD HIT", "Most in the match")
shows(BestStat.pick({ damage = 2000, longest = 800 }, crowd, { longest = 800 }), "2,000 DAMAGE", "Your best yet")

-- Two firsts: the one furthest above the match's average wins. 4 mechs are further above 1 than 1,100 is above 1,000.
shows(BestStat.pick({ damage = 1100, kills = 4 }, others(), {}), "4 MECHS DESTROYED", "Most in the match")

-- A personal best beats second place. It has to beat the old one, not only reach it.
crowd = others()
crowd[1].damage, crowd[2].parts = 5000, 30
local mine = { damage = 2000, parts = 12 }
shows(BestStat.pick(mine, crowd, { damage = 9000, parts = 11 }), "12 PARTS BROKEN OFF", "Your best yet")
-- Without a new best both are only second, and the parts are further above the average.
shows(BestStat.pick(mine, crowd, { damage = 9000, parts = 12 }), "12 PARTS BROKEN OFF", "2nd of 16")

-- Sharing first place is said as it is, and ranks after having it alone.
shows(BestStat.pick({ kills = 1 }, others(), { kills = 3 }), "1 MECH DESTROYED", "Tied for most in the match")

-- Places further down read right.
for place, words in { [3] = "3rd", [11] = "11th", [13] = "13th" } do
	local field = others()
	for index, other in field do
		other.damage = if index < place then 2000 else 10
	end
	shows(BestStat.pick({ damage = 100 }, field, { damage = 100 }), "100 DAMAGE", `{words} of 16`)
end

-- Surviving only counts for whoever lived longest or in the top 3.
local function lived(longer: number): { BestStat.Stats }
	local field: { BestStat.Stats } = {}
	for index = 1, 15 do
		table.insert(field, { damage = 500, survived = if index <= longer then 200 else 30 })
	end
	return field
end
shows(BestStat.pick({ damage = 100, survived = 125 }, lived(0), {}), "2:05 SURVIVED", "Most in the match")
shows(BestStat.pick({ damage = 100, survived = 125 }, lived(2), { damage = 100 }), "2:05 SURVIVED", "Your best yet")
shows(BestStat.pick({ damage = 100, survived = 125 }, lived(3), { damage = 100 }), "100 DAMAGE", "16th of 16")
-- With everyone still standing at the end, nobody is shown for it.
local all = lived(15)
shows(BestStat.pick({ damage = 100, survived = 200 }, all, { damage = 100 }), "100 DAMAGE", "16th of 16")

-- A 0 never wins, and with nothing to show, nothing shows.
assert(BestStat.pick({ damage = 0, kills = 0 }, { { damage = 0, kills = 0 } }, {}) == nil, "Shows a 0")
assert(BestStat.pick({}, others(), {}) == nil, "Shows something out of nothing")

-- The save keeps the best of every number, and a worse match never lowers it.
local feats = { Kills = 7 }
BestStat.keep(feats, { damage = 2140, kills = 3, survived = 0 })
BestStat.keep(feats, { damage = 900, kills = 5 })
local bests = BestStat.bests(feats)
assert(bests.damage == 2140 and bests.kills == 5 and bests.survived == nil, "The bests are wrong")
assert(feats.Kills == 7, "A best overwrote a feat")

print("ok: the best stat is true, and the most telling one")
