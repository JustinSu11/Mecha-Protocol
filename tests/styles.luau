--!strict
local fs = require("@lune/fs")

local Grades = require("../src/shared/Grades")
local MechStats = require("../src/shared/MechStats")
local Parts = require("../src/shared/Parts")
local Styles = require("../src/shared/Styles")

-- The roster in the design doc, by the three parts at the end of each row.
local rows: { [string]: string } = {}
for line in string.gmatch(fs.readFile("docs/DESIGN.md"), "[^\r\n]+") do
	local style, parts = string.match(line, "^| [^|]+ | ([^|]+) | [^|]+ | [^|]+ | [^|]+ | ([^|]+%)) |$")
	if style and parts then
		rows[parts] = style
	end
end

for job in Grades.parts do
	local set = Styles.list[job]
	assert(set and #set.order == #Grades.names and #set.styles == 4, `{job} needs 4 styles and one for each grade`)
	assert(string.sub(set.order, 1, 1) == "A", `The Junk {job} has to be plain`)
	-- Each style comes once in grades 1 to 4, 5 to 8 and 9 to 12.
	for band = 1, 9, 4 do
		for _, letter in { "A", "B", "C", "D" } do
			assert(string.find(string.sub(set.order, band, band + 3), letter, 1, true), `{job} misses {letter}`)
		end
	end
	for index, style in set.styles do
		local parts: { string } = {}
		for grade, gradeName in Grades.names do
			if Styles.of(job, grade) == style then
				table.insert(parts, `{Parts.list[gradeName .. job].name} ({gradeName})`)
			end
		end
		local listed = table.concat(parts, ", ")
		assert(rows[listed] == style.name, `The design doc has no row for {job} {style.name}: {listed}`)
		-- The first style is the plain one. Nothing is better than it without paying for that.
		local isBetter = style.gains ~= nil or style.passive ~= nil
		assert(index == 1 or isBetter == (style.pays ~= nil), `{job} {style.name} gets something for nothing`)
		-- Spin-up has its own price built in.
		local changes = style.times ~= nil or style.sets ~= nil or style.passive == "Spin-up"
		assert(changes == (style.pays ~= nil), `{job} {style.name} doesn't do it`)
	end
end

-- Parts of one type and grade are worth the same, so only size and Power are fixed.
for id, part in Parts.list do
	if Parts.block[id] then
		continue
	end
	local junk = Parts.list[`Junk{Parts.jobs[id]}`]
	assert(table.concat(part.size, " ") == table.concat(junk.size, " "), `{id} has another size`)
	assert(part.power == math.round(junk.power * (1 + Grades.STEP * (part.grade - 1))), `{id} has another Power`)
end

local plain, racer = Parts.list.JunkWheel, Parts.list.StreetWheel
assert(racer.speed == 132 and racer.carry and math.abs(racer.carry - 60 * 1.1 * 0.75) < 1e-6 and racer.health == 248)
assert(Parts.list.SalvageWheel.climb == 0.8 and plain.climb == 0.4)
local fist = Parts.list.RiotFist.gun
assert(fist and fist.range == 100 and fist.cooldown == 1, "A long fist reaches 100 studs")
assert(Parts.list.StreetTail.impact and not Parts.list.JunkTail.impact, "Only a spiked tail is made for hitting")

-- A weapon style is better than the plain one at something: a harder hit, more damage over time, or more range.
-- Firing faster alone isn't enough if every hit gets so weak that it loses on both.
for job, set in Styles.list do
	local base = Parts.list[`Junk{job}`].gun
	for grade, gradeName in Grades.names do
		local style = Styles.of(job, grade)
		local gun = Parts.list[gradeName .. job].gun
		if not base or not gun or style == set.styles[1] or style.passive then
			continue
		end
		local hit = gun.damage / (1 + Grades.STEP * (grade - 1))
		local rate = hit / (gun.cooldown + (gun.charge or 0))
		local isBetter = hit > base.damage * 1.01 or rate > base.damage / base.cooldown * 1.01 or gun.range > base.range
		-- A wider burst or a shell that lands sooner counts too.
		isBetter = isBetter or (gun.splash or 0) > (base.splash or 0) or (gun.lob or 0) < (base.lob or 0)
		isBetter = isBetter or (gun.flak or 0) > (base.flak or 0)
		-- So do a shot that turns further and a lock that takes less time.
		isBetter = isBetter or (gun.seek or 0) > (base.seek or 0) or (gun.charge or 0) < (base.charge or 0)
		assert(isBetter, `{job} {style.name} is worse than the plain one`)
	end
end

-- Machine guns win over time, and cannons hit harder and further. Neither may run away with it.
local rivet, shot = Parts.list.JunkMachineGun.gun, Parts.list.JunkCannon.gun
assert(rivet and shot and rivet.range < shot.range)
local lead = (rivet.damage / rivet.cooldown) / (shot.damage / shot.cooldown)
assert(lead > 1 and lead < 1.5, `A machine gun deals {lead} times as much over time as a cannon`)

-- A railgun hits harder and further than anything else and reloads the slowest.
local rail, scatter = Parts.list.JunkRailgun.gun, Parts.list.JunkScattergun.gun
assert(rail and scatter and scatter.pellets and scatter.spread)
for id, part in Parts.list do
	local gun = part.gun
	if gun and part.grade == 1 and Parts.first[id] ~= "JunkRailgun" then
		assert(gun.damage < rail.damage and gun.range < rail.range and gun.cooldown < rail.cooldown, id)
	end
end
-- A scattergun beats a machine gun over time when every pellet lands, and reaches less than half as far.
local burst = scatter.damage * scatter.pellets / scatter.cooldown / (rivet.damage / rivet.cooldown)
assert(burst > 1.2 and burst < 1.5 and scatter.range < rivet.range / 2, `A scattergun deals {burst} of a machine gun`)
local choke = Parts.list.StreetScattergun.gun
assert(choke and choke.spread == 3 and choke.pellets == 8 and choke.range == 650)

-- Gliders drift less than plain pads, and a mix is in between.
local function holdOf(left: string, right: string): number
	return MechStats.of({
		{ id = "JunkCpu" },
		{ id = left, parent = 1, snap = 3 },
		{ id = right, parent = 1, snap = 4 },
	}).hold
end
local mixed = holdOf("JunkHoverPad", "SalvageHoverPad")
assert(holdOf("JunkHoverPad", "JunkHoverPad") < mixed and mixed < holdOf("SalvageHoverPad", "SalvageHoverPad"))
print("ok: four styles for every type, the same ones as in the design doc, and none for free")
