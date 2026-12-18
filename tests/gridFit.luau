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

-- Cards: two on an upright phone, more on a wide window, and each at least as wide as asked where more than two fit.
assert(GridFit.columns(323, 140, 8) == 2 and GridFit.columns(0, 140, 8) == 2)
assert(GridFit.columns(744, 140, 8) == 5)
for width = 300, 900 do
	local columns = GridFit.columns(width, 140, 8)
	assert(columns == 2 or GridFit.cell(width, columns, 8) >= 140, `{columns} cards in {width} pixels are too narrow`)
end
print("ok: every cell of a button grid fits on its line")
