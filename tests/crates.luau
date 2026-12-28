--!strict
local Crates = require("../src/shared/Crates")
local Grades = require("../src/shared/Grades")
local Parts = require("../src/shared/Parts")

for id, crate in Crates.list do
	-- Counted in hundredths of a percent, so rounding can't hide a mistake.
	local total = 0
	for grade, chance in crate.odds do
		assert(grade >= 1 and grade <= 12 and chance > 0, `{id} has a bad row`)
		total += math.round(chance * 100)
		assert(crate.paid or grade < 10 or id == "Doomsday", `{id} gives away a Robux grade`)
	end
	assert(total == 10000, `The odds of {id} add up to {total / 100}%, not 100%`)

	-- Every grade comes up exactly as often as the odds screen says.
	local counts: { [number]: number } = {}
	for step = 0, 9999 do
		local grade = Crates.gradeFor(crate, (step + 0.5) / 10000)
		counts[grade] = (counts[grade] or 0) + 1
	end
	for grade = 1, 12 do
		local expected = math.round((crate.odds[grade] or 0) * 100)
		assert((counts[grade] or 0) == expected, `{id} gave grade {grade} {counts[grade]} times, not {expected}`)
	end
	local best, worst = Crates.gradeFor(crate, 0), Crates.gradeFor(crate, 1 - 2 ^ -53)
	assert(crate.odds[best] and crate.odds[worst] and best > worst, `{id} broke at the ends`)
end

