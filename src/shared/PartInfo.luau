--!strict
-- What a part does, in a few short lines for the builder.
local Damage = require("./Damage")
local Designs = require("./Designs")
local Grades = require("./Grades")
local Flak = require("./Flak")
local Pace = require("./Pace")
local Parts = require("./Parts")
local Passives = require("./Passives")
local Reload = require("./Reload")
local Saw = require("./Saw")
local Sets = require("./Sets")
local Styles = require("./Styles")
local UiText = require("./UiText")

local PartInfo = {}

local KINDS: { [Parts.Kind]: string } = {
	Structure = "structure",
	Movement = "movement part",
	Weapon = "weapon",
	Utility = "utility part",
}

-- The jobs whose name isn't just their words.
local JOB_NAMES: { [string]: string } = {
	Emp = "EMP",
	ArchSpiderLeg = "Spider leg",
	QuadLeg = "Four-legged leg",
}

-- Shows at most one decimal, and none on a whole number: 48.5, and 1,044 from a thousand up as everywhere else.
PartInfo.number = UiText.stat

local show = PartInfo.number

-- What the part is, in a word or two for a card, such as "Missile" or "Repair beam". The card's strip has the grade.
function PartInfo.short(id: string): string
	local block = Parts.block[id]
	if block then
		return `{block} block`
	end
	local job = Parts.jobs[id]
	-- "RepairBeam" becomes "Repair beam".
	return JOB_NAMES[job]
		or string.sub(job, 1, 1)
			.. string.gsub(string.sub(job, 2), "%u", function(letter)
				return " " .. string.lower(letter)
			end)
end

-- What the part lists filter by. Every shape and weight of body block is one type there, and so is every rod.
function PartInfo.type(id: string): string
	return if Parts.block[id]
		then "Body block"
		elseif string.find(Parts.jobs[id], "Rod", 1, true) then "Rod"
		else PartInfo.short(id)
end

