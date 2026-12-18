--!strict
local GridFit = require("../src/shared/GridFit")

-- The widths that pushed the fourth kind of part onto a second line in the Crates tab.
assert(GridFit.cell(378, 4, 6) == 90)
assert(GridFit.cell(323, 4, 6) == 76)
for width = 100, 400 do
	for perRow = 1, 5 do
		local used = GridFit.cell(width, perRow, 6) * perRow + 6 * (perRow - 1)
		assert(used <= width and used > width - perRow, `{perRow} cells use {used} of {width} pixels`)
	end
end
assert(GridFit.cell(0, 4, 6) == 0, "A grid without a size yet gave a negative width")
print("ok: every cell of a button grid fits on its line")
