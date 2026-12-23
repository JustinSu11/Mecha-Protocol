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
