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
-- On a screen that is drawn bigger, a card and a gap in the design's pixels can end between two real ones. Rounded up,
-- four cards in this TV's shop are wider than their line, so only three showed and a quarter of the screen stayed empty.
for _, scale in { 1, 1.07, 1.5, 1080 / 624, 2, 3 } do
	for width = 500, 1900, 7 do
		for perRow = 2, 7 do
			local card, gap = GridFit.shares(width, perRow, 8 * scale)
			local used = math.ceil(card * width - 0.01) * perRow + math.ceil(gap * width - 0.01) * (perRow - 1)
			assert(used <= width, `{perRow} cards use {used} of {width} pixels at {scale}`)
			assert(used >= width - 1 - perRow, `{perRow} cards leave {width - used} of {width} pixels empty at {scale}`)
		end
	end
end
local none = GridFit.shares(0, 4, 8)
assert(none == 0, "A grid without a size yet gave cards a width")
assert(GridFit.cell(0, 4, 6) == 0, "A grid without a size yet gave a negative width")

-- Cards: two on an upright phone, more on a wide window, and each at least as wide as asked where more than two fit.
assert(GridFit.columns(323, 140, 8) == 2 and GridFit.columns(0, 140, 8) == 2)
assert(GridFit.columns(744, 140, 8) == 5)
for width = 300, 900 do
	local columns = GridFit.columns(width, 140, 8)
	assert(columns == 2 or GridFit.cell(width, columns, 8) >= 140, `{columns} cards in {width} pixels are too narrow`)
end

-- The shop's six crates never leave one alone on the second line. Restricted players see four.
assert(GridFit.even(6, 5) == 3 and GridFit.even(6, 2) == 2 and GridFit.even(6, 7) == 6)
assert(GridFit.even(4, 5) == 4 and GridFit.even(4, 3) == 2 and GridFit.even(5, 4) == 4)
print("ok: every cell of a button grid fits on its line, and crates fill every line")
