--!strict
local Aim = require("../src/shared/Aim")
local Grades = require("../src/shared/Grades")
local Parts = require("../src/shared/Parts")

-- Every job has one part in every grade, and no two parts share a name.
local names: { [string]: boolean } = {}
local counts: { [string]: number } = {}
for id, part in Parts.list do
	local job = Parts.jobs[id]
	assert(job and id == `{Grades.names[part.grade]}{job}`, `{id} doesn't match its grade and job`)
	assert(not names[part.name], `Two parts are called {part.name}`)
	names[part.name] = true
	counts[job] = (counts[job] or 0) + 1
end
for job, count in counts do
	assert(count == #Grades.names, `{job} has {count} grades`)
end

-- Each step adds 5% of the Junk value to Power and to what the part is good at.
local junk, military = Parts.list.JunkCannon, Parts.list.MilitaryCannon
assert(military.name == "Longbow" and military.grade == 5 and military.power == 120)
assert(military.health == 240 and junk.health == 200, "Making a higher grade changed the Junk part")
assert(junk.gun and military.gun and math.abs(military.gun.damage - 144) < 1e-6)
assert(military.gun.cooldown == junk.gun.cooldown and military.gun.range == junk.gun.range)
assert(junk.gun.damage == 120)
local leg = Parts.list.SiegeLeg
assert(leg.speed == 60 and leg.carry == 150 and leg.power == 100, "A higher grade carries more but isn't faster")
assert(Parts.list.SalvageSpiderLeg.power % 1 == 0, "Power stays a whole number")

local forbidden = Parts.list.ForbiddenCannon
assert(forbidden.name == "World-Breaker" and forbidden.grade == 12 and forbidden.power == 155)

local seen: { [string]: boolean } = {}
for _, color in Grades.colors do
	assert(string.match(color, "^%x%x%x%x%x%x$") and not seen[color], `{color} is a bad grade color`)
	seen[color] = true
end
assert(#Grades.colors == #Grades.names, "Every grade needs a color")

-- Every weapon is better at dealing damage than an ordinary part, which can only bump into things.
for id, part in Parts.list do
	assert(part.kind ~= "Weapon" or part.gun or (part.impact or 0) > 2, `{id} counts as a weapon but isn't one`)
end
local fist = Parts.list.ForbiddenFist.gun
assert(fist and fist.punch and fist.range == 70, "A higher grade fist doesn't punch")

-- Joints work the same at every grade.
local build = {
	{ id = "JunkCpu" },
	{ id = "RiotHinge", parent = 1, snap = 1 },
	{ id = "SiegeCannon", parent = 2, snap = 1 },
}
assert(Aim.reach(build, 3) == 90)
print("ok: one part for each job and grade, names, stats and joints")
