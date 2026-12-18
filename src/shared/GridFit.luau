--!strict
-- How wide the cells of a grid of buttons can be.
local GridFit = {}

-- Whole pixels, because cells with a fraction get rounded up and then the last one no longer fits on its line.
function GridFit.cell(width: number, perRow: number, gap: number): number
	return math.max(0, math.floor((width - gap * (perRow - 1)) / perRow))
end

-- How many cells at least `least` wide fit on one line, and never fewer than two.
function GridFit.columns(width: number, least: number, gap: number): number
	return math.max(2, math.floor((width + gap) / (least + gap)))
end

return GridFit
