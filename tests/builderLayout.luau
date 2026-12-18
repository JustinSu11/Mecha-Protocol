--!strict
local BuilderLayout = require("../src/shared/BuilderLayout")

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
		local shown: { Rect } = { layout.toolbar, layout.hint }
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
		assert(layout.toolbar.w / perRow >= 52, `{name}: the tool buttons are too narrow`)
		assert(layout.toolbar.h / layout.toolRows >= 38, `{name}: the tool buttons are too short`)
		-- The match timer shows in the middle of the top edge, about 24 pixels tall from 2% down.
		local timer = { x = width / 2 - 60, y = height * 0.02, w = 120, h = 24 }
		for _, rect in shown do
			assert(not overlap(rect, timer), `{name}: a panel covers the match timer`)
		end

		-- The middle of the free area is where the mech goes, so no panel may cover it.
		local middle = { x = (0.5 + layout.shiftX) * width - 1, y = (0.5 - layout.shiftY) * height - 1, w = 2, h = 2 }
		for _, rect in shown do
			assert(not overlap(rect, middle), `{name}: a panel covers the mech`)
		end

		if layout.compact then
			assert(layout.chip and not layout.hotbar, `{name}: phones show the summary line, not the quick slots`)
			assert(not (layout.inventory and layout.stats), `{name}: phones show one drawer at a time`)
			assert((layout.inventory ~= nil) == (drawer == "Parts") and (layout.stats ~= nil) == (drawer == "Stats"))
			local sheet = layout.inventory or layout.stats
			if sheet then
				assert(sheet.w * sheet.h <= width * height * 0.45, `{name}: the drawer hides too much of the mech`)
				assert(sheet.w >= 280 and sheet.h >= 190, `{name}: the drawer is too small to use`)
			end
		else
			assert(layout.inventory and layout.stats and layout.hotbar, `{name}: big screens show every panel`)
			assert(layout.slot >= 40, `{name}: the quick slots are too small to tap`)
			assert(layout.hotbar.w == 9 * layout.slot + 8 * 4)
		end
	end
end
assert(BuilderLayout.of(359, 718).compact and BuilderLayout.of(705, 338).compact)
assert(not BuilderLayout.of(1280, 720).compact)
print("ok: builder panels fit phones, tablets and monitors without covering the mech")
