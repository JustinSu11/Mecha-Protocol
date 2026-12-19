--!strict
-- Checks that the buttons at the left edge fit on every screen, and stay off a pilot's thumb.
local EdgeColumn = require("../src/shared/EdgeColumn")

local HALF = EdgeColumn.HEIGHT / 2

local function check(rows: { number }, height: number, isPiloting: boolean, lowest: number)
	local last = -math.huge
	for _, row in rows do
		local y = EdgeColumn.middle(row, height, isPiloting)
		assert(y - HALF >= 0 and y + HALF <= lowest, `Row {row} doesn't fit on a screen {height} high`)
		assert(y - last >= EdgeColumn.HEIGHT, `Row {row} covers the one above on a screen {height} high`)
		last = y
	end
end

-- 280 is the Galaxy A06 on its side, the smallest screen measured in Studio.
for height = 280, 1400, 10 do
	check({ -3, -2, -1, 0, 1, 2 }, height, false, height)
	check({ 0, EdgeColumn.pilotRow(0), EdgeColumn.pilotRow(2) }, height, true, height - 96)
end

-- Bigger screens keep the column in the middle.
assert(EdgeColumn.middle(0, 1080, true) == 540 and EdgeColumn.middle(2, 1080, false) == 640)
print("ok: the buttons at the left edge fit on every screen")
