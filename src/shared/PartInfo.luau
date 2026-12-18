--!strict
-- What a part does, in a few short lines for the builder.
local Grades = require("./Grades")
local Parts = require("./Parts")
local Passives = require("./Passives")

local PartInfo = {}

local KINDS: { [Parts.Kind]: string } = {
	Cpu = "CPU",
	Structure = "structure",
	Movement = "movement part",
	Joint = "joint",
	Arm = "arm",
	Weapon = "weapon",
	Utility = "utility part",
}

-- Shows at most one decimal, and none on a whole number.
function PartInfo.number(value: number): string
	return string.format("%g", math.round(value * 10) / 10)
end

local show = PartInfo.number

function PartInfo.lines(id: string): { string }
	local part = Parts.list[id]
	local lines = {
		`{Grades.names[part.grade]}-Grade {KINDS[part.kind]}`,
		`Power {part.power}, health {part.health}, weight {part.weight}`,
	}
	if part.speed and part.carry then
		table.insert(lines, `Speed {show(part.speed)}, carries {show(part.carry)} weight`)
	end
	if part.climb then
		table.insert(lines, `Keeps {show(part.climb * 100)}% of its speed on steep heaps`)
	end
	if part.hover then
		table.insert(lines, "Glides over the ground, so the mech drifts and spins freely")
	end
	local gun = part.gun
	if gun then
		local what = if gun.punch then "Punches for" else "Shoots for"
		table.insert(lines, `{what} {show(gun.damage)} damage every {show(gun.cooldown + (gun.charge or 0))} s`)
		table.insert(lines, `Reaches {show(gun.range)} studs`)
		if gun.charge then
			table.insert(lines, `Charges for {show(gun.charge)} s before each shot`)
		end
	end
	if part.impact then
		table.insert(lines, `Ramming deals {show(part.impact)} damage for each stud per second of speed`)
	end
	if part.thrust then
		table.insert(lines, `Pushes the mech the way it points with {show(part.thrust)} thrust`)
	end
	if part.steady then
		table.insert(lines, `Cuts the spin of a hovering mech by {show(100 - part.steady * 100)}%`)
	end
	if part.shield then
		table.insert(lines, `Soaks up {show(part.shield)} damage for the whole mech`)
	end
	if part.kind == "Joint" then
		table.insert(lines, "Weapons past it aim further to the side")
	end
	local passive = Passives.of(id)
	if passive then
		table.insert(lines, `{passive.name}: {passive.text}`)
	end
	local snaps = #part.snaps
	table.insert(
		lines,
		if snaps == 0
			then "Nothing attaches to it"
			elseif snaps == 1 then "1 attachment point"
			else `{snaps} attachment points`
	)
	return lines
end

return PartInfo
