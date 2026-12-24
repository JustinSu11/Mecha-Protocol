--!strict
-- Where the builder's pieces go for a screen size, in pixels, as in the two Builder frames in docs/screens. A bar across
-- the top is always there. While building, the mech has the middle, its numbers sit at the right and the quick slots at
-- the bottom. The part list opens over the middle: the kinds at the left, the cards, and the picked part at the right.
local GridFit = require("./GridFit")

local BuilderLayout = {}

export type Rect = { x: number, y: number, w: number, h: number }
-- The pieces that are missing are hidden. `free` is the room for the mech, which the part list may cover.
export type Layout = {
	-- Phones get smaller pieces.
	compact: boolean,
	-- A computer or a controller with nothing open: the mouse or a stick steers the camera and a crosshair shows.
	look: boolean,
	-- The bar, and what is on it: the screen's name, four tools, the Power, the match clock, and EXIT and SAVE.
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
-- The most the Power and the clock take on the bar.
local POWER, CLOCK = 230, 190

-- The Power goes left of the clock, and the clock left of EXIT.
local function middle(from: number, to: number, y: number, h: number): (Rect, Rect)
	local room = to - from
	local clock = math.min(CLOCK, math.floor(room * 0.42))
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

local function computer(width: number, height: number, drawer: Drawer?, isPainting: boolean, hasBlocks: boolean): Layout
	local edge, bar, side, numbers = 16, 52, 168, 220
	local top = bar + 14
	-- The quick slots fit between the two columns.
	local slots = BuilderLayout.SLOTS
	local slot = math.min(56, (width - 2 * (edge + numbers + GAP) - (slots - 1) * BuilderLayout.SLOT_GAP) // slots)
	local hotbar = hotbarAt(width, height, edge, slot)
	local tag = { x = 0, y = hotbar.y - 38, w = 0, h = 30 }
	local toolsAt, toolsWidth, endsWidth = 92, 4 * 98 + 12, 132
	local endsAt = width - edge - endsWidth
	local power, clock = middle(toolsAt + toolsWidth + GAP, endsAt - GAP, 8, 34)
	local free = { x = edge + numbers + GAP, y = bar + GAP, w = 0, h = 0 }
	free.w = width - 2 * free.x
	free.h = tag.y - 32 - free.y
	tag.x, tag.w = free.x, free.w
	local layout: Layout = {
		compact = false,
		look = drawer == nil,
		bar = { x = 0, y = 0, w = width, h = bar },
		title = { x = edge, y = 0, w = toolsAt - edge, h = bar },
		tools = { x = toolsAt, y = 8, w = toolsWidth, h = 34 },
		power = power,
		clock = clock,
		ends = { x = endsAt, y = 8, w = endsWidth, h = 34 },
		blockColumns = BuilderLayout.BLOCKS,
		moreColumns = 2,
		columns = 2,
		card = { w = 0, h = 0 },
		gap = 0,
		mech = { x = width - edge - numbers, y = top, w = numbers, h = 152 },
		hint = { x = free.x, y = tag.y - 28, w = free.w, h = 24 },
		tag = tag,
		hotbar = hotbar,
		slot = slot,
		free = free,
	}
	if not drawer then
		layout.help = { x = edge, y = height - edge - 164, w = 190, h = 164 }
		return layout
	end
	local more = { x = edge, y = height - edge - 110, w = side, h = 110 }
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
		local left, right = edge + side + 10, width - edge - numbers
		local across, bottom = right - 16 - left, hotbar.y - 32
		layout.search = { x = left, y = top, w = across, h = 34 }
		local below = top + 34 + GAP
		local list = { x = left, y = below, w = across, h = bottom - below }
		if hasBlocks then
			addBlocks(layout, list, BuilderLayout.BLOCKS, 68, GAP)
		end
		-- A low window gets shorter cards, so two lines still show.
		fillCards(layout, list, 140, math.min(134, (list.h - 10) // 2), 10)
		layout.detail = { x = right, y = top, w = numbers, h = height - edge - 152 - GAP - top }
		-- The numbers go below the picked part.
		layout.mech = { x = right, y = height - edge - 152, w = numbers, h = 152 }
		layout.tag = nil
		layout.hint = { x = left, y = hotbar.y - 28, w = across, h = 24 }
	end
	if layout.tag then
		tag.x, tag.w = free.x, free.w
		layout.hint.x, layout.hint.w = free.x, free.w
	end
	return layout
end

-- A phone on its side, or a small window.
local function sideways(width: number, height: number, drawer: Drawer?, isPainting: boolean, hasBlocks: boolean): Layout
	local edge, bar, side, numbers, moreWidth = 8, 42, 108, 160, 84
	local top = bar + GAP
	local hotbar = hotbarAt(width, height, edge, 44)
	local toolsAt, toolsWidth, endsWidth = 56, 4 * 58 + 12, 112
	local endsAt = width - edge - endsWidth
	local power, clock = middle(toolsAt + toolsWidth + GAP, endsAt - GAP, 4, 34)
	local free = { x = edge + moreWidth + GAP, y = top + 38, w = 0, h = 0 }
	free.w = width - edge - numbers - GAP - free.x
	local tag = { x = free.x, y = hotbar.y - 28, w = free.w, h = 24 }
	free.h = tag.y - 4 - free.y
	local layout: Layout = {
		compact = true,
		look = false,
		bar = { x = 0, y = 0, w = width, h = bar },
		title = { x = edge, y = 0, w = toolsAt - edge, h = bar },
		tools = { x = toolsAt, y = 4, w = toolsWidth, h = 34 },
		power = power,
		clock = clock,
		ends = { x = endsAt, y = 4, w = endsWidth, h = 34 },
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
		local left, right = edge + side + 6, width - edge - numbers
		local list = { x = left, y = top, w = right - GAP - left, h = deep }
		-- The search box needs room to spare for two lines of cards.
		if deep >= (if hasBlocks then 260 else 240) then
			layout.search = { x = left, y = top, w = list.w, h = 28 }
			list.y += 33
			list.h -= 33
		end
		if hasBlocks then
			addBlocks(layout, list, BuilderLayout.BLOCKS, 42, 5)
		end
		fillCards(layout, list, 100, 74, 5)
		layout.detail = { x = right, y = top, w = numbers, h = deep }
		layout.tag = nil
		-- Warnings go beside the quick slots' place, over the bottom of the cards, so they still show.
		layout.hint = { x = left, y = hotbar.y - GAP - 22, w = list.w, h = 22 }
		list.h -= 26
		return layout
	end
	layout.more = { x = edge, y = top, w = moreWidth, h = math.min(deep, 5 * 40 + 16) }
	layout.mech = { x = width - edge - numbers, y = top, w = numbers, h = 112 }
	if drawer == "Stats" then
		layout.mech = nil
		layout.stats = { x = width - edge - 250, y = top, w = 250, h = deep }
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

-- An upright phone or tablet: the bar has two lines, and what is open is a sheet at the bottom.
local function upright(width: number, height: number, drawer: Drawer?, isPainting: boolean, hasBlocks: boolean): Layout
	local edge, line = 8, 38
	local bar = 2 * line + 10
	local across = width - 2 * edge
	local button = (across - 5 * BuilderLayout.BUTTON_GAP) // 6
	local toolsWidth = 4 * button + 3 * BuilderLayout.BUTTON_GAP
	local endsWidth = 2 * button + BuilderLayout.BUTTON_GAP
	local power, clock = middle(edge, width - edge, line + 8, line - 4)
	local top = bar + GAP
	local chip = { x = edge, y = top, w = across, h = 32 }
	local more = { x = edge, y = chip.y + chip.h + 4, w = across, h = line }
	local hint = { x = edge, y = more.y + more.h + 4, w = across, h = 44 }
	local free = { x = edge, y = hint.y + hint.h, w = across, h = 0 }
	free.h = height - edge - 32 - free.y
	local layout: Layout = {
		compact = true,
		look = false,
		bar = { x = 0, y = 0, w = width, h = bar },
		tools = { x = edge, y = 4, w = toolsWidth, h = line },
		power = power,
		clock = clock,
		ends = { x = width - edge - endsWidth, y = 4, w = endsWidth, h = line },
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
		local detail = { x = edge, y = layout.hint.y - GAP - 190, w = across, h = 190 }
		layout.detail = detail
		local deep = detail.y - GAP - top
		layout.kinds = { x = edge, y = top, w = 100, h = deep }
		local left = edge + 106
		local list = { x = left, y = top + 37, w = width - edge - left, h = deep - 37 }
		layout.search = { x = left, y = top, w = list.w, h = 32 }
		if hasBlocks then
			-- Four beside each other are too narrow here.
			addBlocks(layout, list, 2, 80, 5)
		end
		fillCards(layout, list, 100, 80, 5)
		return layout
	end
	local tall = math.floor(height * 0.42)
	local sheet = { x = edge, y = height - edge - tall, w = across, h = tall }
	free.h = sheet.y - GAP - free.y
	if drawer == "Stats" then
		layout.stats = sheet
	else
		layout.paint = sheet
	end
	return layout
end

-- `isPainting` puts the paint panel in the part list's place, beside the mech instead of over it. `hasBlocks` is whether
-- the part list has body blocks in it, which come in four kinds. `onPad` is whether the player holds a controller.
function BuilderLayout.of(
	width: number,
	height: number,
	drawer: Drawer?,
	isPainting: boolean?,
	hasBlocks: boolean?,
	onPad: boolean?
): Layout
	local painting, blocks = isPainting == true, hasBlocks == true
	if width >= 1000 and height >= 520 then
		return computer(width, height, drawer, painting, blocks)
	end
	local layout = if height > width
		then upright(width, height, drawer, painting, blocks)
		else sideways(width, height, drawer, painting, blocks)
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
