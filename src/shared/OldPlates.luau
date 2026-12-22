--!strict
-- Armor plates left the game on 2026-12-22, when Justin decided that cubes and frames are the armor, as in Robocraft.
-- This says what becomes of the plates in an older build. `MechLayout.read` does it.
local Chassis = require("./Chassis")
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
	return if grade and table.find(Grades.names, grade) then "JunkFrame" else nil
end

-- Until 2026-12-22 the big block came in 36 looks, with IDs such as HeavyGodFrame2. Justin took them out for textures, so
-- all of them are the plain big block of their kind now. Nothing for any other part.
function OldPlates.bigBlock(id: string): string?
	for _, kind in Chassis.KINDS do
		if string.sub(id, 1, #kind.prefix) == kind.prefix then
			local grade, design = string.match(string.sub(id, #kind.prefix + 1), "^(%a+)Frame([23]?)$")
			if grade and table.find(Grades.names, grade) and (grade ~= "Junk" or design ~= "") then
				return `{kind.prefix}JunkFrame`
			end
		end
	end
	return nil
end

return OldPlates
