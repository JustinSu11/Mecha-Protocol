--!strict
-- What Danny's agent asked for after a playtest (HANDOFF D141 and D142): the list never covers a part, the three parts
-- share one deck with the best one in front and biggest, and Collect stands a thumb's width from the other button.
local RevealLayout = require("../src/shared/RevealLayout")

type Rect = RevealLayout.Rect

local function overlap(a: Rect, b: Rect): boolean
	return a.x < b.x + b.w and b.x < a.x + a.w and a.y < b.y + b.h and b.y < a.y + a.h
end

-- The phone and the window of the playtest, then an upright phone, tablets both ways and two monitors.
for _, screen in
	{ { 685, 338 }, { 684, 559 }, { 359, 718 }, { 1024, 768 }, { 768, 1024 }, { 1280, 720 }, { 1920, 1080 } }
do
	for _, rows in { 0, 1, 3, 10 } do
		local width, height = screen[1], screen[2]
		local name = `{width} x {height}, {rows} rows`
		local layout = RevealLayout.of(width, height, rows)
		local buttons: Rect = {
			x = width / 2 - layout.button.w - layout.buttonGap / 2,
			y = height - layout.buttonBottom - layout.button.h,
			w = 2 * layout.button.w + layout.buttonGap,
			h = layout.button.h,
		}
		local shown = table.clone(layout.pads)
		table.insert(shown, buttons)
		if rows > 0 then
			table.insert(shown, layout.list)
		end
		for at, item in shown do
			assert(item.x >= 0 and item.y >= 0, `{name}: item {at} starts on the screen`)
			assert(item.x + item.w <= width and item.y + item.h <= height, `{name}: item {at} ends on the screen`)
			for other = at + 1, #shown do
				assert(not overlap(item, shown[other]), `{name}: items {at} and {other} overlap`)
			end
		end
		local front, left, right = layout.pads[1], layout.pads[2], layout.pads[3]
		assert(front.w > left.w and left.w == right.w, `{name}: the best part is the biggest`)
		assert(left.y + left.h == right.y + right.h, `{name}: the other two stand level`)
		assert(front.y + front.h > left.y + left.h, `{name}: the best part stands in front`)
		assert(front.w >= 100, `{name}: the best part is {front.w} wide`)
		assert(layout.buttonGap >= 44, `{name}: a thumb's width between the buttons`)
	end
end

-- Every kind of part of one crate shows without scrolling, one main part and three smaller ones. In Studio on 2026-12-27 the third
-- line was cut in half on an iPhone 14 held sideways.
for _, screen in { { 605, 279 }, { 685, 338 }, { 715, 322 }, { 844, 332 }, { 667, 375 }, { 402, 874 } } do
	for kinds = 1, 4 do
		local list = RevealLayout.of(screen[1], screen[2], kinds).list
		assert(list.h == RevealLayout.ROW * (kinds + 1), `{screen[1]} x {screen[2]}: {kinds} kinds get {list.h} pixels`)
	end
end

-- On a PC the best part stays in the middle of the screen.
local pc = RevealLayout.of(1280, 720, 10)
assert(math.abs(pc.pads[1].x + pc.pads[1].w / 2 - 640) <= 1, "in the middle on a PC")
