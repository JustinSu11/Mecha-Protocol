--!strict
-- The outlines of the twelve borders, from the frames in docs/screens/ten, for the stand-in that shows until their
-- pictures are uploaded. A screen can't draw a polygon, so each one is cut into flat strips.
local BorderShapes = {}

-- A spot in a square of 120 by 120. `x` counts to the right from its middle.
type Spot = { number }
-- A flat piece of a shape, in the same square, with `x` from its left edge.
export type Strip = { left: number, right: number, top: number, bottom: number }

local SIZE, ROW = 120, 2

-- The right half of each border, from the top down. The left half mirrors it.
BorderShapes.borders = {
	{ { 0, 24 }, { 30, 26 }, { 35, 31 }, { 33, 88 }, { 27, 95 }, { 0, 93 } },
	{
		{ 0, 22 },
		{ 26, 22 },
		{ 26, 17 },
		{ 41, 17 },
		{ 41, 34 },
		{ 36, 34 },
		{ 36, 86 },
		{ 41, 86 },
		{ 41, 103 },
		{ 26, 103 },
		{ 26, 98 },
		{ 0, 98 },
	},
	{ { 0, 20 }, { 25, 20 }, { 38, 33 }, { 38, 50 }, { 48, 60 }, { 38, 70 }, { 38, 87 }, { 25, 100 }, { 0, 100 } },
	{ { 0, 14 }, { 14, 20 }, { 42, 20 }, { 44, 30 }, { 44, 68 }, { 32, 92 }, { 0, 110 } },
	{ { 0, 18 }, { 34, 18 }, { 41, 26 }, { 41, 84 }, { 0, 102 }, { 0, 108 }, { 41, 90 }, { 41, 97 }, { 0, 116 } },
	{
		{ 0, 24 },
		{ 14, 24 },
		{ 14, 14 },
		{ 24, 14 },
		{ 24, 24 },
		{ 32, 24 },
		{ 32, 8 },
		{ 48, 8 },
		{ 48, 100 },
		{ 32, 106 },
		{ 0, 106 },
	},
	{
		{ 0, 3 },
		{ 9, 20 },
		{ 20, 9 },
		{ 25, 20 },
		{ 39, 10 },
		{ 42, 34 },
		{ 54, 42 },
		{ 43, 52 },
		{ 43, 84 },
		{ 28, 101 },
		{ 0, 112 },
	},
	{
		{ 0, 16 },
		{ 22, 16 },
		{ 26, 8 },
		{ 54, 18 },
		{ 59, 46 },
		{ 46, 52 },
		{ 46, 82 },
		{ 54, 100 },
		{ 34, 106 },
		{ 0, 104 },
	},
	{
		{ 0, 6 },
		{ 10, 18 },
		{ 29, 3 },
		{ 31, 20 },
		{ 53, 13 },
		{ 43, 36 },
		{ 59, 50 },
		{ 45, 58 },
		{ 57, 82 },
		{ 39, 84 },
		{ 35, 107 },
		{ 16, 99 },
		{ 0, 117 },
	},
	{
		{ 0, 20 },
		{ 18, 18 },
		{ 28, 14 },
		{ 34, 0 },
		{ 45, 8 },
		{ 53, 24 },
		{ 47, 40 },
		{ 44, 48 },
		{ 44, 78 },
		{ 56, 98 },
		{ 34, 95 },
		{ 18, 108 },
		{ 0, 101 },
	},
	{
		{ 0, 4 },
		{ 8, 17 },
		{ 22, 17 },
		{ 59, 3 },
		{ 55, 20 },
		{ 60, 23 },
		{ 51, 36 },
		{ 56, 41 },
		{ 45, 53 },
		{ 43, 84 },
		{ 24, 102 },
		{ 0, 117 },
	},
	{
		{ 0, 0 },
		{ 7, 15 },
		{ 20, 7 },
		{ 27, 18 },
		{ 45, 1 },
		{ 47, 22 },
		{ 60, 22 },
		{ 50, 40 },
		{ 60, 58 },
		{ 48, 66 },
		{ 56, 91 },
		{ 39, 88 },
		{ 31, 112 },
		{ 16, 101 },
		{ 0, 120 },
	},
} :: { { Spot } }

-- The dark middle that holds the level, and its edge around it.
BorderShapes.well = { { 0, 31 }, { 21, 31 }, { 29, 39 }, { 29, 81 }, { 21, 89 }, { 0, 89 } } :: { Spot }
BorderShapes.inside = { { 0, 33.5 }, { 20, 33.5 }, { 26.5, 40 }, { 26.5, 80 }, { 20, 86.5 }, { 0, 86.5 } } :: { Spot }

-- The strips of a shape, from the top down. Rows that look alike are one strip.
function BorderShapes.strips(half: { Spot }): { Strip }
	local outline: { Spot } = {}
	for _, spot in half do
		table.insert(outline, spot)
	end
	for at = #half, 1, -1 do
		table.insert(outline, { -half[at][1], half[at][2] })
	end
	local strips: { Strip } = {}
	local open: { [string]: Strip } = {}
	for top = 0, SIZE - ROW, ROW do
		local y = top + ROW / 2
		local crossed: { number } = {}
		for at, from in outline do
			local to = outline[at % #outline + 1]
			if (from[2] > y) ~= (to[2] > y) then
				table.insert(crossed, from[1] + (y - from[2]) / (to[2] - from[2]) * (to[1] - from[1]))
			end
		end
		table.sort(crossed)
		local still: { [string]: Strip } = {}
		for at = 1, #crossed - 1, 2 do
			local left, right = math.round(crossed[at]) + SIZE / 2, math.round(crossed[at + 1]) + SIZE / 2
			if right > left then
				local key = `{left} {right}`
				local strip = open[key]
				if strip then
					strip.bottom = top + ROW
				else
					strip = { left = left, right = right, top = top, bottom = top + ROW }
					table.insert(strips, strip)
				end
				still[key] = strip
			end
		end
		open = still
	end
	return strips
end

return BorderShapes
