--!strict
local InventoryLayout = require("../src/shared/InventoryLayout")

type Rect = InventoryLayout.Rect

local HEADER = 52

local function overlap(a: Rect, b: Rect): boolean
	return a.x < b.x + b.w and b.x < a.x + a.w and a.y < b.y + b.h and b.y < a.y + a.h
end

-- The design gives the parts window the builder's tiles: 134 high on a PC (a 104 picture, the name's 26 and a line of 3)
-- and 74 on a phone, five a line on a PC and four on a phone on its side.
local pc = InventoryLayout.of(1280, 720 - HEADER, true)
assert(pc.columns == 5 and math.abs(pc.card.w - 144) <= 4 and pc.card.h == 134, "the PC frame has five cards a line")
assert(pc.kinds.w == 168 and pc.detail and pc.detail.w == 300, "the PC frame's columns")
local phone = InventoryLayout.of(844, 390 - HEADER, true)
assert(phone.columns == 4 and math.abs(phone.card.w - 118) <= 4 and phone.card.h == 74, "the phone has four a line")
assert(phone.kinds.w == 108 and phone.detail and phone.detail.w == 220, "the phone frame's columns")

-- Small phones both ways, a tablet both ways, a small window and two monitors.
for _, screen in
	{ { 359, 718 }, { 705, 338 }, { 844, 390 }, { 1024, 768 }, { 768, 1024 }, { 1000, 520 }, { 1920, 1080 } }
do
	local width, height = screen[1], screen[2] - HEADER
	for _, hasPick in { true, false } do
		local layout = InventoryLayout.of(width, height, hasPick)
		local name = `{screen[1]} x {screen[2]}`
		local shown = { layout.kinds, layout.filters, layout.cards }
		if layout.detail then
			table.insert(shown, layout.detail)
		end
		for at, rect in shown do
			assert(rect.x >= 0 and rect.y >= 0, `{name}: a piece starts off the screen`)
			assert(rect.x + rect.w <= width and rect.y + rect.h <= height, `{name}: a piece leaves the screen`)
			for other = at + 1, #shown do
				assert(not overlap(rect, shown[other]), `{name}: pieces {at} and {other} overlap`)
			end
		end
		local card = layout.card
		local used = layout.columns * card.w + (layout.columns - 1) * layout.gap + InventoryLayout.BAR
		assert(used <= layout.cards.w, `{name}: a line of cards doesn't fit`)
		assert(card.w >= 100, `{name}: the cards are too narrow for a name`)
		assert(layout.cards.h >= card.h, `{name}: not even one card shows`)
		assert(layout.detail ~= nil or not hasPick, `{name}: a picked part needs its panel`)
	end
end
-- An upright phone keeps the whole height for the cards until something is picked.
assert(InventoryLayout.of(359, 718 - HEADER, false).detail == nil)
-- On a short upright phone a part with four numbers, FUSE, SELL, MORE INFO and four lines of text still fits once its
-- picture makes way. In Studio on 2027-01-01 the text was cut in half there, first at three lines and then at four. The
-- strip is 17, the name 15, a number 17, the buttons 48 for a thumb and a line of text 17, with 3 between them and 6 below.
local WHOLE = 17 + 15 + 4 * (3 + 17) + 3 + 48 + 3 + 4 * 17 + 6
for _, screen in { { 320, 568 }, { 360, 640 }, { 375, 667 }, { 360, 718 } } do
	local name = `{screen[1]} x {screen[2]}`
	-- The tabs have a line of their own below the heading there.
	local short = InventoryLayout.of(screen[1], screen[2] - HEADER - 46, true)
	assert(short.detail and short.detail.h >= WHOLE, `{name}: the picked part's text is cut off`)
	local lines = if screen[2] < 600 then 1.5 else 2
	assert(short.cards.h >= lines * short.card.h, `{name}: fewer than {lines} lines of cards show`)
end
print("ok: the parts window fits phones, tablets and monitors")
