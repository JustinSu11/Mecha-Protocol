--!strict
-- How wide an alert may be and how big its text is, so it stays clear of the crosshair and the menu on phones.
local AlertLayout = {}

-- A phone is smaller than this one way, in pixels.
AlertLayout.SMALL = 500
-- How much of an upright phone the menu at the left takes, and the gap to the right edge.
local MENU_WIDTH, EDGE = 170, 10
local WIDEST = 600
local TEXT, SHORT_BIG_TEXT, BIG_TEXT = 18, 22, 28

-- With `fills`, the alert takes the whole width right away. Otherwise it is only as wide as its text needs.
export type Layout = { width: number, fills: boolean, textSize: number }

-- `isHighest` is for an alert about the highest grade, which is bigger where there is room.
function AlertLayout.of(screenWidth: number, screenHeight: number, isHighest: boolean): Layout
	local isNarrow, isShort = screenWidth < AlertLayout.SMALL, screenHeight < AlertLayout.SMALL
	local room = if isNarrow then screenWidth - MENU_WIDTH else screenWidth - EDGE
	local textSize = TEXT
	if isHighest and not isNarrow then
		textSize = if isShort then SHORT_BIG_TEXT else BIG_TEXT
	end
	return { width = math.clamp(room - EDGE, 0, WIDEST), fills = isShort, textSize = textSize }
end

return AlertLayout