-- Opening gives a main part of the chosen type and three smaller parts of the crate's lowest grade.
-- The design doc names their three types.
local SMALLER = { RamPlate = true, Thruster = true, HoverStabilizer = true }
local kinds = {
	Weapon = { Weapon = true },
	Movement = { Movement = true },
	Utility = { Utility = true, Structure = true },
}
for id, crate in Crates.list do
	local lowest = 12
	for grade in crate.odds do
		lowest = math.min(lowest, grade)
	end
	for _, choice in Crates.CHOICES do
		for _ = 1, 300 do
			local parts = Crates.open(crate, choice, math.random)
			assert(#parts == 4)
			local main = Parts.list[parts[1]]
			assert(kinds[choice][main.kind] and crate.odds[main.grade], `{id} gave {parts[1]} for {choice}`)
			for index = 2, 4 do
				local extra = Parts.list[parts[index]]
				local isRight = SMALLER[Parts.jobs[parts[index]]] and extra.grade == lowest
				assert(isRight, `{id} added {parts[index]}`)
			end
		end
	end
end

-- The odds screen lists every part that can come out, and its numbers add up to exactly 100%.
local function check(chances: { Crates.Chance }, title: string): { [string]: boolean }
	local listed: { [string]: boolean } = {}
	local total = 0
	for _, chance in chances do
		assert(Parts.list[chance.id] and not listed[chance.id] and chance.percent > 0, `{title} lists {chance.id}`)
		listed[chance.id] = true
		total += math.round(chance.percent * 10000)
	end
	assert(total == 1000000, `{title} adds up to {total / 10000}%`)
	return listed
end
for id, crate in Crates.list do
	for _, choice in Crates.CHOICES do
		local main, extra = Crates.chances(crate, choice)
		local mains, extras = check(main, `{id} {choice}`), check(extra, `{id} extras`)
		-- All three types are equally likely.
		local byType: { [string]: number } = {}
		for _, chance in extra do
			local job = Parts.jobs[chance.id]
			byType[job] = (byType[job] or 0) + chance.percent
		end
		for job in SMALLER do
			assert(math.abs(byType[job] - 100 / 3) < 2e-4, `{id} adds a {job} in {byType[job]}% of cases`)
		end
		for _ = 1, 300 do
			local parts = Crates.open(crate, choice, math.random)
			assert(mains[parts[1]], `{parts[1]} isn't on the odds screen of {id}`)
			assert(extras[parts[2]] and extras[parts[3]] and extras[parts[4]])
		end
	end
end
-- A grade's chance is split evenly over the weapon types, however many there are.
local weaponJobs = 0
for job in Grades.parts do
	weaponJobs += if Parts.list[`Junk{job}`].kind == "Weapon" then 1 else 0
end
local weapons = Crates.chances(Crates.list.Lockbox, "Weapon")
local best, worst = 0, 0
local types: { [string]: number } = {}
for _, chance in weapons do
	local grade, job = Parts.list[chance.id].grade, Parts.jobs[chance.id]
	best += if grade == 7 then chance.percent else 0
	worst += if grade == 3 then chance.percent else 0
	types[job] = (types[job] or 0) + (if grade == 3 then chance.percent else 0)
end
for job, percent in types do
	assert(math.abs(percent - 38 / weaponJobs) < 2e-4, `{job} doesn't come up as often as the other weapons`)
end
assert(math.abs(best - 0.5) < 1e-9 and math.abs(worst - 38) < 1e-9)

-- A long streak of bad luck ends with a Forbidden part in the 30th Kingpin Crate, and no other crate changes.
local function unlucky(): number
	return 0.999
end
local kingpin = Crates.list.Kingpin
assert(Parts.list[Crates.open(kingpin, "Weapon", unlucky, 298)[1]].grade == 9, "The guarantee came too early")
assert(Parts.list[Crates.open(kingpin, "Weapon", unlucky, 299)[1]].grade == 12, "The guarantee didn't come")
assert(Parts.list[Crates.open(Crates.list.Contraband, "Weapon", unlucky, 99)[1]].grade == 8)

-- Doomsday Crates are never sold for Scrap, and neither are the paid ones.
for id, crate in Crates.list do
	assert((crate.price ~= nil) == (id == "Rustbox" or id == "Lockbox" or id == "Warden"), `{id} has the wrong price`)
end

-- Free crates alert the server from grade 7 and paid ones from grade 11.
assert(Crates.deservesAlert(Crates.list.Lockbox, 7) and not Crates.deservesAlert(Crates.list.Doomsday, 6))
assert(Crates.deservesAlert(Crates.list.Kingpin, 11) and not Crates.deservesAlert(Crates.list.Contraband, 10))

-- Several crates opened at once share one animation and one alert, for the best part.
assert(Crates.best({ "JunkCannon", "JunkRamPlate", "RiotLeg", "StreetCannon", "RiotCannon" }) == "RiotLeg")
assert(Crates.best({ "JunkCannon", "JunkRamPlate" }) == "JunkCannon")
print("ok: every crate adds up to 100%, rolls exactly its odds and gives the chosen type")

-- Held parts never come out, and the odds screen says exactly what does. A type without parts left in a grade shares its
-- chance among the others, and the chance of the grade stays.
local HeldParts = require("../src/shared/HeldParts")
local missing = { Drone = true, Missile = true, ReverseLeg = true, Seeker = true }
local held = HeldParts.read(HeldParts.write(function(part)
	return missing[Parts.jobs[part]] == nil
end))
assert(held.JunkDrone and held.ForbiddenMissile and not held.JunkCannon, "The wrong parts are held")
assert(next(HeldParts.read(nil)) == nil, "Without the switch nothing is held")
for id, crate in Crates.list do
	for _, choice in Crates.CHOICES do
		local main, extra = Crates.chances(crate, choice, held)
		local mains = check(main, `{id} {choice} with held parts`)
		check(extra, `{id} extras with held parts`)
		local byGrade: { [number]: number } = {}
		for _, chance in main do
			assert(not held[chance.id], `{id} lists {chance.id}, which is held`)
			local grade = Parts.list[chance.id].grade
			byGrade[grade] = (byGrade[grade] or 0) + chance.percent
		end
		for grade, percent in crate.odds do
			assert(math.abs((byGrade[grade] or 0) - percent) < 1e-6, `Holding parts changed grade {grade} of {id}`)
		end
		for _ = 1, 300 do
			local parts = Crates.open(crate, choice, math.random, nil, held)
			assert(mains[parts[1]], `{id} gave {parts[1]}, which isn't on its odds screen`)
		end
	end
end
-- With no model at all, crates still work.
local everything = HeldParts.read(HeldParts.write(function()
	return false
end))
check(Crates.chances(Crates.list.Rustbox, "Weapon", everything), "Rustbox with everything held")

-- A crate's card shows the grade it gives most often, from the odds tables in the design doc.
for id, grade in { Rustbox = 1, Lockbox = 3, Warden = 5, Doomsday = 6, Contraband = 8, Kingpin = 9 } do
	assert(Crates.usualGrade(Crates.list[id]) == grade, `{id} shows the wrong grade on its card`)
end

-- Rare-drop alerts show the odds from the odds screen (Justin approved alerts with odds on 2026-12-21), and a
-- Forbidden part from a crate is announced in every server.
assert(Crates.oddsText(Crates.list.Rustbox, 1) == `{Crates.list.Rustbox.odds[1]}%`, "Whole-number odds read wrong")
for _, crate in Crates.list do
	for grade, percent in crate.odds do
		local text = Crates.oddsText(crate, grade)
		assert(text and tonumber(string.sub(text, 1, -2)) == percent, `{crate.name} grade {grade} reads {text}`)
	end
end
assert(Crates.oddsText(Crates.list.Rustbox, 12) == nil, "A grade a crate can't give has odds")
assert(Crates.goesToEveryServer(12) and not Crates.goesToEveryServer(11), "Only Forbidden parts go to every server")

-- The three changes Justin approved on 2026-12-23. The numbers are from that request, not from the code.
local warden = Crates.list.Warden

-- 1. Kingpin's chance climbs: 0.25% up to crate 280, then 2 points more with each crate, and crate 300 is certain.
-- `dry` crates without a Forbidden part are behind, so the next one is crate `dry + 1`.
local function chanceOf(dry: number, grade: number): number
	local main = Crates.chances(kingpin, "Weapon", nil, dry)
	local total = 0
	for _, chance in main do
		total += if Parts.list[chance.id].grade == grade then chance.percent else 0
	end
	return total
end
local function near(value: number, expected: number): boolean
	return math.abs(value - expected) < 1e-6
end
for crate, percent in { [1] = 0.25, [280] = 0.25, [281] = 2.25, [282] = 4.25, [299] = 38.25, [300] = 100 } do
	assert(near(chanceOf(crate - 1, 12), percent), `Crate {crate} has {chanceOf(crate - 1, 12)}%, not {percent}%`)
end
for crate = 1, 299 do
	local dry = crate - 1
	check(Crates.chances(kingpin, "Utility", nil, dry), `Kingpin crate {crate}`)
	-- The extra comes off Cataclysm, so Extinction and God stay.
	assert(near(chanceOf(dry, 10), 30) and near(chanceOf(dry, 11), 4), `Crate {crate} changed grade 10 or 11`)
	assert(near(chanceOf(dry, 9), 65.75 - (chanceOf(dry, 12) - 0.25)), `Crate {crate} took the climb from elsewhere`)
end
check(Crates.chances(kingpin, "Utility", nil, 299), "Kingpin crate 300")
-- What the server rolls follows the same numbers: on crate 282 a Forbidden part comes in 425 of 10,000 rolls.
local forbidden = 0
for step = 0, 9999 do
	forbidden += if Crates.gradeFor(kingpin, (step + 0.5) / 10000, 281) == 12 then 1 else 0
end
assert(forbidden == 425, `Crate 282 rolled a Forbidden part {forbidden} times in 10,000`)
-- A chase, from its first crate to the Forbidden part, computed from the listed odds.
local left, average, last = 1, 0, 0
for crate = 1, 300 do
	average += left
	last = if crate == 300 then left else last
	left *= 1 - chanceOf(crate - 1, 12) / 100
end
assert(math.abs(average - 205.7) < 0.05, `A chase takes {average} crates on average, not 205.7`)
assert(math.abs(last * 100 - 0.56) < 0.005, `{last * 100}% of chases reach crate 300, not 0.56%`)
assert(left < 1e-12, "A chase went past crate 300")

-- The alert tells the true chance of the crate that held the part: the third of ten opened after 279 is crate 282.
local bundle: { string } = {}
for number = 1, 10 do
	table.insert(bundle, if number == 3 then "ForbiddenLeg2" else "CataclysmLeg")
	table.move({ "CataclysmThruster", "CataclysmThruster", "CataclysmThruster" }, 1, 3, #bundle + 1, bundle)
end
assert(Crates.oddsText(kingpin, 12, Crates.dryAtBest(bundle, 279)) == "4.25%", "The alert has the wrong chance")
assert(Crates.oddsText(kingpin, 12, 299) == "100%" and Crates.oddsText(kingpin, 12) == "0.25%")

-- 2. The marked part. From crate 281 on a Forbidden part is always that one, whatever kind was picked.
local mark = "ForbiddenLeg2"
assert(Crates.canMark(mark) and Crates.canMark("ForbiddenShield") and Crates.canMark("ForbiddenRailgun3"))
assert(not Crates.canMark("GodLeg") and not Crates.canMark("Banana") and not Crates.canMark(""))
local function forbiddenIn(chances: { Crates.Chance }): { Crates.Chance }
	local found: { Crates.Chance } = {}
	for _, chance in chances do
		if Parts.list[chance.id].grade == 12 then
			table.insert(found, chance)
		end
	end
	return found
end
local function always(value: number): () -> number
	return function()
		return value
	end
end
for _, choice in Crates.CHOICES do
	for _, dry in { 280, 298, 299 } do
		local main = Crates.chances(kingpin, choice, nil, dry, mark)
		check(main, `Kingpin {choice} with a mark at {dry}`)
		local found = forbiddenIn(main)
		assert(#found == 1 and found[1].id == mark, `Crate {dry + 1} can give another Forbidden part than the mark`)
		assert(near(found[1].percent, chanceOf(dry, 12)), "The mark doesn't have the whole Forbidden chance")
		assert(Crates.open(kingpin, choice, always(0), dry, nil, mark)[1] == mark, `Crate {dry + 1} ignored the mark`)
	end
	-- Before crate 281 the mark changes nothing.
	for _, dry in { 0, 279 } do
		local with = Crates.chances(kingpin, choice, nil, dry, mark)
		local without = Crates.chances(kingpin, choice, nil, dry)
		assert(#with == #without and #forbiddenIn(with) > 1)
		for index, chance in with do
			assert(chance.id == without[index].id and chance.percent == without[index].percent)
		end
		local plain = Crates.open(kingpin, choice, always(0), dry)[1]
		assert(Crates.open(kingpin, choice, always(0), dry, nil, mark)[1] == plain)
	end
end
-- A marked part that is held back later leaves the crate as it was without a mark. It can't be marked either.
local noMark: { [string]: boolean } = { [mark] = true }
assert(not Crates.canMark(mark, noMark), "A held part was marked")
for _, chance in forbiddenIn((Crates.chances(kingpin, "Weapon", noMark, 290, mark))) do
	assert(Parts.list[chance.id].kind == "Weapon", "A held mark still changed the crate")
end
assert(Parts.list[Crates.open(kingpin, "Weapon", always(0), 290, noMark, mark)[1]].kind == "Weapon")
-- No other crate knows about the mark.
assert(Crates.open(Crates.list.Contraband, "Weapon", always(0), 299, nil, mark)[1] ~= mark)
-- Opened at once, each crate counts on its own: from 279 dry the first is crate 280, without the mark, and the
-- second is crate 281, with it.
local parts, dry = Crates.openMany(kingpin, "Weapon", always(0.999), 3, 279, nil, mark)
assert(#parts == 12 and dry == 282, `Three unlucky crates left the counter at {dry}`)
-- A roll of 0.03 is above the 0.25% of crate 280 and under the 4.25% of crate 282.
parts, dry = Crates.openMany(kingpin, "Weapon", always(0.03), 3, 279, nil, mark)
assert(Parts.list[parts[1]].grade ~= 12 and Parts.list[parts[5]].grade ~= 12 and parts[9] == mark and dry == 0)

-- 3. Ten Warden Crates at once always hold a Siege part or better.
local function mains(all: { string }): { number }
	local grades: { number } = {}
	for index = 1, #all, 4 do
		table.insert(grades, Parts.list[all[index]].grade)
	end
	return grades
end
for _, choice in Crates.CHOICES do
	-- The unluckiest rolls give Riot every time, so only the tenth gets better, and only to Siege.
	local ten = Crates.openMany(warden, choice, always(0.999), 10, 0)
	for number, grade in mains(ten) do
		assert(grade == (if number == 10 then 6 else 4), `Unlucky {choice} crate {number} of ten has grade {grade}`)
	end
	assert(kinds[choice][Parts.list[ten[37]].kind], "The promised part isn't of the chosen type")
	-- With nine there is no promise.
	for _, grade in mains((Crates.openMany(warden, choice, always(0.999), 9, 0))) do
		assert(grade == 4, "Fewer than ten made a promise")
	end
end
-- Rolls for one main part and three smaller parts, crate by crate.
local function script(mainRolls: { number }): () -> number
	local drawn = 0
	local rolls = 0
	return function()
		-- Each crate draws its grade first, then type and design for each of its four parts.
		drawn += 1
		if (drawn - 1) % 9 == 0 then
			rolls += 1
			return mainRolls[rolls]
		end
		return 0
	end
end
local riot, siege, warlord = 0.999, 0.1, 0.02
assert(Crates.gradeFor(warden, siege) == 6 and Crates.gradeFor(warden, warlord) == 7)
-- A Siege part among the first nine is enough, and a better tenth stays.
local early = { siege, riot, riot, riot, riot, riot, riot, riot, riot, riot }
assert(mains((Crates.openMany(warden, "Weapon", script(early), 10, 0)))[10] == 4, "The promise was kept twice")
local late = { riot, riot, riot, riot, riot, riot, riot, riot, riot, warlord }
assert(mains((Crates.openMany(warden, "Weapon", script(late), 10, 0)))[10] == 7, "A better tenth part was lost")
-- No other crate promises anything.
for _, grade in mains((Crates.openMany(Crates.list.Lockbox, "Weapon", always(0.999), 10, 0))) do
	assert(grade == 3, "A Lockbox made a promise")
end
print("ok: the climb, the marked part and the ten Wardens work as approved")

-- One crate is "1 crate", not "1 crates".
assert(Crates.sinceText(1, "Godly") == "1 crate since your last Godly part")
assert(Crates.sinceText(0, "Godly") == "0 crates since your last Godly part")
assert(Crates.sinceText(12, "Godly") == "12 crates since your last Godly part")
