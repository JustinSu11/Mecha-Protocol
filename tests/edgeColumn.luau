--!strict
-- Checks that the buttons at the edges fit on every screen, and stay off the thumb that steers.
local EdgeColumn = require("../src/shared/EdgeColumn")

local HALF = EdgeColumn.HEIGHT / 2
-- Where the Leaderboard button ends, at the top right.
local LEADERBOARD = 50

local function check(rows: { number }, height: number, isPiloting: boolean)
	local lastLeft, lastRight = 0, LEADERBOARD
	for _, row in rows do
		local y, isRight = EdgeColumn.middle(row, height, isPiloting), EdgeColumn.isRight(row, height, isPiloting)
		local last = if isRight then lastRight else lastLeft
		assert(y - HALF >= last, `Row {row} covers what is above it on a screen {height} high`)
		assert(y + HALF <= height - 96, `Row {row} is under the thumb on a screen {height} high`)
		if isRight then
			lastRight = y + HALF
		else
			lastLeft = y + HALF
		end
	end
end

-- 280 is the Galaxy A06 on its side, the smallest screen measured in Studio.
for height = 280, 1400, 2 do
	check({ -3, -2, -1, 0, 1, 2, 3 }, height, false)
	check({ 0, EdgeColumn.pilotRow(0), EdgeColumn.pilotRow(2) }, height, true)
end

-- The left column as it was tried on that phone. The right one is as tight as three buttons fit.
local tops = {}
for row = -3, 3 do
	table.insert(tops, EdgeColumn.middle(row, 280, false) - HALF)
end
assert(table.concat(tops, " ") == "2 48 94 140 50 95 140", table.concat(tops, " "))
assert(not EdgeColumn.isRight(0, 280, false) and EdgeColumn.isRight(1, 280, false))

-- Bigger screens keep one column in the middle.
assert(EdgeColumn.middle(0, 1080, true) == 540 and EdgeColumn.middle(2, 1080, false) == 640)
assert(not EdgeColumn.isRight(2, 1080, false) and not EdgeColumn.isRight(2, 280, true))

-- The level and Scrap show at the top right where they fit, and the Leaderboard button goes below them. On a phone on
-- its side and on an upright tablet they stay in the middle, so the button keeps its place at the top.
assert(EdgeColumn.hasLevel(1280, 720) and EdgeColumn.topRight(1280, 720) == 50)
for _, screen in { { 844, 390 }, { 390, 844 }, { 768, 1024 }, { 1024, 500 } } do
	assert(not EdgeColumn.hasLevel(screen[1], screen[2]) and EdgeColumn.topRight(screen[1], screen[2]) == 10)
end
-- The clock never touches STATS, which starts 280 from the right edge, and never leaves the screen. A playtest found
-- STATS over the clock at 684 wide (HANDOFF D146). The plate is about 270 wide, and 175 on a phone.
for width = 500, 2000 do
	local plate = if width < 600 then 175 else 270
	local middle = EdgeColumn.clock(width, plate)
	assert(middle + plate / 2 < width - 280 and middle - plate / 2 >= 0, `The clock on a screen {width} wide`)
end
assert(EdgeColumn.clock(1280, 270) == 640 and EdgeColumn.clock(390, 175) == 195)
print("ok: the buttons at the edges fit on every screen")
