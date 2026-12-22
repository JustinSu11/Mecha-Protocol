--!strict
-- CPUs, beams, hinges, ball joints, arms and tails left the game on 2026-12-22. Justin decided that a mech needs none of
-- them, because Robocraft builds its bodies from blocks alone, and every gun aims all the way around by itself. This says what becomes of them in an older build. `MechLayout.read` does it.
local BuildRules = require("./BuildRules")
local Grades = require("./Grades")
local Parts = require("./Parts")

local OldParts = {}

local BEAM: Parts.Part = {
	name = "Beam",
	kind = "Structure",
	grade = 1,
	power = 40,
	health = 300,
	weight = 15,
	size = { 40, 8, 12 },
	mount = "Top",
	snaps = {
		{ face = "Bottom", shift = -0.7 },
		{ face = "Bottom", shift = 0.7 },
		{ face = "Left", shift = 0 },
		{ face = "Right", shift = 0 },
	},
}
-- A ball joint filled the same space.
local HINGE: Parts.Part = {
	name = "Hinge",
	kind = "Structure",
	grade = 1,
	power = 40,
	health = 200,
	weight = 10,
	size = { 10, 10, 10 },
	mount = "Bottom",
	snaps = { { face = "Top", shift = 0 } },
}

local ARM: Parts.Part = {
	name = "Arm",
	kind = "Structure",
	grade = 1,
	power = 50,
	health = 300,
	weight = 20,
	size = { 10, 36, 10 },
	mount = "Bottom",
	snaps = { { face = "Top", shift = 0 }, { face = "Front", shift = 0 } },
}
local TAIL: Parts.Part = {
	name = "Tail",
	kind = "Structure",
	grade = 1,
	power = 50,
	health = 250,
	weight = 20,
	size = { 8, 8, 44 },
	mount = "Front",
	snaps = { { face = "Back", shift = 0 } },
}

-- All but the CPUs. Only their places on the grid still count. Cubes fill the same cells.
OldParts.list = {} :: { [string]: Parts.Part }
for _, grade in Grades.names do
	OldParts.list[`{grade}Beam`] = BEAM
	OldParts.list[`{grade}Hinge`] = HINGE
	OldParts.list[`{grade}BallJoint`] = HINGE
	OldParts.list[`{grade}Arm`] = ARM
	OldParts.list[`{grade}Tail`] = TAIL
end

-- The big block that takes the place of a CPU, in the look of the same grade. Nothing for any other part.
local function frame(id: string): string?
	local grade = string.match(id, "^(%a+)Cpu$")
	return if grade and table.find(Grades.names, grade) then `{grade}Frame` else nil
end

-- Whether this was the ID of a part that left the game.
function OldParts.has(id: string): boolean
	return OldParts.list[id] ~= nil or frame(id) ~= nil
end

-- A CPU had a snap on every side, in this order: top, bottom, left, right, front and back. This is where the big block
-- has each of them.
local SNAPS = { 1, 6, 2, 3, 4, 5 }

-- The build with a big block where its CPU was. It fills the same cells, so nothing else moves.
function OldParts.swapCpu(build: BuildRules.Build): BuildRules.Build
	local id = frame(build[1].id)
	if not id then
		return build
	end
	local changed = table.clone(build)
	local first = table.clone(build[1])
	first.id = id
	changed[1] = first
	if first.grid then
		first.cell, first.face = { x = -1, y = -1, z = 0 }, 1
	elseif build[2] and build[2].cell then
		-- On the older 20-stud cells the CPU was the cell in the middle.
		first.cell, first.face = { x = 0, y = 0, z = 0 }, 1
	else
		for index, placed in build do
			if index > 1 and placed.parent == 1 and placed.snap then
				local part = table.clone(placed)
				part.snap = SNAPS[placed.snap]
				changed[index] = part
			end
		end
	end
	return changed
end

return OldParts
