--!strict
-- The border on a player's profile, a new one every 10 levels. Justin decided that on 2026-12-24, after how Overwatch
-- does it: its portrait border changes every 10 levels, and then collects stars.
local Grades = require("./Grades")

local Borders = {}

-- `grade` picks the name and color from `Grades.names` and `Grades.colors`.
export type Border = { grade: number, stars: number }

local EVERY = 10

-- Nothing below level 10. Once the last grade is reached, each further 10 levels add a star.
function Borders.at(level: number): Border?
	local steps = level // EVERY
	if steps < 1 then
		return nil
	end
	local last = #Grades.names
	return { grade = math.min(steps, last), stars = math.max(steps - last, 0) }
end

return Borders
