--!strict
-- The Change emotes screen, from docs/screens/emotes: cards left and wheel right, or the wheel below on an upright
-- phone. Nothing overlaps or leaves the screen.
local EmoteLayout = require("../src/shared/EmoteLayout")

local HEADING = 52
local SCREENS = {
	{ 1280, 720 },
	{ 1920, 1080 },
	{ 844, 390 },
	{ 667, 375 },
	{ 390, 844 },
	{ 360, 640 },
	{ 1024, 768 },
	{ 768, 1024 },
}
for _, screen in SCREENS do
	local width, height = screen[1], screen[2] - HEADING
	local name = `{screen[1]} x {screen[2]}`
	local at = EmoteLayout.fit(width, height, 8)
	local right = at.left + 4 * at.cardWidth + 3 * at.gap
	local bottom = at.top + 2 * at.cardHeight + at.gap
	assert(at.cardWidth >= 70 and at.cardHeight >= 70, `{name}: the cards are too small to tap`)
	assert(at.outer >= 120, `{name}: the wheel is too small to tap`)
	assert(at.left >= 0 and right <= width, `{name}: a card leaves the screen`)
	assert(at.hintTop >= bottom, `{name}: the help covers a card`)
	assert(at.hintTop + EmoteLayout.HINT_HEIGHT <= height, `{name}: the help leaves the screen`)
	assert(at.wheelX - at.outer >= 0 and at.wheelX + at.outer <= width, `{name}: the wheel leaves the screen`)
	assert(at.wheelY - at.outer >= 0 and at.wheelY + at.outer <= height, `{name}: the wheel leaves the screen`)
	local isBeside = at.wheelX - at.outer >= right
	local isBelow = at.wheelY - at.outer >= at.hintTop + EmoteLayout.HINT_HEIGHT
	assert(if width > height then isBeside else isBelow, `{name}: the wheel covers the cards or the help`)
end
print("ok: the Change emotes screen fits every device")
