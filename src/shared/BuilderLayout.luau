--!strict
-- Where the builder's panels go for a screen size, in pixels. Big screens build the way Robocraft did: with every
-- panel put away, only a crosshair, the summary, the help and the quick slots show, and Q brings out every panel at
-- once. Phones show the tools and one drawer at a time, so the mech always stays in view.
local BuilderLayout = {}

export type Rect = { x: number, y: number, w: number, h: number }
-- `chip` is the one-line summary that phones show instead of the stats panel. `inventory`, `stats` and `hotbar`
-- are missing while hidden. `free` is the room no panel takes, where the mech goes.
-- `toolRows` is how many lines the tool buttons take, so each stays wide enough to press.
-- `look` is a big screen with its panels put away: the tools hide too, and the mouse steers the camera.
export type Layout = {
	compact: boolean,
	look: boolean,
	toolbar: Rect,
	toolRows: number,
	chip: Rect?,
	hint: Rect,
	inventory: Rect?,
	stats: Rect?,
	hotbar: Rect?,
	slot: number,
	columns: number,
	free: Rect,
}
-- The free room as the camera sees it, in pixels. `right` and `down` are how far its middle is from the point the camera
-- looks at. `focal` is how many pixels something looks wide for each stud of width, from one stud away.
export type Frame = { right: number, down: number, halfWidth: number, halfHeight: number, focal: number }
export type Drawer = "Parts" | "Stats"

local GAP = 8
-- The line of help on a phone, which often takes two lines there.
local HINT = 44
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

-- `drawer` is the drawer a phone has open. On a big screen any drawer brings out every panel, and none puts them away.
function BuilderLayout.of(width: number, height: number, drawer: Drawer?): Layout
	-- The match timer keeps its line at the top of the screen, in the middle.
	local under = math.ceil(height * 0.02)
	if width >= 1000 and height >= 520 then
		local bar, timer = 44, under + 40
		local inventory = { x = GAP, y = GAP, w = SIDE, h = height - 2 * GAP }
		local stats = { x = width - GAP - SIDE, y = GAP, w = SIDE, h = height - 2 * GAP }
		local left, room = SIDE + 2 * GAP, width - 2 * SIDE - 4 * GAP
		local slot = math.min(56, (room - (SLOTS - 1) * 4) // SLOTS)
		local barWidth = SLOTS * slot + (SLOTS - 1) * 4
		local rows = rowsFor(room, BuilderLayout.TOOLS)
		-- On a very wide screen the buttons stay together instead of stretching.
		local toolWidth = math.min(room, BuilderLayout.TOOLS * 96)
		local top, bottom = timer + rows * bar + GAP, height - GAP - slot - 32
		local toolbar = { x = left + (room - toolWidth) // 2, y = timer, w = toolWidth, h = rows * bar }
		local hotbar = { x = left + (room - barWidth) // 2, y = height - GAP - slot, w = barWidth, h = slot }
		if not drawer then
			-- The summary takes the tools' place, and the mech gets the whole width.
			local chip = { x = toolbar.x, y = timer, w = toolbar.w, h = 32 }
			local below = chip.y + chip.h + GAP
			return {
				compact = false,
				look = true,
				toolbar = toolbar,
				toolRows = rows,
				chip = chip,
				hint = { x = GAP, y = bottom, w = width - 2 * GAP, h = 24 },
				hotbar = hotbar,
				slot = slot,
				columns = columnsFor(SIDE),
				free = { x = GAP, y = below, w = width - 2 * GAP, h = bottom - GAP - below },
			}
		end
		return {
			compact = false,
			look = false,
			toolbar = toolbar,
			toolRows = rows,
			hint = { x = left, y = bottom, w = room, h = 24 },
			inventory = inventory,
			stats = stats,
			hotbar = hotbar,
			slot = slot,
			columns = columnsFor(SIDE),
			free = { x = left, y = top, w = room, h = bottom - GAP - top },
		}
	end

	-- Phones: the tools and the summary, then the mech below them. On its side a phone is short, so the two share a
	-- line there.
	local bar, timer = 38, under + 28
	local upright = height > width
	local tools = if upright then width - 2 * GAP else math.floor((width - 3 * GAP) * 0.6)
	local rows = rowsFor(tools, BuilderLayout.TOOLS + 1)
	local chip: Rect = if upright
		then { x = GAP, y = timer + rows * bar + GAP, w = width - 2 * GAP, h = bar }
		else { x = tools + 2 * GAP, y = timer, w = width - tools - 3 * GAP, h = rows * bar }
	local top = chip.y + chip.h + GAP
	local layout: Layout = {
		compact = true,
		look = false,
		toolbar = { x = GAP, y = timer, w = tools, h = rows * bar },
		toolRows = rows,
		chip = chip,
		hint = { x = GAP, y = top, w = width - 2 * GAP, h = HINT },
		slot = 0,
		columns = 1,
		free = { x = GAP, y = top + HINT, w = width - 2 * GAP, h = height - GAP - top - HINT },
	}
	if not drawer then
		return layout
	end
	local sheet: Rect
	if upright then
		-- A sheet across the bottom.
		local tall = math.floor(height * 0.42)
		sheet = { x = GAP, y = height - GAP - tall, w = width - 2 * GAP, h = tall }
		layout.free.h = sheet.y - GAP - layout.free.y
	else
		-- A sheet down the left.
		local wide = math.floor(width * 0.42)
		sheet = { x = GAP, y = top, w = wide, h = height - top - GAP }
		local left = wide + 2 * GAP
		layout.hint = { x = left, y = top, w = width - left - GAP, h = HINT }
		layout.free.x, layout.free.w = left, layout.hint.w
	end
	if drawer == "Parts" then
		layout.inventory = sheet
	else
		layout.stats = sheet
	end
	layout.columns = columnsFor(sheet.w)
	return layout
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
