--!strict
-- Where the builder's pieces go for a screen size, in pixels, as in the two builder frames of the design. A bar across
-- the very top of the screen is always there, beside Roblox's own buttons. While building, the mech has the middle, its numbers sit at the right and the quick slots at
-- the bottom. The part list opens over the middle: the kinds at the left, the cards, and the picked part at the right.
local GridFit = require("./GridFit")
local TextPx = require("./TextPx")
local UiText = require("./UiText")

local BuilderLayout = {}

export type Rect = { x: number, y: number, w: number, h: number }
-- The pieces that are missing are hidden. `free` is the room for the mech, which the part list may cover.
export type Layout = {
	-- Phones get smaller pieces.
	compact: boolean,
	-- A computer or a controller with nothing open: the mouse or a stick steers the camera and a crosshair shows.
	look: boolean,
	-- The bar, and what is on it: the screen's name, four tools, the Power, the match clock or FIGHT, and TEST, EXIT and
	-- SAVE. On a small phone on its side, the clock's place is below the bar.
	bar: Rect,
	title: Rect?,
	tools: Rect,
	power: Rect,
	clock: Rect,
	ends: Rect,
	-- The five other tools, in `moreColumns` columns.
	more: Rect?,
	moreColumns: number,
	kinds: Rect?,
	-- The search box and the filters, over the cards.
	search: Rect?,
	-- The four kinds of body block, in `blockColumns` columns.
	blocks: Rect?,
	blockColumns: number,
	cards: Rect?,
	columns: number,
	card: { w: number, h: number },
	gap: number,
	-- The most room the picked part may take.
	detail: Rect?,
	paint: Rect?,
	-- All the mech's numbers and checks, three of them in a small panel, or one line on an upright phone.
	stats: Rect?,
	mech: Rect?,
	chip: Rect?,
	-- The keys, on a computer.
	help: Rect?,
	-- A line of help or a warning, and the picked part's name above the quick slots.
	hint: Rect,
	tag: Rect?,
	-- The quick slots. A phone hides them while painting.
	hotbar: Rect?,
	slot: number,
	free: Rect,
}
-- The free room as the camera sees it, in pixels. `right` and `down` are how far its middle is from the point the camera
-- looks at. `focal` is how many pixels something looks wide for each stud of width, from one stud away.
export type Frame = { right: number, down: number, halfWidth: number, halfHeight: number, focal: number }
-- What is open. "Parts" is the paint panel while painting.
export type Drawer = "Parts" | "Stats"

BuilderLayout.SLOTS, BuilderLayout.SLOT_GAP = 9, 4
BuilderLayout.TOOLS, BuilderLayout.MORE = 4, 5
-- Between two buttons, and room for the scroll bar beside the cards.
BuilderLayout.BUTTON_GAP, BuilderLayout.BAR = 4, 8
BuilderLayout.BLOCKS = 4

local GAP = 8
-- How tall the panel with the mech's numbers is, on a computer and on a phone: its strip, three numbers and a line that
-- says whether it can fight, with as much room below them as at the sides.
local NUMBERS, PHONE_NUMBERS = 116, 97
-- The most the Power and the clock take on the bar, and the least the clock needs.
local POWER, CLOCK, LEAST_CLOCK = 230, 190, 90
-- The least a phone's bar gives them side by side: a line for "2,500 / 2,500", and FIGHT's button, which says "0:00
-- CANCEL" while the player is queued.
local LEAST_POWER, FIGHT = 70, 90

-- The Power goes in the middle of the room between the tools and EXIT, with the clock at its right. Where that leaves the
-- clock too little, the Power moves left to make room.
local function middle(from: number, to: number, y: number, h: number): (Rect, Rect)
	local room = to - from
	local side = (room - POWER) // 2
	if side >= LEAST_CLOCK + GAP then
		local wide = math.min(CLOCK, side - GAP)
		return { x = from + side, y = y, w = POWER, h = h }, { x = to - wide, y = y, w = wide, h = h }
	end
	local clock = math.clamp(math.floor(room * 0.42), FIGHT, CLOCK)
	local power = math.min(POWER, room - clock - GAP)
	return { x = to - clock - GAP - power, y = y, w = power, h = h }, { x = to - clock, y = y, w = clock, h = h }
end

