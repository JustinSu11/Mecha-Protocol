--!strict
-- The design gives the size of the letters. Roblox's TextSize is the height of a line of them, so it has to be bigger, or
-- every word in the game is a third smaller than in the design.
local TextPx = require("../src/shared/TextPx")

-- How tall a line is next to its letters, from the files of the two fonts: Oswald 1.48, Titillium Web 1.52.
for _, line in { 1.48, 1.52 } do
	for design = 11, 64 do
		local letters = TextPx.size(design, false) / line
		assert(
			math.abs(letters - design) <= 0.5 + 0.02 * design,
			`{design} pixels in the design are {letters} in the game`
		)
	end
end

-- The phone frames have letters a fifth smaller, and none under 11 pixels.
assert(TextPx.size(20, true) == 24, "20 pixels on a PC aren't 16 on a phone")
for design = 11, 64 do
	assert(TextPx.size(design, true) / 1.5 >= 11 - 0.4, `{design} pixels are too small on a phone`)
	assert(
		TextPx.size(design, true) <= TextPx.size(design, false),
		`{design} pixels are bigger on a phone than on a PC`
	)
end
-- A size that the phone frame gives itself wins.
assert(TextPx.size(24, true, 16) == 24 and TextPx.size(24, false, 16) == 36)

-- The names of a mech's numbers in build mode, with their width in bold Titillium Web of 100 pixels, measured in
-- Chromium. None is wider than the room it gets, or the number beside it would touch it.
local NAMES = { HEALTH = 344, SHIELD = 318, WEIGHT = 359, CARRIES = 377, SPEED = 288, TURNING = 409, FIREPOWER = 534 }
for name, width in NAMES do
	local room = TextPx.boldCapitals(name, 12)
	assert(room >= width * 0.12 and room <= width * 0.12 + 8, `{name} gets {room} pixels`)
end

-- A phone in either direction, but no tablet and no window on a computer.
assert(TextPx.isPhone(844, 390) and TextPx.isPhone(390, 844) and TextPx.isPhone(360, 640))
assert(not TextPx.isPhone(1024, 768) and not TextPx.isPhone(820, 1180) and not TextPx.isPhone(1280, 720))
print("ok: letters are as big in the game as in the design")
