--!strict
-- A page of the shop stays readable on an upright phone. On one, the panel got the right 40% of the screen, and "WEAPON" and
-- "MOVEMENT" broke in the middle of the word (played by the alpha thread in the emulator, 2026-12-23).
local PageFit = require("../src/shared/PageFit")

-- The shop's heading is 52 pixels, and beside the view the panel gets 40% of the width, less a gap of 10.
local function top(width: number, height: number): number?
	return PageFit.top(width, height - 52, width * 0.4 - 10)
end

-- Upright phones, from an iPhone SE to a big Android: the view goes on top, and the panel gets at least half the height.
for _, phone in { { 320, 568 }, { 360, 640 }, { 375, 667 }, { 390, 844 }, { 412, 915 }, { 430, 932 } } do
	local width, height = phone[1], phone[2]
	local view = top(width, height)
	assert(view, `the panel is {width * 0.4 - 10} pixels wide on a phone of {width} by {height}`)
	assert(height - 52 - view >= (height - 52) / 2, `the panel is too low on a phone of {width} by {height}`)
	-- A mech look has BACK (48 with its room), and a row of three buttons (40) with a gap of 12, inside the view. At least as
	-- much stays free for the mech.
	assert(view >= 200, `the view is only {view} pixels high on a phone of {width} by {height}`)
end
-- The frame in docs/screens: on a phone of 390 by 844 the view is about 300 pixels high.
local designed = assert(top(390, 844))
assert(math.abs(designed - 300) <= 5, `{designed} pixels instead of 300`)

-- Phones on their side, tablets both ways, a PC and a TV keep the view and the panel side by side, as designed.
for _, screen in
	{
		{ 568, 320 },
		{ 685, 338 },
		{ 844, 390 },
		{ 768, 1024 },
		{ 820, 1180 },
		{ 1024, 768 },
		{ 1280, 720 },
		{ 1920, 1080 },
	}
do
	assert(top(screen[1], screen[2]) == nil, `a screen of {screen[1]} by {screen[2]} changed`)
end

-- BUY and SELL stay in sight on every screen, with the list above them scrolling. In Studio on 2026-12-24 a part's page
-- needed 640 pixels: SELL was cut off on a TV, and on an iPhone on its side both were below the edge.
local buttons = 60 + 10 + 40 + 14
for _, room in { 220, 277, 330, 600 } do
	local list = PageFit.list(room, 640 - buttons, buttons)
	assert(list + buttons <= room, `the buttons end at {list + buttons} of {room}`)
	assert(list >= room - buttons, `the list only gets {list} of the {room - buttons} pixels above the buttons`)
end
-- Where everything fits, the buttons come right below the list, and there is no empty panel.
assert(PageFit.list(900, 500, buttons) == 500, "the panel is taller than what is in it")
print("ok: a page of the shop is readable on every screen, with its buttons in sight")
