--!strict
-- How wide the cells of a grid of buttons can be.
local GridFit = {}

-- Whole pixels, because cells with a fraction get rounded up and then the last one no longer fits on its line.
function GridFit.cell(width: number, perRow: number, gap: number): number
	return math.max(0, math.floor((width - gap * (perRow - 1)) / perRow))
end

-- The width of a cell and of a gap as shares of the grid, all in real pixels. Both come to whole real pixels, so on a
-- screen that is drawn bigger nothing gets rounded up either.
function GridFit.shares(width: number, perRow: number, gap: number): (number, number)
	local whole, between = math.max(math.floor(width), 1), math.round(gap)
	-- A pixel to spare, because a share is not exactly a pixel.
	return GridFit.cell(whole - 1, perRow, between) / whole, between / whole
end

-- How many cells at least `least` wide fit on one line, and never fewer than two.
function GridFit.columns(width: number, least: number, gap: number): number
	return math.max(2, math.floor((width + gap) / (least + gap)))
end

-- The most columns, up to `most`, that fill every line with `count` cells. `most` if only a single column would.
function GridFit.even(count: number, most: number): number
	for columns = most, 2, -1 do
		if count % columns == 0 then
			return columns
		end
	end
	return most
end

return GridFit
