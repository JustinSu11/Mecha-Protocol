--!strict
-- Where everything of the reveal goes, in pixels, for any screen: the pads the new parts stand on, the list of what
-- came out, the banner and the buttons. Danny's agent asked on 2026-12-21 for one deck with the best part in front,
-- and for the button that opens more to stand a thumb's width from Collect.
local RevealLayout = {}

export type Rect = { x: number, y: number, w: number, h: number }
export type Layout = {
	banner: Rect,
	-- The best part first, in the middle and in front. The next goes to its left and the third to its right.
	pads: { Rect },
	list: Rect,
	button: { w: number, h: number },
	buttonGap: number,
	buttonBottom: number,
	isCompact: boolean,
}

-- Under this height, such as on a phone held sideways, everything is smaller.
local COMPACT = 500
local EDGE, GAP = 12, 8
local LIST_WIDTH, SMALL_LIST, LIST_SHARE = 230, 190, 0.3
-- One crate holds this many kinds of parts at most.
local ONE_CRATE = 4
-- The best part's size, as a share of the screen's height at most, and the others' size as a share of that.
local FRONT, SIDE = 0.52, 0.6
-- The best part stays in the middle of the screen unless that makes it smaller than this share of the height.
local LEAST_FRONT = 0.4
-- How much higher the others stand, as a share of the best one, because they are further back on the same deck.
local BACK = 0.08
local BUTTON_WIDTH, THUMB = 210, 44

RevealLayout.ROW = 26
RevealLayout.THUMB = THUMB

-- `rows` is how many lines the list has, or 0 without a list.
function RevealLayout.of(width: number, height: number, rows: number): Layout
	local isCompact = height < COMPACT
	local isUpright = width < height
	local hasList = rows > 0
	local top = EDGE + (if isCompact then 28 else 36) + GAP
	local button = { w = math.min(BUTTON_WIDTH, math.floor((width - 2 * EDGE - THUMB) / 2)), h = 44 }
	local buttonBottom = if isCompact then 10 else 16
	local bottom = height - buttonBottom - button.h - EDGE
	-- One more line than its rows, for its heading. All kinds of parts of one crate always fit without scrolling.
	local tall = math.min(
		RevealLayout.ROW * (rows + 1),
		math.max(math.floor(height * LIST_SHARE), RevealLayout.ROW * (ONE_CRATE + 1))
	)
	local list: Rect
	-- Where the pads may go: left of the list, or above it on an upright screen.
	local room = width - 2 * EDGE
	if isUpright then
		list = { x = EDGE, y = bottom - tall, w = room, h = tall }
		bottom -= if hasList then tall + EDGE else 0
	else
		local wide = if isCompact then SMALL_LIST else LIST_WIDTH
		list = { x = width - EDGE - wide, y = EDGE, w = wide, h = tall }
		room -= if hasList then wide + GAP else 0
	end
	-- The three pads side by side are this many times as wide as the best one.
	local across = 1 + 2 * SIDE
	local most = math.min(height * FRONT, bottom - top)
	local middle = width / 2
	local reach = math.min(middle - EDGE, EDGE + room - middle)
	local front = math.min(most, (2 * reach - 2 * GAP) / across)
	if front < height * LEAST_FRONT and not isUpright then
		middle = EDGE + room / 2
		front = math.min(most, (room - 2 * GAP) / across)
	end
	front = math.floor(front)
	local side = math.floor(front * SIDE)
	local behind = bottom - math.floor(front * BACK)
	return {
		banner = { x = math.floor(middle), y = EDGE, w = 0, h = top - EDGE - GAP },
		pads = {
			{ x = math.floor(middle - front / 2), y = bottom - front, w = front, h = front },
			{ x = math.floor(middle - front / 2) - GAP - side, y = behind - side, w = side, h = side },
			{ x = math.floor(middle - front / 2) + front + GAP, y = behind - side, w = side, h = side },
		},
		list = list,
		button = button,
		buttonGap = THUMB,
		buttonBottom = buttonBottom,
		isCompact = isCompact,
	}
end

return RevealLayout
