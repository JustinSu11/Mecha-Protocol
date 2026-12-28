--!strict
-- Hover pads left the game on 2026-12-24, when Justin decided that rotors take their place. A player's pads become rotors
-- of the same grade, one for one, which `SaveRecord` does. A mech saved with pads loads without them, because a rotor
-- only fits on top: `MechLayout.read` leaves them out as parts it doesn't know.
local Grades = require("./Grades")

local OldPads = {}

-- The rotor that takes the place of a pad, its second design too. Nothing for any other part.
function OldPads.rotor(id: string): string?
	local grade = string.match(id, "^(%a+)HoverPad2?$")
	return if grade and table.find(Grades.names, grade) then `{grade}Rotor` else nil
end

return OldPads
