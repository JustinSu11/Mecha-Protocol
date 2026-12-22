--!strict
-- Checks that the buttons at the edges fit on every screen, and stay off the thumb that steers.
local EdgeColumn = require("../src/shared/EdgeColumn")

local HALF, WIDTH, THUMB = EdgeColumn.HEIGHT / 2, 150, 96

-- Buttons one below the other: none covers the one above it, leaves the top, or is under the thumb.
local function checkColumn(rows: { number }, height: number, isPiloting: boolean)
	local last = 0
	for _, row in rows do
		local y = EdgeColumn.middle(row, height, isPiloting)
		assert(y - HALF >= last, `Row {row} covers what is above it on a screen {height} high`)
		assert(y + HALF <= height - THUMB, `Row {row} is under the thumb on a screen {height} high`)
		last = y + HALF
	end
end

-- An open folded menu: `count` buttons that are on the screen, off the thumb, and clear of each other, of the button
-- that folds them, and in a mech of the one for leaving.
local function checkFolded(count: number, width: number, height: number, isPiloting: boolean)
	local label = `on a screen {width} by {height}{if isPiloting then " in a mech" else ""}`
	local burger = EdgeColumn.burger(height, isPiloting)
	local boxes = { { burger.x, burger.y, EdgeColumn.HEIGHT } }
	if isPiloting then
		table.insert(boxes, { 10, EdgeColumn.middle(0, height, true), WIDTH })
	end
	for at = 1, count do
		local spot = EdgeColumn.folded(at, width, height, isPiloting)
		table.insert(boxes, { spot.x, spot.y, WIDTH })
	end
	for at, box in boxes do
		assert(box[1] >= 0 and box[1] + box[3] <= width, `Button {at} runs off the side {label}`)
		assert(
			box[2] - HALF >= 0 and box[2] + HALF <= height - THUMB,
			`Button {at} is off the top or under the thumb {label}`
		)
		for other = 1, at - 1 do
			local past = boxes[other]
			local apart = box[1] >= past[1] + past[3]
				or past[1] >= box[1] + box[3]
				or math.abs(box[2] - past[2]) >= 2 * HALF
			assert(apart, `Button {at} covers button {other} {label}`)
		end
	end
end

-- Justin asked on 2026-12-21 for the menu buttons to fold into a hamburger menu on phones. There are nine on foot, and
-- Shop and Invite in a mech. 280 is the Galaxy A06 on its side, the smallest screen measured in Studio.
for height = 280, 480, 2 do
	for width = 600, 1000, 20 do
		assert(EdgeColumn.folds(width, height), `A phone on its side, {width} by {height}, doesn't fold`)
		checkFolded(9, width, height, false)
		checkFolded(2, width, height, true)
	end
end
for width = 340, 480, 10 do
	for height = 560, 960, 10 do
		assert(EdgeColumn.folds(width, height), `An upright phone, {width} by {height}, doesn't fold`)
		checkFolded(9, width, height, false)
		checkFolded(2, width, height, true)
	end
end
for _, screen in { { 768, 1024 }, { 1024, 768 }, { 1280, 720 }, { 1920, 1080 } } do
	assert(not EdgeColumn.folds(screen[1], screen[2]), "A tablet or a PC folds its menu")
end
-- Where they don't fold, all seven rows fit.
for height = 280, 1400, 2 do
	if not EdgeColumn.folds(1280, height) then
		checkColumn({ -3, -2, -1, 0, 1, 2, 3 }, height, false)
	end
	checkColumn({ 0, EdgeColumn.pilotRow(0), EdgeColumn.pilotRow(2) }, height, true)
end
-- Bigger screens keep one column in the middle.
assert(EdgeColumn.middle(0, 1080, true) == 540 and EdgeColumn.middle(2, 1080, false) == 640)

-- The level and Scrap show at the top right where they fit, and the Leaderboard button goes below them. On a phone on
-- its side and on an upright tablet they stay in the middle, so the button keeps its place at the top.
assert(EdgeColumn.hasLevel(1280, 720) and EdgeColumn.topRight(1280, 720) == 50)
for _, screen in { { 844, 390 }, { 390, 844 }, { 768, 1024 }, { 1024, 500 } } do
	assert(not EdgeColumn.hasLevel(screen[1], screen[2]) and EdgeColumn.topRight(screen[1], screen[2]) == 10)
end
-- The clock never touches STATS, which starts 280 from the right edge, and never leaves the screen. A playtest found
-- STATS over the clock at 684 wide (HANDOFF D146). The plate is about 270 wide, and 175 on a phone.
for width = 500, 2000 do
	local height = if width < 1000 then 800 else 720
	local plate = if width < 600 then 175 else 270
	local middle = EdgeColumn.clock(width, height, plate)
	assert(middle + plate / 2 < width - 280 and middle - plate / 2 >= 0, `The clock on a screen {width} wide`)
end
assert(EdgeColumn.clock(1280, 720, 270) == 640 and EdgeColumn.clock(390, 844, 175) == 195)
-- With the menu folded there is no STATS at the top, so the clock keeps the middle.
assert(EdgeColumn.clock(685, 280, 175) == 342.5)
print("ok: the buttons at the edges fit on every screen")
