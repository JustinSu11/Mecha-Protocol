--!strict
-- Justin asked on 2026-12-21 for alerts that don't get in the way: small ones in the top right corner.
local AlertLayout = require("../src/shared/AlertLayout")

for _, screen in { { 374, 666 }, { 666, 374 }, { 844, 390 }, { 1024, 768 }, { 1280, 720 }, { 1920, 1080 } } do
	local width, height = screen[1], screen[2]
	local layout = AlertLayout.of(width, height)
	local left = width - layout.right - layout.width
	assert(left >= 0 and layout.right > 0, "it fits on the screen")
	-- The crosshair and the mech are in the middle. Two alerts end well above it.
	assert(2 * layout.height + 60 < height / 2, `two alerts reach the middle of {width} x {height}`)
	assert(layout.small >= 12, "the small text is still readable")
	if width >= 1100 then
		assert(left > width * 0.7 and not layout.isBelow, "it stays in the corner")
	end
end
-- An upright phone keeps room for the menu at the left, and one on its side for the buttons at the right.
local upright = AlertLayout.of(374, 666)
assert(374 - upright.right - upright.width >= 170 and upright.isBelow)
assert(AlertLayout.of(844, 390).right >= 160)
assert(AlertLayout.of(0, 0).width == 0, "A screen without a size yet gave a negative width")
print("ok: small alerts in the corner on phones, tablets and big screens")
