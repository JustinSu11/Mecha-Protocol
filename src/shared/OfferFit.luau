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

return OfferFit
