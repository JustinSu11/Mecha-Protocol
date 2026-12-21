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
local drawers: { BuilderLayout.Drawer | false } = { false, "Parts", "Stats" }
for _, screen in screens do
	local width, height = screen[1], screen[2]
	for _, drawer in drawers do
		local layout = BuilderLayout.of(width, height, drawer or nil)
		local name = `{width} x {height} with {drawer or "no"} drawer`
		-- With the panels put away on a big screen, the tools hide too.
		local shown: { Rect } = { layout.hint }
		if not layout.look then
			table.insert(shown, layout.toolbar)
		end
		for _, rect in { layout.chip, layout.inventory, layout.stats, layout.hotbar } do
			table.insert(shown, rect)
		end
		for at, rect in shown do
			assert(rect.x >= 0 and rect.y >= 0 and rect.w > 0 and rect.h > 0, `{name}: a panel has no room`)
			assert(rect.x + rect.w <= width and rect.y + rect.h <= height, `{name}: a panel leaves the screen`)
			for other = at + 1, #shown do
				assert(not overlap(rect, shown[other]), `{name}: panels {at} and {other} overlap`)
			end
		end
		assert(layout.columns >= 1, `{name}: the part list needs a column`)
		-- Every tool button stays wide and tall enough to press.
		local tools = BuilderLayout.TOOLS + (if layout.compact then 1 else 0)
		local perRow = math.ceil(tools / layout.toolRows)
		assert(GridFit.cell(layout.toolbar.w - 8, perRow, 4) >= 52, `{name}: the tool buttons are too narrow`)
		assert(layout.toolbar.h / layout.toolRows >= 38, `{name}: the tool buttons are too short`)
		-- The match timer shows in the middle of the top edge, from 2% down. It is bigger on big screens.
		local timer = { x = width / 2 - 60, y = height * 0.02, w = 120, h = if layout.compact then 24 else 38 }
		for _, rect in shown do
			assert(not overlap(rect, timer), `{name}: a panel covers the match timer`)
		end

		-- The mech goes in the free room, so no panel may cover any of it.
		local free = layout.free
		assert(free.w >= 250 and free.h >= 150, `{name}: the mech has no room`)
		assert(free.x >= 0 and free.x + free.w <= width and free.y + free.h <= height, `{name}: the room is off screen`)
		for _, rect in shown do
			assert(not overlap(rect, free), `{name}: a panel covers the mech`)
		end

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

		assert(not (layout.look and layout.compact), `{name}: phones keep their tools`)
		if layout.compact then
			assert(layout.chip and not layout.hotbar, `{name}: phones show the summary line, not the quick slots`)
			assert(not (layout.inventory and layout.stats), `{name}: phones show one drawer at a time`)
			assert((layout.inventory ~= nil) == (drawer == "Parts") and (layout.stats ~= nil) == (drawer == "Stats"))
			local sheet = layout.inventory or layout.stats
			if sheet then
				assert(sheet.w * sheet.h <= width * height * 0.45, `{name}: the drawer hides too much of the mech`)
				assert(sheet.w >= 280 and sheet.h >= 190, `{name}: the drawer is too small to use`)
			end
		elseif drawer then
			-- Q brings out every panel at once, like Robocraft's inventory.
			assert(not layout.look, `{name}: an open drawer shows the panels`)
			assert(layout.inventory and layout.stats and layout.hotbar, `{name}: big screens show every panel`)
			assert(layout.slot >= 40, `{name}: the quick slots are too small to tap`)
			assert(layout.hotbar.w == 9 * layout.slot + 8 * 4)
		else
			-- Put away, only the summary, the help and the quick slots stay, and the mech gets almost the whole screen.
			assert(layout.look and not layout.inventory and not layout.stats, `{name}: the panels are put away`)
			assert(layout.chip and layout.hotbar, `{name}: the summary and the quick slots stay`)
			assert(free.w >= width * 0.9, `{name}: the mech gets the whole width`)
			-- The crosshair in the middle of the screen is never under a panel.
			local middle = { x = width / 2 - 20, y = height / 2 - 20, w = 40, h = 40 }
			for _, rect in shown do
				assert(not overlap(rect, middle), `{name}: a panel covers the crosshair`)
			end
		end
	end
end
assert(BuilderLayout.of(359, 718).compact and BuilderLayout.of(705, 338).compact)
assert(not BuilderLayout.of(1280, 720).compact)
print("ok: builder panels fit phones, tablets and monitors without covering the mech")