function PartInfo.lines(id: string): { string }
	local part = Parts.list[id]
	local style = Styles.of(Parts.jobs[id], part.grade)
	local block = Parts.block[id]
	local title = if block then `{block} body block` else `{Grades.shown[part.grade]}-Grade {KINDS[part.kind]}`
	-- The plain style needs no words.
	local lines = { if style.pays then `{title}, {style.name} style` else title }
	local set = Sets.of[id]
	if set then
		table.insert(lines, `Part of the {set.name} set`)
	end
	local others: { string } = {}
	for _, design in Parts.designs[Parts.first[id]] do
		if design ~= id then
			table.insert(others, Parts.list[design].name)
		end
	end
	if #others > 0 then
		local names = table.concat(others, " and ")
		table.insert(
			lines,
			if Designs.twists[Parts.jobs[id]]
				then `Same stats as {names}, apart from their passives`
				else `Same stats as {names}, only the look differs`
		)
	end
	if style.gains then
		table.insert(lines, `+ {style.gains}`)
	end
	if style.pays then
		table.insert(lines, `- {style.pays}`)
	end
	table.insert(lines, `Power {show(part.power)}, health {show(part.health)}, weight {show(part.weight)}`)
	if part.grade > 1 then
		table.insert(
			lines,
			`A mech of {Grades.shown[part.grade]} parts takes {show(Damage.BOT_STEP * (part.grade - 1) * 100)}% less damage from bots`
		)
	end
	if part.counts then
		table.insert(lines, `Counts as {part.counts} parts toward the part limit`)
	end
	if part.speed and part.carry then
		table.insert(lines, `Speed {show(part.speed)}, carries {show(part.carry)} weight`)
	end
	if part.climb then
		table.insert(lines, `Keeps {show(part.climb * 100)}% of its speed on steep heaps`)
	end
	local skate = part.skate
	if skate then
		table.insert(lines, `Can switch to skating: speed {show(skate.speed)}, {show(skate.hold * 100)}% of the grip`)
	end
	if part.jump then
		table.insert(lines, `Jumps up to {show(part.jump)} studs high`)
	end
	if part.float then
		table.insert(lines, `Hold jump in the air to hover for {show(part.float)} s`)
	end
	if part.firm then
		table.insert(lines, `Pushed around {show(100 - 100 / part.firm)}% less`)
	end
	if part.heavy then
		table.insert(lines, "Too heavy to jump. Only thrusters lift it")
	end
	if part.shares then
		table.insert(lines, "Keeps the mech at full speed until more than half of these legs are lost")
	end
	if part.lifts and part.carry then
		table.insert(lines, `Lifts {show(part.carry)} weight. Hold jump to fly, at {show(part.speed or 0)} speed`)
		if Parts.jobs[id] == "Wing" then
			table.insert(lines, "Flies where you look, if wings do half the lifting or more")
		end
	end
	local ability = part.ability
	if ability then
		if ability.name == "Cloak" then
			table.insert(lines, `Hides the mech for {show(ability.lasts or 0)} s with full weapon energy`)
			table.insert(lines, "Ends when it attacks or takes damage")
			table.insert(lines, `Others see it shimmer within {show(ability.far)} studs`)
		else
			table.insert(
				lines,
				if ability.name == "Blink"
					then `Its ability jumps the mech {show(ability.far)} studs the way it faces`
					else `Its ability jams the weapons of enemies within {show(ability.far)} studs for {show(
						ability.lasts or 0
					)} s`
			)
		end
		table.insert(lines, `Works again after {show(ability.wait)} s. A mech can carry one ability part`)
	end
	local gun = part.gun
	if gun then
		local what = if gun.punch then "Punches for" elseif gun.mend then "Repairs a squadmate by" else "Shoots for"
		-- Machine guns need the second decimal: 0.15 s would read as 0.2.
		local every = string.format("%g", math.round((gun.cooldown + Reload.charge(gun)) * 100) / 100)
		local each = if gun.pellets then `{gun.pellets} pellets of {show(gun.damage)}` else show(gun.damage)
		table.insert(lines, `{what} {each} {if gun.mend then "health" else "damage"} every {every} s`)
		table.insert(lines, `Reaches {show(gun.range)} studs`)
		if gun.seek then
			table.insert(lines, `Turns onto a mech up to {show(gun.seek)} degrees off the aim`)
		end
		if gun.fly then
			table.insert(lines, `Flies after its mech at {show(gun.fly)} studs/s. Cover stops it`)
		end
		if gun.flak then
			table.insert(lines, `Bursts over {show(gun.flak)} studs near a mech that is off the ground`)
			table.insert(
				lines,
				`Each burst in a row hits harder, up to {show(Flak.boost(Flak.STACK_MOST))} times as hard`
			)
		end
		if gun.splash then
			table.insert(lines, `Bursts over {show(gun.splash)} studs, weaker toward the edge`)
		end
		if gun.lob then
			table.insert(lines, `Drops from above {show(gun.lob)} s after firing, over cover`)
		end
		if gun.charge then
			table.insert(
				lines,
				`{if gun.fly then "Locks" else "Charges"} for {show(gun.charge)} s before {if gun.fly
					then "it fires"
					else "each shot"}`
			)
		end
	end
	if part.cut then
		-- More blades take turns, so each of them cuts less often.
		local often = string.format("%.1f", 1 / Saw.every(1))
		table.insert(lines, `Cuts for {show(part.cut)} damage {often} times a second while it touches an enemy`)
	end
	if part.impact then
		table.insert(
			lines,
			`Ramming deals {show(part.impact / Pace)} damage for each stud per second above {show(
				Damage.SAFE_SPEED * Pace
			)}`
		)
	end
	if part.thrust then
		table.insert(lines, `Pushes the mech the way it points with {show(part.thrust)} thrust`)
	end
	if part.steady then
		table.insert(lines, `Cuts the spin of a floating or flying mech by {show(100 - part.steady * 100)}%`)
	end
	if part.shield then
		table.insert(lines, `Soaks up {show(part.shield)} damage for the whole mech`)
		table.insert(
			lines,
			`Each extra shield adds {show(Damage.EXTRA_SHIELD_SHARE * 100)}% of its own, up to {Damage.EXTRA_SHIELDS} extra`
		)
		table.insert(lines, `Refills after {show(Damage.SHIELD_WAIT)} s without damage`)
	end
	if part.gap then
		table.insert(lines, `Floats {show(part.gap)} studs off the mech`)
	end
	local passive = Passives.of(id)
	if passive then
		table.insert(lines, `{passive.name}: {passive.text}`)
	end
	local snaps = 0
	for _, snap in part.snaps do
		-- The side it sits on is taken, unless it is the first block of a mech.
		snaps += if snap.face ~= part.mount then 1 else 0
	end
	table.insert(
		lines,
		if snaps == 0
			then "Nothing attaches to it"
			elseif snaps == 1 then "1 attachment point"
			else `{snaps} attachment points`
	)
	return lines
