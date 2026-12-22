--!strict
-- Armor plates left the game on 2026-12-22, when Justin decided that cubes and frames are the armor, as in Robocraft.
-- Players keep their value: this says what becomes of the plates in an older save. `MechLayout.read` does it for builds.
local Grades = require("./Grades")
local PartPrices = require("./PartPrices")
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

-- The frame that takes the place of a plate, which has the same grade, Power and price. Nothing for any other part.
function OldPlates.frame(id: string): string?
	local grade = string.match(id, "^(%a+)Plate$")
	return if grade and table.find(Grades.names, grade) then `{grade}Frame` else nil
end

-- Trades the plates a player owns for frames. Scrap Frames are free, so a Junk plate becomes Scrap instead: what a new
-- one cost. Returns that Scrap. Safe to run again, because no plate is left after it.
function OldPlates.trade(owned: { [string]: number }): number
	local scrap = 0
	for _, grade in Grades.names do
		local id = `{grade}Plate`
		local count = owned[id]
		if count then
			local frame = `{grade}Frame`
			if grade == Grades.names[1] then
				scrap += count * assert(PartPrices.buy(frame), "Scrap buys every Junk part")
			else
				owned[frame] = (owned[frame] or 0) + count
			end
			owned[id] = nil
		end
	end
	return scrap
end

return OldPlates
