--!strict
-- Where the builder's panels go for a screen size, in pixels. Big screens show everything at once. Phones show the
-- tools and one drawer at a time, so the mech always stays in view.
local BuilderLayout = {}

export type Rect = { x: number, y: number, w: number, h: number }
-- `chip` is the one-line summary that phones show instead of the stats panel. `inventory`, `stats` and `hotbar`
-- are missing while hidden. `shiftX` and `shiftY` say where the middle of the free area is, as a share of the screen
-- away from its middle: right and up are positive.
-- `toolRows` is how many lines the tool buttons take, so each stays wide enough to press.
export type Layout = {
	compact: boolean,
	toolbar: Rect,
	toolRows: number,
	chip: Rect?,
	hint: Rect,
	inventory: Rect?,
	stats: Rect?,
	hotbar: Rect?,
	slot: number,
	columns: number,
	shiftX: number,
	shiftY: number,
}
export type Drawer = "Parts" | "Stats"

local GAP = 8
local SIDE = 248
local SLOTS = 9
-- The narrowest a part card may be.
local CARD = 112
-- How many tool buttons there are. Phones have one more, which opens the parts.
BuilderLayout.TOOLS = 11
-- The narrowest a tool button may be before they go on two lines.
local TOOL = 62

local function columnsFor(width: number): number
	return math.max(1, (width - 2 * GAP) // CARD)
end

local function rowsFor(width: number, tools: number): number
	return if width / tools >= TOOL then 1 else 2
end

-- `drawer` is the drawer a phone has open. Big screens ignore it.
function BuilderLayout.of(width: number, height: number, drawer: Drawer?): Layout
	-- The match timer keeps its line at the top of the screen, in the middle.
	local timer = math.ceil(height * 0.02) + 28
	if width >= 1000 and height >= 520 then
		local bar = 44
		local inventory = { x = GAP, y = GAP, w = SIDE, h = height - 2 * GAP }
		local stats = { x = width - GAP - SIDE, y = GAP, w = SIDE, h = height - 2 * GAP }
		local left, room = SIDE + 2 * GAP, width - 2 * SIDE - 4 * GAP
		local slot = math.min(56, (room - (SLOTS - 1) * 4) // SLOTS)
		local barWidth = SLOTS * slot + (SLOTS - 1) * 4
		local rows = rowsFor(room, BuilderLayout.TOOLS)
		-- On a very wide screen the buttons stay together instead of stretching.
		local toolWidth = math.min(room, BuilderLayout.TOOLS * 96)
		return {
			compact = false,
			toolbar = { x = left + (room - toolWidth) // 2, y = timer, w = toolWidth, h = rows * bar },
			toolRows = rows,
			hint = { x = left, y = height - GAP - slot - 32, w = room, h = 24 },
			inventory = inventory,
			stats = stats,
			hotbar = { x = left + (room - barWidth) // 2, y = height - GAP - slot, w = barWidth, h = slot },
			slot = slot,
			columns = columnsFor(SIDE),
			shiftX = 0,
			shiftY = 0,
		}
	end

	-- Phones: the tools and the summary, then the mech below them. On its side a phone is short, so the two share a
	-- line there.
	local bar = 38
	local upright = height > width
	local tools = if upright then width - 2 * GAP else math.floor((width - 3 * GAP) * 0.6)
	local rows = rowsFor(tools, BuilderLayout.TOOLS + 1)
	local chip: Rect = if upright
		then { x = GAP, y = timer + rows * bar + GAP, w = width - 2 * GAP, h = bar }
		else { x = tools + 2 * GAP, y = timer, w = width - tools - 3 * GAP, h = rows * bar }
	local top = chip.y + chip.h + GAP
	local layout: Layout = {
		compact = true,
		toolbar = { x = GAP, y = timer, w = tools, h = rows * bar },
		toolRows = rows,
		chip = chip,
		hint = { x = GAP, y = top, w = width - 2 * GAP, h = 24 },
		slot = 0,
		columns = 1,
		shiftX = 0,
		shiftY = -top / height / 2,
	}
	if not drawer then
		return layout
	end
	local sheet: Rect
	if upright then
		-- A sheet across the bottom.
		local tall = math.floor(height * 0.42)
		sheet = { x = GAP, y = height - GAP - tall, w = width - 2 * GAP, h = tall }
		layout.shiftY = 0.5 - (top + sheet.y) / 2 / height
	else
		-- A sheet down the left.
		local wide = math.floor(width * 0.42)
		sheet = { x = GAP, y = top, w = wide, h = height - top - GAP }
		local free = wide + 2 * GAP
		layout.hint = { x = free, y = top, w = width - free - GAP, h = 24 }
		layout.shiftX = (free + width) / 2 / width - 0.5
	end
	if drawer == "Parts" then
		layout.inventory = sheet
	else
		layout.stats = sheet
	end
	layout.columns = columnsFor(sheet.w)
	return layout
end

return BuilderLayout
