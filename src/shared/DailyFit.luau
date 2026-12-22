--!strict
-- How the Daily window fits its reward cards and three contracts on a screen.
local DailyFit = {}

-- Below this height, in pixels, the texts of a contract run into each other, so a tab scrolls instead.
DailyFit.LEAST_HEIGHT = 300
-- The same on an upright phone, where the rewards stand on two lines and the contracts below each other.
DailyFit.LEAST_REWARDS, DailyFit.LEAST_CONTRACTS = 480, 720
-- The least height for each line of reward cards. The cards are at least 42 wide with it.
DailyFit.LEAST_LINE = 140
-- How much bigger the last card is, and a card's height for its width.
DailyFit.BEST, DailyFit.TALL = 1.17, 1.92
-- The room for a card's glowing edge, left and right together.
DailyFit.EDGE = 8
-- The narrowest a card gets before the names on it break, and the widest. The six for time played have more room.
local LEAST, MOST, MOST_OF_SIX = 40, 104, 142
-- The gap between cards, on a narrow window and on a wider one.
local NARROW, NARROW_GAP, WIDE_GAP = 800, 4, 14

-- How wide each card is and the gap between them, so that `count` cards and their edges fit on a line of `width`, and
-- the bigger last one is no taller than `tall`.
function DailyFit.cards(width: number, tall: number, count: number): (number, number)
	local gap = if width < NARROW then NARROW_GAP else WIDE_GAP
	local across = (width - (gap + DailyFit.EDGE) * count + gap) / (count - 1 + DailyFit.BEST)
	local most = if count > 6 then MOST else MOST_OF_SIX
	return math.floor(math.min(most, across, tall / DailyFit.TALL / DailyFit.BEST)), gap
end

-- On how many lines `count` cards stand in a window of `width`: one, or two where they would get too narrow.
function DailyFit.lines(width: number, count: number): number
	local card = DailyFit.cards(width, math.huge, count)
	return if card >= LEAST then 1 else 2
end

export type Rewards = { top: number, cards: number, content: number }

-- Splits the height of a tab with rewards: the line with the count at the top, the cards, and all of what scrolls. What
-- comes next stays in sight under it, `foot` pixels high. Where the room is short, only the rule under the cards has to
-- be scrolled to.
function DailyFit.rewards(room: number, lines: number, rule: number, foot: number): Rewards
	local view = room - foot
	local isShort = room < (if lines > 1 then DailyFit.LEAST_REWARDS else DailyFit.LEAST_HEIGHT)
	local top = if isShort then 36 else 56
	local cards = if isShort then math.max(view - top, lines * DailyFit.LEAST_LINE) else view - top - rule - 6
	return { top = top, cards = cards, content = math.max(view, top + cards + rule + 6) }
end

return DailyFit
