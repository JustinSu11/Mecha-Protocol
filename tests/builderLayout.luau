--!strict
local BuilderLayout = require("../src/shared/BuilderLayout")
local GridFit = require("../src/shared/GridFit")

type Rect = BuilderLayout.Rect

local function overlap(a: Rect, b: Rect): boolean
	return a.x < b.x + b.w and b.x < a.x + a.w and a.y < b.y + b.h and b.y < a.y + a.h
end

-- A Galaxy A06 both ways, an iPhone on its side, a tablet and two monitors.
local screens = {
	{ 359, 718 },
	{ 705, 338 },
	{ 750, 381 },
	{ 1024, 768 },
	{ 1280, 720 },
	{ 1920, 1080 },
	{ 1000, 520 },
	{ 768, 1024 },
}
-- What can be open: nothing, the parts, the paint in their place, and the numbers.
type Open = { name: string, drawer: BuilderLayout.Drawer?, isPainting: boolean, hasBlocks: boolean? }
local opens: { Open } = {
	{ name = "nothing", isPainting = false },
	{ name = "parts", drawer = "Parts", isPainting = false },
	{ name = "parts and blocks", drawer = "Parts", isPainting = false, hasBlocks = true },
	{ name = "paint", drawer = "Parts", isPainting = true },
	{ name = "numbers", drawer = "Stats", isPainting = false },
}
for _, screen in screens do
	local width, height = screen[1], screen[2]
	for _, open in opens do
		local layout = BuilderLayout.of(width, height, open.drawer, open.isPainting, open.hasBlocks)
		local name = `{width} x {height} with {open.name} open`
		local isList = open.drawer == "Parts" and not open.isPainting
		local panels: { [string]: Rect } = {}
		for at, rect in
			{
				bar = layout.bar,
				more = layout.more or false,
				kinds = layout.kinds or false,
				search = layout.search or false,
				blocks = layout.blocks or false,
				cards = layout.cards or false,
				detail = layout.detail or false,
				paint = layout.paint or false,
				stats = layout.stats or false,
				mech = layout.mech or false,
				chip = layout.chip or false,
				help = layout.help or false,
				hint = layout.hint,
				tag = layout.tag or false,
				hotbar = layout.hotbar or false,
			} :: { [string]: Rect | false }
		do
			if rect then
				panels[at] = rect
			end
		end
		local onBar: { [string]: Rect } =
			{ tools = layout.tools, power = layout.power, clock = layout.clock, ends = layout.ends }
		if layout.title then
			onBar.title = layout.title
		end
		for _, group in { panels, onBar } do
			for at, rect in group do
				assert(rect.x >= 0 and rect.y >= 0 and rect.w > 0 and rect.h > 0, `{name}: {at} has no room`)
				assert(rect.x + rect.w <= width and rect.y + rect.h <= height, `{name}: {at} leaves the screen`)
				for other, second in group do
					assert(at == other or not overlap(rect, second), `{name}: {at} and {other} overlap`)
				end
			end
		end
		for at, rect in onBar do
			assert(rect.y + rect.h <= layout.bar.h, `{name}: {at} hangs out of the bar`)
		end

		-- Every button stays wide and tall enough to press, and the clock and the Power stay readable.
		local gap = BuilderLayout.BUTTON_GAP
		assert(GridFit.cell(layout.tools.w, BuilderLayout.TOOLS, gap) >= 52, `{name}: the tools are too narrow`)
		assert(GridFit.cell(layout.ends.w, 3, gap) >= 52, `{name}: TEST, EXIT and SAVE are too narrow`)
		assert(layout.tools.h >= 34 and layout.ends.h >= 34, `{name}: the bar's buttons are too short`)
		assert(layout.power.w >= 100 and layout.clock.w >= 90, `{name}: the Power or the clock is too narrow`)
		local more = layout.more
		if more then
			local rows = math.ceil(BuilderLayout.MORE / layout.moreColumns)
			assert(GridFit.cell(more.w, layout.moreColumns, gap) >= 52, `{name}: the other tools are too narrow`)
			assert(GridFit.cell(more.h, rows, gap) >= 33, `{name}: the other tools are too short`)
		end

		-- The mech goes in the free room, which only the part list may cover.
		local free = layout.free
		assert(free.w >= 250 and free.h >= 150, `{name}: the mech has no room`)
		assert(free.x >= 0 and free.x + free.w <= width and free.y + free.h <= height, `{name}: the room is off screen`)
		if not isList then
			for at, rect in panels do
				assert(not overlap(rect, free), `{name}: {at} covers the mech`)
			end
			-- The list of missing parts hangs in the corner of this room, right beside the mech's numbers.
			local mech = layout.mech
			assert(
				layout.compact or not mech or mech.y == free.y,
				`{name}: the missing parts don't line up with the mech's card`
			)
		end

		-- A new player's tip has room for a line of text and covers nothing, only the line of help, whose place it takes.
		-- There are no tips for painting.
		local tip = BuilderLayout.tip(layout)
		if not open.isPainting then
			assert(tip.h >= 22 and tip.w >= 300, `{name}: the tip has no room`)
			for at, rect in panels do
				assert(at == "hint" or not overlap(tip, rect), `{name}: the tip covers {at}`)
			end
		end

		-- The thanks for a purchase show for a moment, 40 pixels tall. The help under the bar stays readable.
		local thanks = { x = width / 2 - 150, y = BuilderLayout.thanksTop(layout), w = 300, h = 40 }
		assert(thanks.y + thanks.h <= height / 2, `{name}: the thanks are not at the top`)
		assert(not overlap(thanks, layout.bar), `{name}: the thanks cover the bar`)
		assert(not overlap(thanks, layout.hint), `{name}: the thanks cover the line of help`)

		-- Every edge of a ball in the middle of the mech's room stays inside it. The numbers for the phone are from a
		-- Galaxy A06 in Studio, where the camera looks at a point above the middle of the panels.
		local centerX, centerY, focal = width / 2, height / 2 - 29, (height + 58) / 2 / math.tan(math.rad(35))
		if width == 359 then
			centerX, centerY, focal = 179.5, 294.5, 570.54
		elseif width == 705 then
			centerX, centerY, focal = 352.5, 121.5, 256.35
		end
		local frame = BuilderLayout.frame(free, centerX, centerY, focal)
		local radius = 50
		local distance = BuilderLayout.distance(radius, frame)
		-- From where all of a mech of 33 cubes each way fits, the camera is still inside the gray bay around the stage. Its
		-- walls are half of BAY in BuilderStage.luau from the middle of the grid. The middle of a mech that is built to one
		-- side is half its length from there.
		local wall = if width < 1000 or height < 520 or height > width then 4096 else 1024
		local corner = 330 * math.sqrt(3) / 2
		local aside = math.sqrt(1 + (frame.right ^ 2 + frame.down ^ 2) / focal ^ 2)
		assert(distance / radius * corner * aside + 165 < wall, `{name}: the camera would leave the build bay`)
		local middleX, middleY = frame.right * distance / focal, frame.down * distance / focal
		local left, right, top, bottom = math.huge, -math.huge, math.huge, -math.huge
		for around = 0, 355, 5 do
			for up = -90, 90, 5 do
				local a, b = math.rad(around), math.rad(up)
				local depth = distance + radius * math.cos(b) * math.sin(a)
				local x = centerX + focal * (middleX + radius * math.cos(b) * math.cos(a)) / depth
				local y = centerY + focal * (middleY + radius * math.sin(b)) / depth
				left, right, top, bottom = math.min(left, x), math.max(right, x), math.min(top, y), math.max(bottom, y)
			end
		end
		assert(left > free.x - 0.1 and right < free.x + free.w + 0.1, `{name}: the mech is too wide`)
		assert(top > free.y - 0.1 and bottom < free.y + free.h + 0.1, `{name}: the mech is too tall`)
		-- It also fills the room one way, so it isn't smaller than it has to be.
		assert(right - left > free.w * 0.75 or bottom - top > free.h * 0.75, `{name}: the mech could be bigger`)

		assert(layout.look == (not layout.compact and open.drawer == nil), `{name}: only a computer has the crosshair`)
		if layout.look then
			-- The crosshair in the middle of the screen is never under a panel, and the mech stands around it.
			local middle = { x = width / 2 - 20, y = height / 2 - 20, w = 40, h = 40 }
			for at, rect in panels do
				assert(not overlap(rect, middle), `{name}: {at} covers the crosshair`)
			end
			assert(free.x + free.w / 2 == width / 2, `{name}: the mech is in the middle`)
			assert(layout.mech and layout.help and layout.tag, `{name}: the numbers, the keys and the part's name show`)
		end
		assert((layout.cards ~= nil) == isList and (layout.kinds ~= nil) == isList, `{name}: the part list`)
		assert((layout.paint ~= nil) == (open.name == "paint"), `{name}: the paint panel`)
		assert((layout.stats ~= nil) == (open.name == "numbers"), `{name}: all the numbers`)
		local cards = layout.cards
		if cards then
			local card = layout.card
			local used = layout.columns * card.w + (layout.columns - 1) * layout.gap + BuilderLayout.BAR
			assert(used <= cards.w and card.w >= 100, `{name}: the cards don't fit`)
			assert(cards.h >= 2 * card.h, `{name}: less than two lines of cards show`)
			assert(layout.detail, `{name}: a picked part needs its panel`)
		end
		-- The four kinds of block are in the list only where the blocks are, and big enough to tap.
		local blocks = layout.blocks
		assert((blocks ~= nil) == (open.hasBlocks == true), `{name}: the kinds of block`)
		if blocks then
			local rows = math.ceil(BuilderLayout.BLOCKS / layout.blockColumns)
			assert(GridFit.cell(blocks.w, layout.blockColumns, gap) >= 88, `{name}: the kinds of block are too narrow`)
			assert(GridFit.cell(blocks.h, rows, gap) >= 34, `{name}: the kinds of block are too short`)
		end
		local hotbar = layout.hotbar
		local isPhonePaint = layout.compact and open.name == "paint"
		assert((hotbar ~= nil) == (width > height and not isPhonePaint), `{name}: the quick slots`)
		-- The frame in docs/screens/robocraft/paint-effects.jpg shows three rows of colors on a phone without scrolling: 8 above
		-- the areas, 74 for them, 6 and 124 for the colors, and 52 for the buttons below.
		assert(not layout.paint or layout.paint.h >= 8 + 74 + 6 + 124 + 52, `{name}: the colors are out of sight`)
		if hotbar then
			assert(layout.slot >= 40, `{name}: the quick slots are too small to tap`)
			assert(hotbar.w == 9 * layout.slot + 8 * BuilderLayout.SLOT_GAP)
		end
		local sheet = layout.paint or layout.stats
		if sheet and layout.compact then
			assert(sheet.w * sheet.h <= width * height * 0.45, `{name}: the sheet hides too much of the mech`)
			assert(sheet.w >= 240 and sheet.h >= 190, `{name}: the sheet is too small to use`)
		end
	end
