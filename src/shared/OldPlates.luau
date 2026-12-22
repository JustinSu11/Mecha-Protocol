--!strict
-- Armor plates left the game on 2026-12-22, when Justin decided that cubes and frames are the armor, as in Robocraft.
-- This says what becomes of the plates in an older build. `MechLayout.read` does it.
local Grades = require("./Grades")
local Parts = require("./Parts")

local OldPlates = {}

-- The block of a plate, which only its place on the grid still needs.
OldPlates.PART = {
	name = "Plate",
	kind = "Structure",
	grade = 1,
	power = 40,
	health = 400,
	weight = 20,
	size = { 20, 20, 4 },
	mount = "Back",
	snaps = {},
} :: Parts.Part

-- The big block that takes the place of a plate, in the look of the same grade. Nothing for any other part.
function OldPlates.frame(id: string): string?
	local grade = string.match(id, "^(%a+)Plate$")
	return if grade and table.find(Grades.names, grade) then `{grade}Frame` else nil
end

return OldPlates
