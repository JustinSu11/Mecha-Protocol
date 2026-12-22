--!strict
-- The "Looking for squad" sign is never behind the match lines, off the screen, or over a pilot's name or face.
local SignPlace = require("../src/shared/SignPlace")

local PC, PHONE = { X = 270, Y = 74 }, { X = 172, Y = 50 }

-- The player's own sign, on the screens of the playtest of 2026-12-22, with the match lines where they were.
for _, case in
	{
		{ screen = { X = 705, Y = 280 }, lines = { x = 275, y = 0, width = 155, height = 111 }, isLow = true },
		{ screen = { X = 359, Y = 680 }, lines = { x = 105, y = 0, width = 148, height = 94 }, isLow = false },
		{ screen = { X = 684, Y = 501 }, lines = { x = 219, y = 0, width = 246, height = 135 }, isLow = false },
		{ screen = { X = 1375, Y = 974 }, lines = { x = 564, y = 0, width = 246, height = 135 }, isLow = false },
	}
do
	local screen, lines = case.screen, case.lines
	local size = if case.isLow then PHONE else PC
	local box = SignPlace.own(screen, lines, case.isLow, size)
	local name = `{screen.X} by {screen.Y}`
	assert(box.x >= 0 and box.x + box.width <= screen.X, `Off the screen on {name}`)
	assert(box.y >= 0 and box.y + box.height <= screen.Y / 2, `Too low on {name}`)
	assert(
		box.x >= lines.x + lines.width or box.y >= lines.y + lines.height,
		`The match lines cover the player's own sign on {name}`
	)
	-- On a phone on its side the pilot's head is under the lines, in the middle.
	assert(not case.isLow or box.x > screen.X / 2 + 50, `It covers the pilot on {name}`)
end

-- Over another pilot. From afar, it is above the name, whose text ends 99 pixels above the spot.
local lines = { x = 219, y = 0, width = 246, height = 135 }
local x, bottom = SignPlace.over(600, 400, 430, 0, lines, 270, 74)
assert(x == 600 and bottom < 400 - 99, "The sign covers the name")
for headTop = 60, 480 do
	for at = 0, 684, 6 do
		x, bottom = SignPlace.over(at, headTop - 80, headTop, 0, lines, 270, 74)
		assert(bottom <= headTop, "The sign covers the face")
		local isClear = math.abs(x - 342) >= (270 + 246) / 2 or bottom - 74 >= 135
		assert(isClear, `The match lines cover the sign of a pilot at {at}, {headTop}`)
		assert(headTop < 80 or bottom - 74 >= 0, `The sign is cut off at {at}, {headTop}`)
	end
end
print("ok: the squad signs stay readable")