end
-- The bar is in the strip at the very top of the screen, where Roblox has its buttons at the left. Nothing on the bar
-- goes under them or over each other, on PC, tablet and phones.
for _, screen in
	{
		{ 1280, 720 },
		{ 1920, 1080 },
		{ 844, 390 },
		{ 800, 360 },
		{ 750, 390 },
		{ 402, 874 },
		{ 360, 800 },
		{ 820, 1180 },
	}
do
	local width, height = screen[1], screen[2]
	local taken = 120
	local layout = BuilderLayout.of(width, height, "Parts", false, false, false, taken, 0)
	local name = `{width} x {height} beside Roblox's buttons`
	local pieces: { [string]: Rect } =
		{ tools = layout.tools, power = layout.power, clock = layout.clock, ends = layout.ends }
	if layout.title then
		pieces.title = layout.title
	end
	for at, rect in pieces do
		assert(rect.x >= 0 and rect.x + rect.w <= width and rect.y + rect.h <= layout.bar.h, `{name}: {at} hangs out`)
		-- Roblox's buttons are in the first 58 pixels.
		assert(rect.x >= taken or rect.y >= 44, `{name}: {at} is under Roblox's buttons`)
		for other, second in pieces do
			assert(at == other or not overlap(rect, second), `{name}: {at} and {other} overlap`)
		end
	end
	assert(GridFit.cell(layout.tools.w, BuilderLayout.TOOLS, BuilderLayout.BUTTON_GAP) >= 52, `{name}: narrow tools`)
	assert(layout.power.w >= 100 and layout.clock.w >= 80, `{name}: the Power or the clock is too narrow`)
