--!strict
-- Which button a controller lands on when a window opens or the picked button goes away.
local PadPick = {}

-- A button's middle on the screen, in pixels. `isHead` marks the ones in the window's heading, such as its X.
export type Spot = { x: number, y: number, isHead: boolean }

-- Two buttons this close in height are on the same line.
local LINE = 12

-- Near `last` if there was one, so a list that is drawn again keeps the player's place. Otherwise the first button from
-- the top left, and one in the heading only when there is nothing else.
function PadPick.of(spots: { Spot }, last: { x: number, y: number }?): number?
	local best: number? = nil
	for at, spot in spots do
		local other = if best then spots[best] else nil
		if not other then
			best = at
		elseif spot.isHead ~= other.isHead then
			best = if other.isHead then at else best
		elseif last then
			local far = (spot.x - last.x) ^ 2 + (spot.y - last.y) ^ 2
			local otherFar = (other.x - last.x) ^ 2 + (other.y - last.y) ^ 2
			best = if far < otherFar then at else best
		elseif math.abs(spot.y - other.y) > LINE then
			best = if spot.y < other.y then at else best
		else
			best = if spot.x < other.x then at else best
		end
	end
	return best
end

-- The button `step` places from `at` in a row of `count`, round the ends.
function PadPick.step(at: number, step: number, count: number): number
	return (at - 1 + step) % count + 1
end

-- A button of a menu that stands in columns: its left edge, its middle's height and its width, in pixels.
export type Box = { x: number, y: number, width: number }

local function sharesColumn(a: Box, b: Box): boolean
	return math.abs(a.x - b.x) < math.min(a.width, b.width) / 2
end

-- Whether most of the narrower one is right above or below the other.
local function overlaps(a: Box, b: Box): boolean
	local shared = math.min(a.x + a.width, b.x + b.width) - math.max(a.x, b.x)
	return shared > math.min(a.width, b.width) / 2
end

-- The button `step` places below button `at` in its column, round the ends. One without a column, such as TEAMS over the
-- right half of FIGHT, goes to what it stands over.
function PadPick.below(boxes: { Box }, at: number, step: number): number
	local column: { number } = {}
	for _, belongs in { sharesColumn, overlaps } do
		if #column < 2 then
			column = {}
			for other, box in boxes do
				if belongs(box, boxes[at]) then
					table.insert(column, other)
				end
			end
		end
	end
	table.sort(column, function(a: number, b: number)
		return boxes[a].y < boxes[b].y
	end)
	return column[PadPick.step(table.find(column, at) or 1, step, #column)]
end

-- The button at the same height in the next column to the right, or with a `step` of -1 to the left, round the ends.
function PadPick.beside(boxes: { Box }, at: number, step: number): number
	local own = boxes[at]
	local next: Box?, least = nil, math.huge
	for _, box in boxes do
		local far = (box.x - own.x) * step
		-- What is behind comes after everything ahead, and the farthest of it first.
		far = if far < 0 then far + 1e6 else far
		if not sharesColumn(box, own) and far < least then
			next, least = box, far
		end
	end
	local best, bestFar = at, math.huge
	for other, box in boxes do
		local far = math.abs(box.y - own.y)
		if next and sharesColumn(box, next) and far < bestFar then
			best, bestFar = other, far
		end
	end
	return best
end

return PadPick
