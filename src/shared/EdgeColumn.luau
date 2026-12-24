--!strict
-- Where the menu buttons go, in pixels. On a screen with room they are one column at the left edge, counted from the top
-- of the screen to the middle of each. On a phone they fold into one hamburger button, and open as a grid beside it. Only
-- the shop keeps a button of its own there.
local EdgeColumn = {}

-- How tall and wide a button of the column is and the gap to the next, as in the Hangar frame. On a touch screen it is as
-- tall as a thumb needs, which callers pass as `tall`. The buttons of a folded menu always are.
EdgeColumn.BUTTON, EdgeColumn.WIDE, EdgeColumn.HEIGHT = 40, 168, 44
local GAP = 4
-- The least room to the top of the screen, and from the left edge to the column.
local EDGE = 2
EdgeColumn.LEFT = 16
-- The rows on foot, from Shop to Settings, with row 1 in the middle of the screen. In a mech there are three:
-- leaving it, Shop and Invite.
local FIRST, MIDDLE, LAST, LAST_PILOTING = -3, 1, 6, 2
-- The player steers with the left thumb in this much of the bottom of a phone.
local THUMB = 96
-- A screen narrower than this is an upright phone.
local NARROW = 500
-- The grid of a folded menu: how wide a button is, how far the grid stays from the edges, from one row to the next, and
-- the most columns.
EdgeColumn.WIDTH = 150
local SIDE, GRID_GAP, GRID_SPACING, MOST_COLUMNS = 10, 5, 45, 3
-- The shop's own button beside a folded menu is wide enough for its name and a count of crates with three digits. On an
-- upright phone their row starts this far down, below the level.
local SHOP_WIDTH, UPRIGHT_ROW = 110, 54

-- The player's level and Scrap sit in the strip at the very top, at the right, where there is room beside the next match.
-- That takes this width, and less on a phone, where all of it is smaller. A phone's screen is this low at most. What
-- else is at the top right starts right below the strip, or a bit lower without the level.
local LEVEL_NEEDS, PHONE_LEVEL_NEEDS, PHONE_HEIGHT, BELOW_LEVEL, TOP = 900, 640, 500, 2, 10

export type Place = { x: number, y: number }

-- Whether the buttons fold into one: on an upright phone, and where the whole column doesn't fit. On a touch screen, whose
-- buttons are taller than the design's, it has to end above the thumb.
function EdgeColumn.folds(width: number, height: number, tall: number?): boolean
	local button = tall or EdgeColumn.BUTTON
	local below = if button > EdgeColumn.BUTTON then THUMB else TOP
	return width < NARROW or height / 2 + (LAST - MIDDLE) * (button + GAP) + button / 2 > height - below
end

function EdgeColumn.hasLevel(width: number, height: number): boolean
	return width >= if height < PHONE_HEIGHT then PHONE_LEVEL_NEEDS else LEVEL_NEEDS
end

-- Where the first thing at the top right starts, such as the tip.
function EdgeColumn.topRight(width: number, height: number): number
	return if EdgeColumn.hasLevel(width, height) then BELOW_LEVEL else TOP
end

-- The middle of the match clock's plate at the very top, `plate` wide. It is the screen's middle, or as close to it as
-- Roblox's own buttons allow, which take `left` and `right` of the strip.
function EdgeColumn.clock(width: number, plate: number, left: number, right: number): number
	return math.min(math.max(width / 2, left + plate / 2), math.max(width - right, left + plate) - plate / 2)
end

-- `row` counts down from the middle of the screen. In a mech, row 0 is for leaving it.
function EdgeColumn.middle(row: number, height: number, isPiloting: boolean, tall: number?): number
	local button = tall or EdgeColumn.BUTTON
	local half, spacing = button / 2, button + GAP
	if isPiloting then
		local tight = math.min(spacing, (height - THUMB - button - EDGE) / LAST_PILOTING)
		return math.min(height / 2 + row * tight, height - THUMB - half - (LAST_PILOTING - row) * tight)
	end
	return math.max(height / 2 + (FIRST - MIDDLE) * spacing, EDGE + half) + (row - FIRST) * spacing
end

-- How far down the hamburger button and the shop's reach on foot on an upright phone. They are in a row of their own right
-- below the level, and what else is at the top starts below them. 0 on other screens, which have room beside them.
function EdgeColumn.rowEnds(width: number, height: number): number
	return if width < NARROW and width < height then UPRIGHT_ROW + EdgeColumn.HEIGHT else 0
end

-- The left edge and the middle of the hamburger button, a square as high as the other buttons. On foot it is at the top of
-- the column, and in a mech below the shop.
function EdgeColumn.burger(width: number, height: number, isPiloting: boolean): Place
	local row, ends = if isPiloting then LAST_PILOTING else FIRST, EdgeColumn.rowEnds(width, height)
	return {
		x = SIDE,
		y = if ends > 0 and not isPiloting
			then ends - EdgeColumn.HEIGHT / 2
			else EdgeColumn.middle(row, height, isPiloting, EdgeColumn.HEIGHT),
	}
end

-- The left edge, the middle and the width of the shop's own button on a phone. On foot it is beside the hamburger button.
-- In a mech the pilot's weapons need that room, so it is a square with only its icon, above the hamburger button.
function EdgeColumn.shop(width: number, height: number, isPiloting: boolean): (number, number, number)
	if isPiloting then
		return SIDE, EdgeColumn.middle(1, height, true, EdgeColumn.HEIGHT), EdgeColumn.HEIGHT
	end
	return SIDE + EdgeColumn.HEIGHT + GRID_GAP, EdgeColumn.burger(width, height, false).y, SHOP_WIDTH
end

-- The top left corner of the ADMIN button when nothing is in its way. On a phone it is beside the shop's button, and
-- above the grid that opens below it.
function EdgeColumn.admin(width: number, height: number, tall: number?): Place
	if not EdgeColumn.folds(width, height, tall) then
		return { x = 12, y = 12 }
	end
	local shop, _, wide = EdgeColumn.shop(width, height, false)
	return { x = shop + wide + 8, y = if EdgeColumn.rowEnds(width, height) > 0 then UPRIGHT_ROW else EDGE }
end

-- The left edge, the middle and the width of button `at` of an open folded menu, counted from 1. On foot the grid is below
-- the hamburger button, and on an upright phone two buttons fill the screen's width, so nothing behind them sticks out. In
-- a mech it is beside the hamburger button, because that is the last row above the thumb.
function EdgeColumn.folded(at: number, width: number, height: number, isPiloting: boolean): (number, number, number)
	local burger = EdgeColumn.burger(width, height, isPiloting)
	local left = if isPiloting then SIDE + EdgeColumn.HEIGHT + GRID_GAP else SIDE
	local top = if isPiloting then burger.y else burger.y + GRID_SPACING + 3
	local wide = if EdgeColumn.rowEnds(width, height) > 0 and not isPiloting
		then (width - 2 * SIDE - GRID_GAP) // 2
		else EdgeColumn.WIDTH
	local across = wide + GRID_GAP
	local columns = math.clamp((width - left - SIDE + GRID_GAP) // across, 1, MOST_COLUMNS)
	return left + (at - 1) % columns * across, top + (at - 1) // columns * GRID_SPACING, wide
end

-- The row of a button in a mech, where leaving it comes first.
function EdgeColumn.pilotRow(slot: number): number
	return math.max(slot, 1)
end

return EdgeColumn
