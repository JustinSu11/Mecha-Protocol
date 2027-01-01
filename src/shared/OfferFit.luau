--!strict
-- How large a wide shop offer gets, so its price can be seen without scrolling.
local OfferFit = {}

-- How high a card is for its width where there is room. The lowest and the widest it gets, in pixels.
local HIGH, LOWEST, WIDEST = 0.42, 150, 1300
-- The heading above the cards and the gaps around both, in pixels. The wide card has a thick edge below it as well.
local HEADING, WIDE_HEADING = 52, 60
-- What the gaps and the edge take when there is no heading.
local GAPS = 24
-- In a list lower than this, as on a phone on its side, a second row is out of sight, so cards stand closer and get
-- narrower instead, and the starter pack has no heading above it.
local LOW_ROOM, LOW_GAP, LOW_NARROW = 300, 5, 100

function OfferFit.isLow(height: number): boolean
	return height < LOW_ROOM
end

-- `room` is the width of the row and the height of the list it is in, both in pixels.
function OfferFit.wide(room: { width: number, height: number }): (number, number)
	local width = math.floor(math.min(room.width, WIDEST))
	local above = if OfferFit.isLow(room.height) then GAPS else WIDE_HEADING
	local height = math.clamp(room.height - above, LOWEST, math.max(width * HIGH, LOWEST))
	return width, math.floor(height)
end

-- Upright cards beside each other: how high one is for its width, the widest and the narrowest it gets before the row
-- breaks into two, the gaps between them, and the lowest one, in pixels.
OfferFit.GAP = 10
local TALL, WIDE_CARD, NARROW_CARD, LOW_CARD = 1.42, 312, 130, 130

-- How many of `count` cards stand beside each other, how wide and high each one is, and the gap between them. The card
-- under the pointer grows, so the row keeps a gap's room at both ends. On a phone on its side a card gets wider for its height, up to a square.
-- `hasHeading` says whether a heading stands above the row.
function OfferFit.cards(
	room: { width: number, height: number },
	count: number,
	hasHeading: boolean
): (number, number, number, number)
	local isLow = OfferFit.isLow(room.height)
	local gap = if isLow then LOW_GAP else OfferFit.GAP
	local narrowest = if isLow then LOW_NARROW else NARROW_CARD
	local columns = math.clamp(room.width // (narrowest + gap), 1, math.max(count, 1))
	local width = math.floor(math.clamp((room.width - gap) / columns - gap, 1, WIDE_CARD))
	local height = math.min(
		math.floor(width * TALL),
		math.max(math.floor(room.height) - (if hasHeading then HEADING else GAPS), LOW_CARD)
	)
	return columns, math.min(width, height), height, gap
end

-- The green ribbon of a deal lies across a card's corner, beside the name. A card narrower than this many ribbons has no
-- room for both, so the ribbon starts below the name: on a crate's three offers it covered "BETTER" and "3 CRATES".
local RIBBONS = 3

function OfferFit.isRibbonBelow(card: number, ribbon: number): boolean
	return card < RIBBONS * ribbon
end

-- Whether a ribbon below the name ends above the price. `room` is how high the picture is from there down. On a Galaxy A06
-- that was turned on its side, the ribbon reached the price of a card of 64 by 90.
function OfferFit.hasRibbonRoom(room: number, ribbon: number): boolean
	return room >= ribbon
end

return OfferFit
