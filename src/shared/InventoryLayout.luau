--!strict
-- Where the pieces of the parts window go below its heading, in pixels: the kinds in a column at the left, the cards
-- beside them, and the picked part in a panel at the right. On an upright phone that panel goes across the bottom.
local GridFit = require("./GridFit")

local InventoryLayout = {}

export type Rect = { x: number, y: number, w: number, h: number }
export type Layout = {
	-- Phones get smaller pieces.
	small: boolean,
	upright: boolean,
	kinds: Rect,
	-- The search box and the filters, over the cards.
	filters: Rect,
	cards: Rect,
	-- The most room the picked part may take. Missing while an upright phone has nothing picked.
	detail: Rect?,
	columns: number,
	card: { w: number, h: number },
	gap: number,
}

-- Windows lower or narrower than this get a phone's sizes.
local SHORT, NARROW = 450, 700
-- The sizes from the design: the edge, the kinds, the picked part, the gap between cards, and a card at its narrowest.
type Fit = { edge: number, kinds: number, detail: number, gap: number, wide: number, tall: number }
local BIG: Fit = { edge = 16, kinds = 168, detail = 300, gap = 10, wide = 140, tall = 134 }
local SMALL: Fit = { edge = 8, kinds = 108, detail = 220, gap = 5, wide = 104, tall = 74 }
-- Room for the scroll bar beside the cards.
InventoryLayout.BAR = 8
-- The share of an upright phone that the picked part takes. A short phone gives it `SHEET_LEAST` as long as two lines of
-- cards stay above it. `SHEET_BARE` holds the part with the most to show without its picture, and there one line and a
-- half of cards is enough.
local SHEET, SHEET_LEAST, SHEET_BARE = 0.46, 292, 254

-- The line of filters is this high. Where it is narrower than `NARROW_BAR`, as on an upright phone, it has two lines.
local LINE, SMALL_LINE, NARROW_BAR = 38, 36, 400

function InventoryLayout.of(width: number, height: number, hasPick: boolean): Layout
	local small = height < SHORT or width < NARROW
	local upright = width < NARROW and height > width
	local fit = if small then SMALL else BIG
	local tall = height - 2 * fit.edge
	local left = fit.edge + fit.kinds + fit.gap
	local detail: Rect? = nil
	local cards = { x = left, y = fit.edge, w = width - left - fit.edge, h = tall }
	if not upright then
		detail = { x = width - fit.edge - fit.detail, y = fit.edge, w = fit.detail, h = tall }
		cards.w -= fit.detail + fit.gap
	elseif hasPick then
		-- What is left of the height once the filters and this many lines of cards have theirs.
		local function beside(lines: number): number
			return tall - 2 * SMALL_LINE - 4 * fit.gap - math.floor(lines * fit.tall)
		end
		local sheet =
			math.max(math.floor(height * SHEET), math.min(SHEET_LEAST, beside(2)), math.min(SHEET_BARE, beside(1.5)))
		detail = { x = fit.edge, y = height - fit.edge - sheet, w = width - 2 * fit.edge, h = sheet }
		cards.h -= sheet + fit.gap
	end
	local column = cards.h
	local line = if small then SMALL_LINE else LINE
	local filters =
		{ x = cards.x, y = cards.y, w = cards.w, h = if cards.w < NARROW_BAR then 2 * line + fit.gap else line }
	cards.y += filters.h + fit.gap
	cards.h -= filters.h + fit.gap
	local room = cards.w - InventoryLayout.BAR
	local columns = GridFit.columns(room, fit.wide, fit.gap)
	return {
		small = small,
		upright = upright,
		kinds = { x = fit.edge, y = fit.edge, w = fit.kinds, h = column },
		filters = filters,
		cards = cards,
		detail = detail,
		columns = columns,
		card = { w = GridFit.cell(room, columns, fit.gap), h = fit.tall },
		gap = fit.gap,
	}
end

return InventoryLayout
