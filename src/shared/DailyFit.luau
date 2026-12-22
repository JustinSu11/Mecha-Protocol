--!strict
-- How the Daily window fits its ten reward cards and three contracts on a screen.
local DailyFit = {}

-- Below this height, in pixels, the texts of a contract run into each other, so a tab scrolls instead.
DailyFit.LEAST_HEIGHT = 300
-- How much bigger the last card is, and a card's height for its width.
DailyFit.BEST, DailyFit.TALL = 1.17, 1.92
-- The room for a card's glowing edge, left and right together.
DailyFit.EDGE = 8
-- The widest a card gets.
local MOST = 104
-- The gap between cards, on a narrow window and on a wider one.
local NARROW, NARROW_GAP, WIDE_GAP = 800, 4, 14

-- How tall the content of a tab is, in a window with room for `height`.
function DailyFit.height(height: number): number
	return math.max(height, DailyFit.LEAST_HEIGHT)
end

-- How wide each card is and the gap between them, so that `count` cards and their edges fit on a line of `width`, and
-- the bigger last one is no taller than `tall`.
function DailyFit.cards(width: number, tall: number, count: number): (number, number)
	local gap = if width < NARROW then NARROW_GAP else WIDE_GAP
	local across = (width - (gap + DailyFit.EDGE) * count + gap) / (count - 1 + DailyFit.BEST)
	return math.floor(math.min(MOST, across, tall / DailyFit.TALL / DailyFit.BEST)), gap
end

return DailyFit
