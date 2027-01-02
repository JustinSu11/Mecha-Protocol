--!strict
-- Where the menu buttons go, in pixels. On foot there are only three at the left edge, one below the other, as Justin asked
-- on 2026-12-24: the shop, the menu and the settings. The menu opens a grid with everything else beside them. On an
-- upright phone the menu and the settings are squares with an icon, and the shop keeps its name.
local EdgeColumn = {}

-- How tall and wide a button of the column is and the gap to the next, as in the Hangar frame. On a touch screen it is as
-- tall as a thumb needs, which callers pass as `tall`. A phone's always are.
EdgeColumn.BUTTON, EdgeColumn.WIDE, EdgeColumn.HEIGHT = 40, 168, 44
local GAP = 4
-- The three on foot, from the top. In a mech leaving it is above the shop, and Invite has the menu's place.
EdgeColumn.LEAVE, EdgeColumn.SHOP, EdgeColumn.MENU, EdgeColumn.SETTINGS = 0, 1, 2, 3
-- The least room to the top of the screen, and from the left edge to the column, there and on a phone.
local EDGE = 2
EdgeColumn.LEFT = 16
local SIDE = 10
-- The player steers with the left thumb in this much of the bottom of a phone. Others only need a little room there.
local THUMB, BOTTOM = 96, 10
-- A screen narrower than this is an upright phone, and a lower one a phone on its side.
local NARROW, LOW = 500, 500
-- A phone's rows are this far apart, so four of them fit above the thumb on the smallest one. On an upright phone they
-- start this far down, below the level.
local PHONE_SPACING, UPRIGHT_ROW = 46, 54
-- A button with a name on a phone is wide enough for the shop's and a count of crates with three digits.
local PHONE_WIDE = 120
-- The open menu: the gap between two buttons beside each other, how narrow and how wide a phone makes them, and the most
-- columns there and on a bigger screen, where three make it as high as the column beside it.
local GRID_GAP, GRID_LEAST, GRID_MOST, PHONE_COLUMNS, COLUMNS = 5, 132, 150, 4, 3
-- From the column to the menu on a bigger screen. On a phone it is the same as between its buttons.
local GRID_LEFT = 14

-- The player's level and Scrap sit in the strip at the very top, at the right, where there is room beside the next match.
-- That takes this width, and less on a phone, where all of it is smaller. What else is at the top
-- right starts right below the strip, or a bit lower without the level.
local LEVEL_NEEDS, PHONE_LEVEL_NEEDS, BELOW_LEVEL, TOP = 900, 640, 2, 10

-- Whether this is a phone's screen.
function EdgeColumn.isSmall(width: number, height: number): boolean
	return width < NARROW or height < LOW
end

function EdgeColumn.hasLevel(width: number, height: number): boolean
	return width >= if height < LOW then PHONE_LEVEL_NEEDS else LEVEL_NEEDS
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

-- The middle of a row in a mech.
local function middle(row: number, height: number, tall: number?): number
	local button = tall or EdgeColumn.BUTTON
	local spacing = math.min(button + GAP, (height - THUMB - button - EDGE) / EdgeColumn.MENU)
	return math.min(height / 2 + row * spacing, height - THUMB - button / 2 - (EdgeColumn.MENU - row) * spacing)
end

local function isUpright(width: number, height: number): boolean
	return width < NARROW and width < height
end

-- The left edge, the middle and the width of a button of the column. Where a phone only has room for an icon it is a
-- square: in a mech, with the pilot's weapons beside it, and on an upright phone all but the shop, with the cards.
function EdgeColumn.place(
	row: number,
	width: number,
	height: number,
	isPiloting: boolean,
	tall: number?
): (number, number, number)
	if EdgeColumn.isSmall(width, height) then
		if isPiloting then
			return SIDE, middle(row, height, EdgeColumn.HEIGHT), EdgeColumn.HEIGHT
		end
		local isNarrow = isUpright(width, height)
		local first = (if isNarrow then UPRIGHT_ROW else EDGE) + EdgeColumn.HEIGHT / 2
		local wide = if isNarrow and row ~= EdgeColumn.SHOP then EdgeColumn.HEIGHT else PHONE_WIDE
		return SIDE, first + (row - EdgeColumn.SHOP) * PHONE_SPACING, wide
	end
	local spacing = (tall or EdgeColumn.BUTTON) + GAP
	local y = if isPiloting then middle(row, height, tall) else height / 2 + (row - EdgeColumn.MENU) * spacing
	return EdgeColumn.LEFT, y, EdgeColumn.WIDE
end

-- How wide the button to leave the mech is. On an upright phone its name would reach into the crosshair and the weapon energy
-- beside it, so it is a square with the icon there, like the shop in a mech. `isAsked` is while a prompt tells the player to
-- tap it by its name.
function EdgeColumn.leaveWide(width: number, height: number, isAsked: boolean): number
	return if isUpright(width, height) and not isAsked then EdgeColumn.HEIGHT else EdgeColumn.WIDE
end

-- How far down the shop's button and the last of the three reach on an upright phone, on foot. The cards at the right
-- have room beside the squares, so they start below the shop. The lines in the middle are as wide as the screen, so they
-- start below all three. 0 on other screens, which have room beside them.
function EdgeColumn.rowEnds(width: number, height: number): number
	return if isUpright(width, height) then UPRIGHT_ROW + EdgeColumn.HEIGHT else 0
end
function EdgeColumn.ends(width: number, height: number): number
	local row = EdgeColumn.rowEnds(width, height)
	return if row > 0 then row + (EdgeColumn.SETTINGS - EdgeColumn.SHOP) * PHONE_SPACING else 0
end

-- The left edge, the middle and the width of button `at` of the `count` in the open menu. The grid is right of the column,
-- which stays where it is. It starts beside the shop, and next to squares beside the menu's button.
function EdgeColumn.grid(
	at: number,
	count: number,
	width: number,
	height: number,
	isPiloting: boolean,
	tall: number?
): (number, number, number)
	local isSmall = EdgeColumn.isSmall(width, height)
	local row = if isSmall and (isPiloting or isUpright(width, height)) then EdgeColumn.MENU else EdgeColumn.SHOP
	local x, first, beside = EdgeColumn.place(row, width, height, isPiloting, tall)
	local left = x + beside + if isSmall then GRID_GAP else GRID_LEFT
	local room = width - left - SIDE + GRID_GAP
	local least, most = EdgeColumn.WIDE, COLUMNS
	if isSmall then
		least, most = GRID_LEAST, PHONE_COLUMNS
	end
	local columns = math.clamp(room // (least + GRID_GAP), 1, most)
	local wide, spacing = EdgeColumn.WIDE, (tall or EdgeColumn.BUTTON) + GAP
	if isSmall then
		wide, spacing = math.min(room // columns - GRID_GAP, GRID_MOST), PHONE_SPACING
	else
		-- On a low tablet it moves up, to end above the thumb.
		local button = spacing - GAP
		local below = if button > EdgeColumn.BUTTON then THUMB else BOTTOM
		first = math.min(first, height - below - button / 2 - ((count - 1) // columns) * spacing)
	end
	return left + (at - 1) % columns * (wide + GRID_GAP), first + (at - 1) // columns * spacing, wide
end

-- The top left corner of the ADMIN button when nothing is in its way. On a phone it is beside the shop's button.
function EdgeColumn.admin(width: number, height: number): (number, number)
	if not EdgeColumn.isSmall(width, height) then
		return 12, 12
	end
	return SIDE + PHONE_WIDE + 8, if isUpright(width, height) then UPRIGHT_ROW else EDGE
end

return EdgeColumn
