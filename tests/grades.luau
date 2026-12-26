--!strict
local fs = require("@lune/fs")

local BuildRules = require("../src/shared/BuildRules")
local Grades = require("../src/shared/Grades")
local Parts = require("../src/shared/Parts")

-- Every job has a part in every grade, and no two parts share a name, further designs included. The free rods are the exception: like
-- Robocraft's they come in one kind only, the first grade.
local names: { [string]: boolean } = {}
local counts: { [string]: number } = {}
for id, part in Parts.list do
	-- Body blocks have no grades. tests/chassis.luau checks them.
	if Parts.block[id] then
		continue
	end
	local job = Parts.jobs[id]
	local first = `{Grades.names[part.grade]}{job}`
	assert(job and Parts.first[id] == first, `{id} doesn't match its grade and job`)
	-- "War Path" and "Warpath" count as the same name.
	local plainName = string.gsub(string.lower(part.name), "%W", "")
	assert(not names[plainName], `Two parts are called {part.name}`)
	names[plainName] = true
	counts[job] = (counts[job] or 0) + (if id == first then 1 else 0)
end
for job, count in counts do
	local chassis = Grades.parts[job] == nil and BuildRules.FREE[`Junk{job}`] == true
	assert(count == (if chassis then 1 else #Grades.names), `{job} has {count} grades`)
end

-- Each step adds 5% of the Junk value to Power and to what the part is good at. Both cannons have the plain style.
local junk, better = Parts.list.JunkCannon, Parts.list.ColossusCannon
assert(better.name == "Groundbreaker" and better.grade == 8 and better.power == 135)
assert(better.health == math.round(305 * 1.35) and junk.health == 305, "Making a higher grade changed the Junk part")
assert(junk.gun and better.gun and math.abs(better.gun.damage - 224 * 1.35) < 1e-6)
assert(better.gun.cooldown == junk.gun.cooldown and better.gun.range == junk.gun.range)
assert(junk.gun.damage == 224)
local leg = Parts.list.MilitaryLeg
assert(leg.speed == 205 and leg.carry == 144 and leg.power == 96, "A higher grade carries more but isn't faster")
assert(Parts.list.SalvageSpiderLeg.power % 1 == 0, "Power stays a whole number")

local forbidden = Parts.list.ForbiddenCannon
assert(forbidden.name == "World-Breaker" and forbidden.grade == 12 and forbidden.power == 155)

-- What players read for each grade, as in the table in docs/DESIGN.md. Until 2026-12-25 grade 9 was called Cataclysm and
-- grade 12 Forbidden. The IDs above still say so, because saves use them.
assert(
	table.concat(Grades.shown, " ")
		== "Junk Salvage Street Riot Military Siege Warlord Colossus Meltdown Extinction God Calamity"
)
assert(Grades.one(12) == "a Calamity" and Grades.one(10) == "an Extinction" and Grades.one(1) == "a Junk")
-- Only `Grades.shown` may reach the screen. The grade folders in the shared place still have the old names, so GradeEffects reads those.
for _, file in fs.readDir("src/client") do
	if string.match(file, "%.luau$") and file ~= "GradeEffects.luau" then
		local source = fs.readFile(`src/client/{file}`)
		assert(not string.find(source, "Grades.names[", 1, true), `{file} shows a grade's old name`)
	end
end

local seen: { [string]: boolean } = {}
for _, color in Grades.colors do
	assert(string.match(color, "^%x%x%x%x%x%x$") and not seen[color], `{color} is a bad grade color`)
	seen[color] = true
end
assert(#Grades.colors == #Grades.names, "Every grade needs a color")

-- Every weapon is better at dealing damage than an ordinary part, which can only bump into things.
for id, part in Parts.list do
	assert(part.kind ~= "Weapon" or part.gun or part.cut, `{id} counts as a weapon but isn't one`)
end
local fist = Parts.list.ForbiddenFist.gun
assert(fist and fist.punch and fist.range == 70, "A higher grade fist doesn't punch")
print("ok: a part for each job and grade, names, and stats")
