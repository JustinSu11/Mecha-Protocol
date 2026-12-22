--!strict
-- How large a wide shop offer gets, so its price can be seen without scrolling.
local OfferFit = {}

-- How high a card is for its width where there is room, and the flattest it gets. The widest it gets, in pixels.
local HIGH, FLAT, WIDEST = 0.42, 0.27, 900
-- The heading above the card and the gaps around both, in pixels.
local HEADING = 52

-- `room` is the width of the row and the height of the list it is in, both in pixels.
function OfferFit.wide(room: { width: number, height: number }): (number, number)
	local width = math.floor(math.min(room.width, WIDEST))
	local height = math.clamp(room.height - HEADING, width * FLAT, width * HIGH)
	return width, math.floor(height)
end

-- Upright cards beside each other: how high one is for its width, the widest and the narrowest it gets before the row
-- breaks into two, the gaps between them, and the lowest one, in pixels.
OfferFit.GAP = 22
local TALL, WIDE_CARD, NARROW_CARD, LOW_CARD = 1.42, 230, 130, 130

-- How many of `count` cards stand beside each other, and how wide and high each one is. The star at a card's corner may
-- stick out, so the row keeps a gap at both ends. On a phone on its side a card gets wider for its height, up to a square.
function OfferFit.cards(room: { width: number, height: number }, count: number): (number, number, number)
	local across = room.width - OfferFit.GAP
	local columns = math.clamp((across + OfferFit.GAP) // (NARROW_CARD + OfferFit.GAP), 1, math.max(count, 1))
	local width = math.floor(math.clamp(across / columns - OfferFit.GAP, 1, WIDE_CARD))
	local height = math.min(math.floor(width * TALL), math.max(math.floor(room.height) - HEADING, LOW_CARD))
	return columns, math.min(width, height), height
end

return OfferFit
