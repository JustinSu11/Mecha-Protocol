--!strict
-- Where the menu buttons go, in pixels. On a screen with room they are one column at the left edge, counted from the top
-- of the screen to the middle of each. On a phone they fold into one hamburger button, and open as a grid beside it.
local EdgeColumn = {}

EdgeColumn.HEIGHT = 44
-- From one button to the next where there is room, and the least room to the top of the screen.
local SPACING, EDGE = 50, 2
-- The rows on foot, counted from the middle of the screen. In a mech there are three: leaving it, Shop and Invite.
local FIRST, LAST, LAST_PILOTING = -3, 3, 2
-- The player steers with the left thumb in this much of the bottom of a phone.
local THUMB = 96
-- A narrower screen than this has no room at the top right for the Leaderboard button and STATS.
local NARROW = 500
-- The grid of a folded menu: how wide a button is, how far the grid stays from the edges, from one row to the next, and
-- the most columns.
EdgeColumn.WIDTH = 150
local SIDE, GRID_GAP, GRID_SPACING, MOST_COLUMNS = 10, 5, 45, 3

-- The player's level and Scrap sit at the top right where the screen has room beside the next match. That takes this
-- width. Everything else there starts below them: the top edge, and below that row.
local LEVEL_NEEDS, TOP, BELOW_LEVEL = 900, 10, 50

export type Place = { x: number, y: number }

-- Whether the buttons fold into one: on an upright phone, and where the whole column doesn't fit above the thumb.
function EdgeColumn.folds(width: number, height: number): boolean
	return width < NARROW or height / 2 + LAST * SPACING + EdgeColumn.HEIGHT / 2 > height - THUMB
end

function EdgeColumn.hasLevel(width: number, height: number): boolean
	return width >= LEVEL_NEEDS and not EdgeColumn.folds(width, height)
end

-- Where the Leaderboard button starts at the top right.
function EdgeColumn.topRight(width: number, height: number): number
	return if EdgeColumn.hasLevel(width, height) then BELOW_LEVEL else TOP
end

-- The Leaderboard button and STATS beside it take this much of the top right, with a gap, unless they are folded.
local TOP_BUTTONS = 288

-- The middle of the match clock's plate at the very top, `plate` wide. It is the screen's middle, or further left where
-- the plate would touch STATS.
function EdgeColumn.clock(width: number, height: number, plate: number): number
	return if EdgeColumn.folds(width, height) then width / 2 else math.min(width / 2, width - TOP_BUTTONS - plate / 2)
end

-- `row` counts down from the middle of the screen. In a mech, row 0 is for leaving it.
function EdgeColumn.middle(row: number, height: number, isPiloting: boolean): number
	local half = EdgeColumn.HEIGHT / 2
	if isPiloting then
		local spacing = math.min(SPACING, (height - THUMB - EdgeColumn.HEIGHT - EDGE) / LAST_PILOTING)
		return math.min(height / 2 + row * spacing, height - THUMB - half - (LAST_PILOTING - row) * spacing)
	end
	return math.max(height / 2 + FIRST * SPACING, EDGE + half) + (row - FIRST) * SPACING
end

-- The left edge and the middle of the hamburger button, a square as high as the other buttons. It takes the place of
-- the first button that folds into it.
function EdgeColumn.burger(height: number, isPiloting: boolean): Place
	return { x = SIDE, y = EdgeColumn.middle(if isPiloting then 1 else FIRST, height, isPiloting) }
end

-- The top left corner of the ADMIN button when nothing is in its way. On a phone it is beside the hamburger button, and
-- above the grid that opens below it.
function EdgeColumn.admin(width: number, height: number): Place
	return if EdgeColumn.folds(width, height)
		then { x = SIDE + EdgeColumn.HEIGHT + 8, y = EDGE }
		else { x = 12, y = 12 }
end

-- The left edge and the middle of button `at` of an open folded menu, counted from 1. On foot the grid is below the
-- hamburger button. In a mech there are only two, beside it, because the button for leaving is above.
function EdgeColumn.folded(at: number, width: number, height: number, isPiloting: boolean): Place
	local burger = EdgeColumn.burger(height, isPiloting)
	local across = EdgeColumn.WIDTH + GRID_GAP
	local left = if isPiloting then SIDE + EdgeColumn.HEIGHT + GRID_GAP else SIDE
	local columns = math.clamp((width - left - SIDE + GRID_GAP) // across, 1, MOST_COLUMNS)
	local down = (at - 1) // columns + (if isPiloting then 0 else 1)
	return {
		x = left + (at - 1) % columns * across,
		y = burger.y + down * GRID_SPACING + (if isPiloting then 0 else 3),
	}
end

-- The row of a button in a mech, where leaving it comes first.
function EdgeColumn.pilotRow(slot: number): number
	return math.max(slot, 1)
end

return EdgeColumn