end

-- A tablet is as large as a computer, but it has no keys. So it has the tools as buttons, large enough for a thumb, and
-- no crosshair, whatever is open.
for _, screen in { { 1024, 768 }, { 1180, 820 } } do
	local width, height = screen[1], screen[2]
	for _, open in opens do
		local layout =
			BuilderLayout.of(width, height, open.drawer, open.isPainting, open.hasBlocks, false, 120, 0, true)
		local name = `a {width} x {height} tablet with {open.name} open`
		assert(not layout.look and not layout.help, `{name}: it shows keys or a crosshair`)
		local more = layout.more
		assert(more, `{name}: no buttons to take a part off or turn it`)
		local rows = math.ceil(BuilderLayout.MORE / layout.moreColumns)
		assert(GridFit.cell(more.h, rows, BuilderLayout.BUTTON_GAP) >= 44, `{name}: too short for a thumb`)
		for _, rect in
			{ layout.kinds or layout.bar, layout.paint or layout.bar, layout.hotbar or layout.bar, layout.hint }
		do
			assert(not overlap(more, rect), `{name}: something covers the tools`)
		end
	end
end

-- The frame in docs/screens/robocraft/builder-parts.jpg: five cards of about 159 by 134 on a PC, and five on a phone.
local pc = BuilderLayout.of(1280, 720, "Parts")
assert(pc.columns == 5 and math.abs(pc.card.w - 159) <= 4 and pc.card.h == 134, "the PC frame has five cards a line")
assert(BuilderLayout.of(844, 390, "Parts").columns == 5, "the phone frame has five cards a line")
assert(BuilderLayout.of(359, 718).compact and BuilderLayout.of(705, 338).compact)
assert(not BuilderLayout.of(1280, 720).compact)
-- The Power always says the most too. In Studio on 2026-12-24 a Galaxy A06 on its side, 715 wide with Roblox's buttons in
-- the first 174, only said "460". "POWER" is 32 pixels wide there and "2,500 / 2,500" 67, so with less room than both
-- need, the number goes below the name. Beside it, the two never touch.
local small = BuilderLayout.of(715, 322, "Parts", false, true, false, 174, 8, true)
assert(small.power.w >= 67, "the number doesn't even fit on a line of its own")
assert(BuilderLayout.stacksPower(32 + 4 + 66, 2500, 34 / 3), "the Power and its most touch")
assert(not BuilderLayout.stacksPower(pc.power.w, 2500, 13), "a PC puts the Power on two lines for nothing")
assert(not BuilderLayout.stacksPower(110, 2500, 34 / 3), "the number goes below the name though both fit")
-- FIGHT stands on the bar where the clock was. Queued, it says "0:12 CANCEL", which is 78 pixels wide with a phone's
-- letters. On the same Galaxy A06 it only got 47, because TEST is on the bar too. So it goes below the bar there, above
-- the mech's numbers, and the Power keeps its room. The screens go from the smallest phones to an iPhone 15.
for _, screen in { { 640, 360 }, { 667, 375 }, { 715, 322 }, { 734, 372 }, { 800, 360 }, { 852, 393 } } do
	for _, drawer in { "None", "Parts", "Stats" } do
		local width, height = screen[1], screen[2]
		local layout = BuilderLayout.of(
			width,
			height,
			if drawer == "None" then nil else drawer :: any,
			false,
			true,
			false,
			174,
			8,
			true
		)
		local name = `{width} x {height} with {drawer}`
		assert(layout.clock.w >= 78 + 2 * 6, `{name}: FIGHT is only {layout.clock.w} wide`)
		assert(layout.power.w >= 67, `{name}: the Power is only {layout.power.w} wide`)
		assert((layout.tools.w - 3 * 4) / 4 >= 44, `{name}: a finger misses the tools`)
		for what, rect in
			{
				power = layout.power,
				ends = layout.ends,
				mech = layout.mech or layout.bar,
				stats = layout.stats or layout.bar,
				detail = layout.detail or layout.bar,
				cards = layout.cards or layout.bar,
				hint = layout.hint,
				free = layout.free,
			}
		do
			assert(rect == layout.bar or not overlap(layout.clock, rect), `{name}: FIGHT covers the {what}`)
		end
		assert(layout.clock.x + layout.clock.w <= width - 8, `{name}: FIGHT runs off the screen`)
	end
end
print("ok: the builder fits phones, tablets and monitors without covering the mech")
