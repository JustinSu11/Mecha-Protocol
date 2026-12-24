--!strict
-- The names in a crate's odds list have the color of their grade and can still be read. In a playtest on 2026-12-23,
-- Forbidden red had a contrast of 2.7 to 1 there. Small text needs 4.5 (WCAG).
local Grades = require("../src/shared/Grades")
local TextColor = require("../src/shared/TextColor")

-- The two ends of the scale, and a gray that is known to be just enough on white.
assert(math.abs(TextColor.contrast("#ffffff", "#000000") - 21) < 0.01, "black on white isn't 21 to 1")
assert(math.abs(TextColor.contrast("#364759", "#364759") - 1) < 0.01, "a color on itself isn't 1 to 1")
assert(math.abs(TextColor.contrast("#767676", "#ffffff") - 4.54) < 0.01, "the known gray is off")

-- A row's plate and the light text color, as Justin picked them on 2026-12-24.
-- The other one is a panel, which lets 12% through, in front of something white.
local plate, panelOnWhite, light = "#33373e", "#3e4145", "#f4f6f8"
assert(#Grades.names == 12, "there are 12 grades")
for _, back in { plate, panelOnWhite } do
	local seen: { [string]: string } = {}
	for grade, name in Grades.names do
		local color = TextColor.on(Grades.colors[grade], light, back)
		local contrast = TextColor.contrast(color, back)
		assert(contrast >= 4.5, `{name} has a contrast of {contrast} on {back}`)
		assert(color ~= light, `{name} lost its color on {back}`)
		assert(not seen[color], `{name} looks like {seen[color]} on {back}`)
		seen[color] = name
	end
end
-- A color that can be read already stays as it is.
assert(TextColor.on("#ffc93c", light, plate) == "#ffc93c", "a readable color changed")