local function hotbarAt(width: number, height: number, edge: number, slot: number): Rect
	local w = BuilderLayout.SLOTS * slot + (BuilderLayout.SLOTS - 1) * BuilderLayout.SLOT_GAP
	return { x = (width - w) // 2, y = height - edge - slot, w = w, h = slot }
end

-- Takes a row for the kinds of block off the top of the room for the cards.
local function addBlocks(layout: Layout, list: Rect, columns: number, tall: number, gap: number)
	layout.blocks = { x = list.x, y = list.y, w = list.w, h = tall }
	layout.blockColumns = columns
	list.y += tall + gap
	list.h -= tall + gap
end

local function fillCards(layout: Layout, list: Rect, least: number, tall: number, gap: number)
	local room = list.w - BuilderLayout.BAR
	layout.cards = list
	layout.gap = gap
	layout.columns = GridFit.columns(room, least, gap)
	layout.card = { w = GridFit.cell(room, layout.columns, gap), h = tall }
end

local function computer(
	width: number,
	height: number,
	drawer: Drawer?,
	isPainting: boolean,
	hasBlocks: boolean,
	left: number,
	right: number,
	onTouch: boolean,
	onPad: boolean
): Layout
	local edge, bar, side, numbers = 16, 52, 168, 220
	local top = bar + 14
	-- The quick slots fit between the two columns.
	local slots = BuilderLayout.SLOTS
	local slot = math.min(56, (width - 2 * (edge + numbers + GAP) - (slots - 1) * BuilderLayout.SLOT_GAP) // slots)
	local hotbar = hotbarAt(width, height, edge, slot)
	local tag = { x = 0, y = hotbar.y - 38, w = 0, h = 30 }
	local titleAt = math.max(edge, left)
	local toolsAt, toolsWidth, endsWidth = titleAt + 76, 4 * 98 + 12, 248
	-- TEST also names the button a controller holds, where the bar has the room.
	if onPad and width >= 1180 then
		endsWidth += 40
	end
	local endsAt = width - math.max(edge, right) - endsWidth
	local power, clock = middle(toolsAt + toolsWidth + GAP, endsAt - GAP, 9, 34)
	local free = { x = edge + numbers + GAP, y = top, w = 0, h = 0 }
	free.w = width - 2 * free.x
	free.h = tag.y - 32 - free.y
	tag.x, tag.w = free.x, free.w
	local layout: Layout = {
		compact = false,
		-- A finger taps the mech itself, so a tablet has no crosshair.
		look = drawer == nil and not onTouch,
		bar = { x = 0, y = 0, w = width, h = bar },
		title = { x = titleAt, y = 0, w = toolsAt - titleAt, h = bar },
		tools = { x = toolsAt, y = 9, w = toolsWidth, h = 34 },
		power = power,
		clock = clock,
		ends = { x = endsAt, y = 9, w = endsWidth, h = 34 },
		blockColumns = BuilderLayout.BLOCKS,
		moreColumns = 2,
		columns = 2,
		card = { w = 0, h = 0 },
		gap = 0,
		mech = { x = width - edge - numbers, y = top, w = numbers, h = NUMBERS },
		hint = { x = free.x, y = tag.y - 28, w = free.w, h = 24 },
		tag = tag,
		hotbar = hotbar,
		slot = slot,
		free = free,
	}
	local tall = if onTouch then 3 * 44 + 2 * BuilderLayout.BUTTON_GAP else 110
	local more = { x = edge, y = height - edge - tall, w = side, h = tall }
	if not drawer then
		if onTouch then
			layout.more = more
		else
			layout.help = { x = edge, y = height - edge - 164, w = 190, h = 164 }
		end
		return layout
	end
	layout.more = more
	if drawer == "Stats" then
		layout.mech = nil
		local wide = 260
		layout.stats = { x = width - edge - wide, y = top, w = wide, h = hotbar.y - GAP - top }
		free.w -= wide - numbers
	elseif isPainting then
		local wide = 248
		layout.paint = { x = edge, y = top, w = wide, h = more.y - GAP - top }
		free.x += wide - numbers
		free.w -= wide - numbers
	else
		layout.kinds = { x = edge, y = top, w = side, h = more.y - GAP - top }
		local from, to = edge + side + 10, width - edge - numbers
		local across, bottom = to - 16 - from, hotbar.y - 32
		layout.search = { x = from, y = top, w = across, h = 34 }
		local below = top + 34 + GAP
		local list = { x = from, y = below, w = across, h = bottom - below }
		if hasBlocks then
			addBlocks(layout, list, BuilderLayout.BLOCKS, 68, GAP)
		end
		-- A low window gets shorter cards, so two lines still show.
		fillCards(layout, list, 140, math.min(134, (list.h - 10) // 2), 10)
		layout.detail = { x = to, y = top, w = numbers, h = height - edge - NUMBERS - GAP - top }
		-- The numbers go below the picked part.
		layout.mech = { x = to, y = height - edge - NUMBERS, w = numbers, h = NUMBERS }
		layout.tag = nil
		layout.hint = { x = from, y = hotbar.y - 28, w = across, h = 24 }
	end
	if layout.tag then
		tag.x, tag.w = free.x, free.w
		layout.hint.x, layout.hint.w = free.x, free.w
	end
	return layout
end

-- A phone on its side, or a small window.
local function sideways(
	width: number,
	height: number,
	drawer: Drawer?,
	isPainting: boolean,
	hasBlocks: boolean,
	left: number,
	right: number
): Layout
	local edge, bar, side, numbers, moreWidth = 8, 46, 108, 160, 84
	local top = bar + GAP
	local hotbar = hotbarAt(width, height, edge, 44)
	local titleAt, endsWidth = math.max(edge, left), 184
	local endsAt = width - math.max(edge, right) - endsWidth
	-- The name only shows where the bar has room for it beside the rest. The tools then get a little narrower.
	local toolsWidth, titleWidth = 4 * 58 + 12, 48
	local least = 100 + LEAST_CLOCK + 3 * GAP
	if titleAt + titleWidth + toolsWidth + least > endsAt then
		toolsWidth = 4 * 52 + 12
		if titleAt + titleWidth + toolsWidth + least > endsAt then
			titleWidth = 0
		end
	end
	local toolsAt, to = titleAt + titleWidth, endsAt - GAP
	-- The smallest phones take a little from the tools for the Power, but never so much that a finger misses them.
	toolsWidth = math.clamp(to - LEAST_POWER - GAP - toolsAt, 4 * 44 + 12, toolsWidth)
	local from = toolsAt + toolsWidth + GAP
	local power, clock = middle(from, to, 6, 34)
	-- The panels at the right start here. On a small phone, FIGHT stands above them, because the bar has no room for it.
	local column = top
	if to - from < LEAST_POWER + GAP + FIGHT then
		power = { x = from, y = 6, w = math.max(to - from, 0), h = 34 }
		clock = { x = width - edge - numbers, y = top, w = numbers, h = 44 }
		column = top + 44 + GAP
	end
	local free = { x = edge + moreWidth + GAP, y = top + 38, w = 0, h = 0 }
	free.w = width - edge - numbers - GAP - free.x
	local tag = { x = free.x, y = hotbar.y - 28, w = free.w, h = 24 }
	free.h = tag.y - 4 - free.y
	local layout: Layout = {
		compact = true,
		look = false,
		bar = { x = 0, y = 0, w = width, h = bar },
		title = if titleWidth > 0 then { x = titleAt, y = 0, w = titleWidth, h = bar } else nil,
		tools = { x = toolsAt, y = 1, w = toolsWidth, h = 44 },
		power = power,
		clock = clock,
		ends = { x = endsAt, y = 1, w = endsWidth, h = 44 },
		blockColumns = BuilderLayout.BLOCKS,
		moreColumns = 1,
		columns = 2,
		card = { w = 0, h = 0 },
		gap = 0,
		hint = { x = free.x, y = top, w = free.w, h = 34 },
		tag = tag,
		hotbar = hotbar,
		slot = 44,
		free = free,
	}
	local deep = hotbar.y - GAP - top
	if drawer == "Parts" and not isPainting then
		layout.kinds = { x = edge, y = top, w = side, h = deep }
		local listAt, detailAt = edge + side + 6, width - edge - numbers
		local list = { x = listAt, y = top, w = detailAt - GAP - listAt, h = deep }
		-- On the lowest phones the kinds of block take the filters' place. They only show while no filter is on.
		if deep >= 264 or not hasBlocks then
			layout.search = { x = listAt, y = top, w = list.w, h = 36 }
			list.y += 41
			list.h -= 41
		end
		if hasBlocks then
			addBlocks(layout, list, BuilderLayout.BLOCKS, 44, 5)
		end
		fillCards(layout, list, 100, 74, 5)
		layout.detail = { x = detailAt, y = column, w = numbers, h = top + deep - column }
		layout.tag = nil
		-- Warnings go beside the quick slots' place, over the bottom of the cards, so they still show.
		layout.hint = { x = listAt, y = hotbar.y - GAP - 22, w = list.w, h = 22 }
		list.h -= 26
		return layout
	end
	layout.more = { x = edge, y = top, w = moreWidth, h = math.min(deep, 5 * 44 + 16) }
	layout.mech = { x = width - edge - numbers, y = column, w = numbers, h = PHONE_NUMBERS }
	if drawer == "Stats" then
		layout.mech = nil
		layout.stats = { x = width - edge - 250, y = column, w = 250, h = top + deep - column }
		free.w -= 250 - numbers
	elseif drawer then
		local wide = 250
		layout.more = nil
		-- Nothing is placed while painting, so the panel takes the quick slots' room too, and three rows of colors show.
		layout.hotbar = nil
		layout.paint = { x = edge, y = top, w = wide, h = height - edge - top }
		free.x += wide - moreWidth
		free.w -= wide - moreWidth
	end
	tag.x, tag.w = free.x, free.w
	layout.hint.x, layout.hint.w = free.x, free.w
	return layout
end

-- An upright phone or tablet: the bar has two lines, and what is open is a sheet at the bottom. Roblox's buttons take the
-- left of the first line, so beside them the tools get a line of their own.
local function upright(
	width: number,
	height: number,
	drawer: Drawer?,
	isPainting: boolean,
	hasBlocks: boolean,
	left: number,
	right: number
): Layout
	local edge, line = 8, 44
	local across = width - 2 * edge
	-- Without Roblox's buttons, the four tools and the three at the end share one line, where seven still fit a finger.
	local isShared = left > edge or right > edge or (across - 6 * BuilderLayout.BUTTON_GAP) // 7 < 52
	local bar = if isShared then 3 * line + 10 else 2 * line + 10
	local slots = if isShared then 6 else 7
	local button = (across - (slots - 1) * BuilderLayout.BUTTON_GAP) // slots
	local toolsWidth = 4 * button + 3 * BuilderLayout.BUTTON_GAP
	local endsWidth = 3 * button + 2 * BuilderLayout.BUTTON_GAP
	local power, clock = middle(edge, width - edge, bar - line - 2, line - 4)
	local endsAt = width - math.max(edge, right) - endsWidth
	local title: Rect? = nil
	local tools = { x = edge, y = 4, w = toolsWidth, h = line }
	if isShared then
		tools = { x = edge, y = line + 8, w = across, h = line }
		local titleAt = math.max(edge, left)
		if titleAt + 56 <= endsAt then
			title = { x = titleAt, y = 4, w = 56, h = line }
		end
	end
	local top = bar + GAP
	local chip = { x = edge, y = top, w = across, h = 44 }
	local more = { x = edge, y = chip.y + chip.h + 4, w = across, h = line }
	local hint = { x = edge, y = more.y + more.h + 4, w = across, h = 44 }
	local free = { x = edge, y = hint.y + hint.h, w = across, h = 0 }
	free.h = height - edge - 32 - free.y
	local layout: Layout = {
		compact = true,
		look = false,
		bar = { x = 0, y = 0, w = width, h = bar },
		title = title,
		tools = tools,
		power = power,
		clock = clock,
		ends = { x = endsAt, y = 4, w = endsWidth, h = line },
		more = more,
		blockColumns = BuilderLayout.BLOCKS,
		moreColumns = BuilderLayout.MORE,
		chip = chip,
		columns = 2,
		card = { w = 0, h = 0 },
		gap = 0,
		hint = hint,
		tag = { x = edge, y = height - edge - 28, w = across, h = 28 },
		slot = 0,
		free = free,
	}
	if not drawer then
		return layout
	end
	layout.tag = nil
	if drawer == "Parts" and not isPainting then
		layout.more, layout.chip = nil, nil
		layout.hint = { x = edge, y = height - edge - 40, w = across, h = 40 }
		local sheet = 204
		local detail = { x = edge, y = layout.hint.y - GAP - sheet, w = across, h = sheet }
		layout.detail = detail
		local deep = detail.y - GAP - top
		layout.kinds = { x = edge, y = top, w = 100, h = deep }
		local from = edge + 106
		-- The filters have a line of their own below the search box, as in the parts window, but not over the kinds of
		-- block, which only show while no filter is on.
		local filters = if hasBlocks then 36 else 2 * 36 + 5
		local list = { x = from, y = top + filters + 5, w = width - edge - from, h = deep - filters - 5 }
		layout.search = { x = from, y = top, w = list.w, h = filters }
		if hasBlocks then
			-- Four beside each other are too narrow here.
			addBlocks(layout, list, 2, 93, 5)
		end
		fillCards(layout, list, 100, 80, 5)
		return layout
	end
	local tall = math.floor(height * 0.42)
	local sheet = { x = edge, y = height - edge - tall, w = across, h = tall }
	free.h = sheet.y - GAP - free.y
	-- A short screen whose bar takes three lines gives the line with the mech's numbers to the mech itself.
	if free.h < 150 then
		local up = chip.h + 4
		layout.chip = nil
		more.y -= up
		hint.y -= up
		free.y -= up
		free.h += up
	end
	if drawer == "Stats" then
		layout.stats = sheet
	else
		layout.paint = sheet
	end
	return layout
end

-- `isPainting` puts the paint panel in the part list's place, beside the mech instead of over it. `hasBlocks` is whether
-- the part list has body blocks in it, which come in four kinds. `onPad` is whether the player holds a controller.
-- `left` and `right` are how far Roblox's own buttons reach into the bar from each side.
function BuilderLayout.of(
	width: number,
	height: number,
	drawer: Drawer?,
	isPainting: boolean?,
	hasBlocks: boolean?,
	onPad: boolean?,
	left: number?,
	right: number?,
	onTouch: boolean?
): Layout
	local painting, blocks = isPainting == true, hasBlocks == true
	local fromLeft, fromRight = left or 0, right or 0
	if width >= 1000 and height >= 520 then
		return computer(width, height, drawer, painting, blocks, fromLeft, fromRight, onTouch == true, onPad == true)
	end
	local layout = if height > width
		then upright(width, height, drawer, painting, blocks, fromLeft, fromRight)
		else sideways(width, height, drawer, painting, blocks, fromLeft, fromRight)
	-- A controller can't tap the mech, so on a small screen too it builds through the crosshair.
	layout.look = onPad == true and drawer == nil
	return layout
end

-- The row for a tip of a new player's first visit. It takes the line of help's place: it hangs down from the same top
-- edge under the tools of a phone, and grows up from the same bottom edge anywhere else.
function BuilderLayout.tip(layout: Layout): Rect
	local hint = layout.hint
	local tall = if layout.look then 36 else 28
	if not layout.compact then
		return { x = hint.x, y = hint.y + hint.h - tall, w = hint.w, h = tall }
	end
	tall = math.min(tall, hint.h)
	return { x = hint.x, y = if layout.cards then hint.y + hint.h - tall else hint.y, w = hint.w, h = tall }
end

-- How far from the top the thanks for a purchase show, so they cover neither the bar nor the line of help.
function BuilderLayout.thanksTop(layout: Layout): number
	return layout.free.y + GAP
end

-- Where a list `view` high, scrolled to `current`, goes so that what is `size` high at `top` shows. It stays put if that
-- shows already, and else has it in the middle.
function BuilderLayout.scrollTo(current: number, view: number, top: number, size: number): number
	if top >= current and top + size <= current + view then
		return current
	end
	return math.max(top + (size - view) // 2, 0)
end

-- Whether the Power's number goes below its name on the bar, because the two don't fit side by side into `room`. `most`
-- is the most Power of the bracket, which the number always says too, and `letters` is how tall the letters are.
function BuilderLayout.stacksPower(room: number, most: number, letters: number): boolean
	local limit = UiText.number(most)
	local number = TextPx.number(`{limit} / {limit}`, letters)
	return TextPx.capitals("POWER", letters) + GAP + number > room
end

-- `centerX` and `centerY` are the point the camera looks at, measured from the same corner as `free`.
function BuilderLayout.frame(free: Rect, centerX: number, centerY: number, focal: number): Frame
	return {
		right = free.x + free.w / 2 - centerX,
		down = free.y + free.h / 2 - centerY,
		halfWidth = math.max(free.w / 2, 1),
		halfHeight = math.max(free.h / 2, 1),
		focal = focal,
	}
end

-- How far the camera has to be for a ball of this radius to fit in the free room. A ball looks stretched away from the
-- middle of the view, so the edge furthest from there decides.
function BuilderLayout.distance(radius: number, frame: Frame): number
	local function needed(half: number, shift: number): number
		local edge = half + math.abs(shift)
		return radius * math.sqrt(frame.focal * frame.focal + edge * edge) / half
	end
	return math.max(needed(frame.halfWidth, frame.right), needed(frame.halfHeight, frame.down))
end

return BuilderLayout
