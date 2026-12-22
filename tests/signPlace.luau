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
local x, bottom = SignPlace.over(600, 400, 430, { lines }, 1000, PC)
assert(x == 600 and bottom < 400 - 99, "The sign covers the name")
-- As in the playtest of 2026-12-22, with STATS and LEADERBOARD at the top right.
local boxes = {
	lines,
	{ x = 425, y = 10, width = 106, height = 42 },
	{ x = 535, y = 10, width = 162, height = 42 },
	{ x = 10, y = 157, width = 150, height = 44 },
}
for headTop = 60, 480 do
	for at = 0, 706, 6 do
		x, bottom = SignPlace.over(at, headTop - 80, headTop, boxes, 706, PC)
		assert(bottom <= headTop, "The sign covers the face")
		assert(x - PC.X / 2 >= 0 and x + PC.X / 2 <= 706, `The side of the screen cuts the sign of a pilot at {at}`)
		assert(headTop < 80 or bottom - PC.Y >= 0, `The sign is cut off at {at}, {headTop}`)
		for index, box in boxes do
			local isClear = x - PC.X / 2 >= box.x + box.width
				or x + PC.X / 2 <= box.x
				or bottom - PC.Y >= box.y + box.height
				or bottom <= box.y
			-- Under the bar, a sign beside the lines and left of STATS doesn't fit. Below 135 + 74 there is room.
			assert(isClear or headTop < 135 + 6 + PC.Y, `Blocker {index} covers the sign of a pilot at {at}, {headTop}`)
		end
	end
end
-- The close picture of that playtest: only STATS was in the way, and there was room below it.
x, bottom = SignPlace.over(353, 100, 255, { boxes[2], boxes[3] }, 706, PC)
assert(x == 353 and bottom - PC.Y >= 52 and bottom <= 255, "STATS covers the sign")
-- A pilot beside the screen keeps their sign over them.
x = SignPlace.over(-300, 200, 230, boxes, 706, PC)
assert(x == -300, "A sign shows for a pilot who is off the screen")
print("ok: the squad signs stay readable")
