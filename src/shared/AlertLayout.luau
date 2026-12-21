--!strict
-- How big the small alerts at the top right are, and where they start, so they stay clear of the middle of the screen and
-- of the buttons at its edges. Justin asked on 2026-12-21 for alerts that don't get in the way.
local EdgeColumn = require("./EdgeColumn")

local AlertLayout = {}

-- A phone is smaller than this one way, in pixels.
AlertLayout.SMALL = 500
-- Below this width, the match text in the middle leaves no room beside it.
local BESIDE = 1100
local WIDE, NARROW = 320, 230
-- From the right edge, and what the buttons there need on a phone on its side.
local EDGE, RIGHT_COLUMN = 16, 170
-- How much of an upright phone the menu at the left takes.
local MENU = 170
-- The last button at the edge. When it is at the right, so are the ones an alert would cover.
local LAST_ROW = 3

-- With `isBelow`, the alerts start below the match text instead of at the top of the screen.
export type Layout = { width: number, height: number, right: number, isBelow: boolean, text: number, small: number }

function AlertLayout.of(screenWidth: number, screenHeight: number): Layout
	local isNarrow, isShort = screenWidth < AlertLayout.SMALL, screenHeight < AlertLayout.SMALL
	local isSmall = isNarrow or isShort
	local right = if EdgeColumn.isRight(LAST_ROW, screenHeight, false) and not isNarrow then RIGHT_COLUMN else EDGE
	local room = screenWidth - right - EDGE - (if isNarrow then MENU else 0)
	return {
		width = math.clamp(room, 0, if isSmall then NARROW else WIDE),
		height = if isSmall then 40 else 50,
		right = right,
		isBelow = screenWidth < BESIDE,
		text = if isSmall then 13 else 16,
		small = if isSmall then 12 else 14,
	}
end

return AlertLayout