end

-- What a part does, in one line. What the bars and the price say isn't repeated here.
local function does(id: string): string
	local part = Parts.list[id]
	local job = Parts.jobs[id]
	local gun, ability = part.gun, part.ability
	if ability then
		if ability.name == "Cloak" then
			return `Hides your mech for {show(ability.lasts or 0)} s`
		elseif ability.name == "Blink" then
			return `Jumps your mech {show(ability.far)} studs forward`
		end
		return `Jams enemy weapons nearby for {show(ability.lasts or 0)} s`
	elseif gun then
		if gun.mend then
			return "Repairs a squadmate"
		elseif gun.punch then
			return "Punches what is right in front"
		elseif gun.flak then
			return "Bursts next to mechs in the air"
		elseif gun.lob then
			return "Drops shells over cover"
		elseif gun.fly then
			return "Locks on and chases its target"
		elseif gun.pellets then
			return `Fires {gun.pellets} pellets at once`
		elseif gun.charge then
			return `Charges {show(gun.charge)} s for one big shot`
		elseif gun.seek then
			return "Shots bend toward the target"
		elseif gun.splash then
			return "Explodes where it lands"
		end
		return `Fires {show(1 / gun.cooldown)} shots a second`
	elseif part.cut then
		return "Saws whatever it touches"
	elseif part.shield then
		return "Blocks damage for your whole mech"
	elseif part.lifts then
		return if job == "Wing" then "Hold jump to fly where you look" else "Hold jump to fly"
	elseif part.thrust then
		return "Pushes your mech where it points"
	elseif part.steady then
		return "Stops your mech spinning in the air"
	elseif part.skate then
		return "Walks, or skates to go faster"
	elseif part.float then
		return `Jumps, then hovers for {show(part.float)} s`
	elseif part.shares then
		return "Full speed until half its legs are gone"
	elseif part.heavy then
		return "Strong and steady, but can't jump"
	elseif part.jump then
		return `Walks, and jumps {show(part.jump)} studs high`
	elseif part.speed then
		return "Rolls your mech around"
	elseif part.impact then
		return "Hurts enemies you ram"
	end
	return "Armor to build with"
end

-- Styles whose words are too long for a part's page.
local SHORTER: { [string]: string } = {
	["Charges for 0.9 seconds before each shot, where everyone sees it. It fires as often as a plain cannon"] = "Enemies see it charge",
	["Turns onto a mech up to 20 degrees off the aim instead of 12"] = "Locks on from further off your aim",
	["Turns onto a mech up to 14 degrees off the aim instead of 8"] = "Shots bend further toward the target",
	["In one pulse a second, so it misses a squadmate who moves out of the aim"] = "Repairs in pulses, one a second",
	["Fires at a third of the rate, 20% less range"] = "Fires 3 times slower, 20% less range",
}

-- A style's words without what the plain part has: "Locks in 1.3 seconds", not "instead of 2.5".
local function short(said: string): string
	return SHORTER[said] or (string.gsub(said, " instead of [%d%%%.]+", ""))
end

-- The most words in each line of `brief`.
PartInfo.MOST_WORDS = 9

-- What a part does, what it has over the plain one and what it pays for that: three short lines at most.
function PartInfo.brief(id: string): (string, string?, string?)
	local style = Styles.of(Parts.jobs[id], Parts.list[id].grade)
	local passive = Passives.of(id)
	local good = if passive then passive.brief or passive.text elseif style.gains then short(style.gains) else nil
	return does(id),
		if good then string.upper(string.sub(good, 1, 1)) .. string.sub(good, 2) else nil,
		if passive and passive.costs then passive.costs elseif style.pays then short(style.pays) else nil
end

return PartInfo
