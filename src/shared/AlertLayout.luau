--!strict
-- How big the small alerts at the top right are, and where they start, so they stay clear of the middle of the screen and
-- of the buttons at its edges. Justin asked on 2026-12-21 for alerts that don't get in the way.
local AlertLayout = {}

-- A phone is smaller than this one way, in pixels.
AlertLayout.SMALL = 500
-- Below this width, the match text in the middle leaves no room beside it.
local BESIDE = 1100
-- As wide as the tip card above them.
local WIDE, NARROW = 280, 230
-- From the edges of the screen, and what the menu button at the left needs on an upright phone.
local EDGE, MENU = 16, 44

-- With `isBelow`, the alerts start below the match text instead of at the top of the screen.
export type Layout = { width: number, height: number, right: number, isBelow: boolean, text: number, small: number }

function AlertLayout.of(screenWidth: number, screenHeight: number): Layout
	local isNarrow, isShort = screenWidth < AlertLayout.SMALL, screenHeight < AlertLayout.SMALL
	local isSmall = isNarrow or isShort
	local room = screenWidth - 2 * EDGE - (if isNarrow then MENU else 0)
	return {
		width = math.clamp(room, 0, if isSmall then NARROW else WIDE),
		height = if isSmall then 40 else 48,
		right = EDGE,
		isBelow = screenWidth < BESIDE,
		text = if isSmall then 13 else 15,
		small = if isSmall then 12 else 13,
	}
end

return AlertLayout
