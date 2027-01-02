--!strict

local DesignDoc = require("../.lune/designDoc")
local Grades = require("../src/shared/Grades")
local MechStats = require("../src/shared/MechStats")
local Parts = require("../src/shared/Parts")
local Reload = require("../src/shared/Reload")
local Styles = require("../src/shared/Styles")

-- The roster in the design doc, by the three parts at the end of each row.
local rows: { [string]: string } = {}
for line in string.gmatch(DesignDoc.read(), "[^\r\n]+") do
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
				table.insert(parts, `{Parts.list[gradeName .. job].name} ({Grades.shown[grade]})`)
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

-- DESIGN, "Higher grades always do their job better": what a part is for grows by 5% of the Junk part with every grade,
-- and no style changes it. A stabilizer leaves 25% of a spin in every grade.
local function main(part: Parts.Part): number
	local gun, ability = part.gun, part.ability
	if gun then
		return gun.damage * (gun.pellets or 1) / (gun.cooldown + Reload.charge(gun))
	elseif ability then
		return if ability.name == "Cloak" then ability.lasts or 0 else ability.far
	elseif part.carry then
		return part.carry
	end
	return part.cut or part.shield or part.thrust or part.impact or error(`{part.name} has no main number`)
end
for job in Grades.parts do
	local junk = Parts.list[`Junk{job}`]
	local last = 0
	for grade, gradeName in Grades.names do
		local part = Parts.list[gradeName .. job]
		if junk.steady then
			assert(part.steady == 0.25, `{part.name} leaves {part.steady} of a spin`)
			continue
		end
		local now, wanted = main(part), main(junk) * (1 + 0.05 * (grade - 1))
		-- How far an ability reaches is a whole number of studs.
		assert(math.abs(now - wanted) <= (if part.ability then 0.5 else 1e-6), `{part.name} has {now}, not {wanted}`)
		assert(now > last, `{part.name} is worse at its job than a lower grade`)
		last = now
	end
end

-- DESIGN: a higher-grade shield always soaks up more than a lower one: 600 at Junk-Grade and 30 more with each grade.
for grade, gradeName in Grades.names do
	local shield = Parts.list[`{gradeName}Shield`].shield
	assert(shield and math.abs(shield - (600 + 30 * (grade - 1))) < 1e-6, `The {gradeName} shield soaks up {shield}`)
end

local plain, racer = Parts.list.JunkWheel, Parts.list.StreetWheel
assert(
	racer.speed == 330
		and racer.carry
		and math.abs(racer.carry - 60 * 1.1) < 1e-6
		and racer.health == math.round(368 * 1.1 * 0.75)
)
assert(Parts.list.SalvageWheel.climb == 0.8 and plain.climb == 0.4)
local fist = Parts.list.RiotFist.gun
assert(fist and fist.range == 100 and fist.cooldown == 1, "A long fist reaches 100 studs")

-- A weapon style is better than the plain one at something: a harder hit, more damage over time, or more range.
-- Since 2027-01-01 no style deals more over time, so a weapon that fires faster is tougher instead.
for job, set in Styles.list do
	local base = Parts.list[`Junk{job}`].gun
	for grade, gradeName in Grades.names do
		local style = Styles.of(job, grade)
		local gun = Parts.list[gradeName .. job].gun
		if not base or not gun or style == set.styles[1] or style.passive then
			continue
		end
		local hit = gun.damage / (1 + Grades.STEP * (grade - 1))
		local rate = hit / (gun.cooldown + Reload.charge(gun))
		local isBetter = hit > base.damage * 1.01 or rate > base.damage / base.cooldown * 1.01 or gun.range > base.range
		-- A wider burst or a shell that lands sooner counts too.
		isBetter = isBetter or (gun.splash or 0) > (base.splash or 0) or (gun.lob or 0) < (base.lob or 0)
		isBetter = isBetter or (gun.flak or 0) > (base.flak or 0)
		-- So do a shot that turns further and a lock that takes less time.
		isBetter = isBetter or (gun.seek or 0) > (base.seek or 0) or (gun.charge or 0) < (base.charge or 0)
		isBetter = isBetter
			or Parts.list[gradeName .. job].health
				> Parts.list[`Junk{job}`].health * (1 + Grades.STEP * (grade - 1)) * 1.01
		assert(isBetter, `{job} {style.name} is worse than the plain one`)
	end
end

-- DESIGN: four machine guns deal 320 damage a second, and four cannons 299 in much harder hits.
local rivet, shot = Parts.list.JunkMachineGun.gun, Parts.list.JunkCannon.gun
assert(rivet and shot)
local function fourOf(gun: Parts.Gun): number
	return gun.damage * (gun.pellets or 1) / gun.cooldown / gun.alone
end
assert(math.abs(fourOf(rivet) - 320) < 1 and math.abs(fourOf(shot) - 299) < 1)

-- A railgun hits harder than anything else that flies straight and reloads the slowest.
local rail, scatter = Parts.list.JunkRailgun.gun, Parts.list.JunkScattergun.gun
assert(rail and scatter and scatter.pellets and scatter.spread)
for id, part in Parts.list do
	local gun = part.gun
	if gun and part.grade == 1 and Parts.first[id] ~= "JunkRailgun" then
		assert((gun.lob or gun.damage < rail.damage) and gun.cooldown < rail.cooldown, id)
	end
end
-- Four scatterguns deal two and a half times what four machine guns do when every pellet lands, and reach a third as far.
local burst = fourOf(scatter) / fourOf(rivet)
assert(math.abs(burst - 2.5) < 0.1 and scatter.range < rivet.range / 2, `A scattergun deals {burst} of a machine gun`)
local choke = Parts.list.StreetScattergun.gun
assert(choke and choke.spread == 1.5 and choke.pellets == 8 and choke.range == 975)

print("ok: four styles for every type, the same ones as in the design doc, and none for free")
