--!strict
-- Where the cards and the wheel of the Change emotes screen go, in pixels from the top left of the room below its
-- heading. From the frame in docs/screens/emotes: cards at the left and the wheel at the right. On an upright phone the
-- wheel goes below the cards.
local EmoteLayout = {}

EmoteLayout.COLUMNS = 4
-- The line of help below the cards.
EmoteLayout.HINT_HEIGHT = 22
-- Below this height the phone layout is used.
EmoteLayout.PHONE_HEIGHT = 450

export type Layout = {
	gap: number,
	cardWidth: number,
	cardHeight: number,
	-- The top left corner of the first card, and the top of the line of help.
	left: number,
	top: number,
	hintTop: number,
	-- The middle of the wheel and its radius.
	wheelX: number,
	wheelY: number,
	outer: number,
}

-- How much of a wide screen the cards take, and how tall a card is for its width.
local CARDS_SHARE, CARD_SHAPE = 0.54, 1.19
local BIGGEST_WHEEL = 250

function EmoteLayout.fit(width: number, height: number, count: number): Layout
	local rows = math.ceil(count / EmoteLayout.COLUMNS)
	local isUpright = height > width
	local isPhone = math.min(width, height) < EmoteLayout.PHONE_HEIGHT
	local side, gap = if isPhone then 8 else 16, if isPhone then 6 else 10
	local cardsWide = (if isUpright then width - side else math.floor(width * CARDS_SHARE)) - side
	local cardWidth = (cardsWide - (EmoteLayout.COLUMNS - 1) * gap) / EmoteLayout.COLUMNS
	-- Upright, the cards leave more than half of the height to the wheel.
	local room = (if isUpright then height * 0.45 else height) - 2 * side - gap - EmoteLayout.HINT_HEIGHT
	local cardHeight = math.min(cardWidth * CARD_SHAPE, (room - (rows - 1) * gap) / rows)
	local cardsTall = rows * cardHeight + (rows - 1) * gap
	local top = side
	local hintTop = top + cardsTall + gap

	local wheelLeft = if isUpright then 0 else side + cardsWide
	local wheelTop = if isUpright then hintTop + EmoteLayout.HINT_HEIGHT else 0
	local wheelWide, wheelTall = width - wheelLeft, height - wheelTop
	return {
		gap = gap,
		cardWidth = cardWidth,
		cardHeight = cardHeight,
		left = side,
		top = top,
		hintTop = hintTop,
		wheelX = wheelLeft + wheelWide / 2,
		wheelY = wheelTop + wheelTall / 2,
		outer = math.min(wheelWide / 2 - side, wheelTall / 2 - side, BIGGEST_WHEEL),
	}
end

return EmoteLayout
