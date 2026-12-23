--!strict
-- How large a wide shop offer gets, so its price can be seen without scrolling.
local OfferFit = {}

-- How high a card is for its width where there is room. The lowest and the widest it gets, in pixels.
local HIGH, LOWEST, WIDEST = 0.42, 150, 900
-- The heading above the cards and the gaps around both, in pixels. The wide card has a thick edge below it as well.
local HEADING, WIDE_HEADING = 52, 60
-- What the gaps and the edge take when there is no heading.
local GAPS = 24
-- In a list lower than this, as on a phone on its side, a second row is out of sight, so cards stand closer and get
-- narrower instead, and the starter pack has no heading above it.
local LOW_ROOM, LOW_GAP, LOW_NARROW = 300, 12, 100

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
OfferFit.GAP = 22
local TALL, WIDE_CARD, NARROW_CARD, LOW_CARD = 1.42, 230, 130, 130

-- How many of `count` cards stand beside each other, how wide and high each one is, and the gap between them. The star at a card's corner may
-- stick out, so the row keeps a gap at both ends. On a phone on its side a card gets wider for its height, up to a square.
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

-- A big card and a small one beside it: how wide each is for the big one's height, how much lower the small one is, the
-- highest and the lowest they get, and the width of the row from which both fit beside each other, in pixels.
local BIG_WIDE, SMALL_WIDE, SMALL_TALL, PAIR_HIGH, PAIR_LOW, PAIR_FROM = 1.48, 0.76, 0.93, 420, 150, 480

-- The sizes of both cards. On an upright phone they stand below each other.
function OfferFit.pair(room: { width: number, height: number }): {
	big: { width: number, height: number },
	small: { width: number, height: number },
	isStacked: boolean,
}
	local across = room.width - 3 * OfferFit.GAP
	local isStacked = room.width < PAIR_FROM
	local widest = if isStacked then (room.width - 2 * OfferFit.GAP) / BIG_WIDE else across / (BIG_WIDE + SMALL_WIDE)
	local high = math.min(widest, PAIR_HIGH)
	if not isStacked then
		high = math.min(high, math.max(room.height - 2 * OfferFit.GAP, PAIR_LOW))
	end
	return {
		big = { width = math.floor(high * BIG_WIDE), height = math.floor(high) },
		small = { width = math.floor(high * SMALL_WIDE), height = math.floor(high * SMALL_TALL) },
		isStacked = isStacked,
	}
end

return OfferFit
