--!strict
-- Checks that the buttons at the edges fit on every screen, and stay off the thumb that steers.
local EdgeColumn = require("../src/shared/EdgeColumn")

-- A thumb's button on a phone and a tablet is 44 high, and the Hangar frame's on a PC 40.
local TOUCH, MOUSE = 44, 40
local HALF, THUMB = TOUCH / 2, 96

-- Buttons one below the other: none covers the one above it, leaves the top, or is under the thumb.
local function checkColumn(rows: { number }, height: number, isPiloting: boolean, tall: number)
	local last = 0
	for _, row in rows do
		local y = EdgeColumn.middle(row, height, isPiloting, tall)
		assert(y - tall / 2 >= last, `Row {row} covers what is above it on a screen {height} high`)
		-- Only a touch screen has a thumb on it. A pilot's own numbers stand at the bottom on every screen.
		local below = if isPiloting or tall == TOUCH then THUMB else 10
		assert(y + tall / 2 <= height - below, `Row {row} is too low on a screen {height} high`)
		last = y + tall / 2
	end
end

-- An open folded menu: `count` buttons that are on the screen, off the thumb, and clear of each other, of the button
-- that folds them, of the shop's own button, and in a mech of the one for leaving.
local function checkFolded(count: number, width: number, height: number, isPiloting: boolean)
	local label = `on a screen {width} by {height}{if isPiloting then " in a mech" else ""}`
	local burger = EdgeColumn.burger(width, height, isPiloting)
	local shopX, shopY, shopWide = EdgeColumn.shop(width, height, isPiloting)
	assert(shopWide >= TOUCH, `The shop's button is too small for a thumb {label}`)
	local boxes = { { burger.x, burger.y, EdgeColumn.HEIGHT }, { shopX, shopY, shopWide } }
	if isPiloting then
		table.insert(boxes, { burger.x, EdgeColumn.middle(0, height, true, TOUCH), 168 })
	end
	for at = 1, count do
		local x, y, wide = EdgeColumn.folded(at, width, height, isPiloting)
		assert(wide >= 140, `Button {at} is too narrow for its name {label}`)
		table.insert(boxes, { x, y, wide })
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

-- Justin asked on 2026-12-21 for the menu buttons to fold into a hamburger menu on phones, and on 2026-12-24 for the shop
-- to keep a button of its own beside it. That leaves ten to fold on foot, and Invite in a mech. 280 is the Galaxy A06 on
-- its side, the smallest screen measured in Studio.
for height = 280, 480, 2 do
	for width = 600, 1000, 20 do
		assert(EdgeColumn.folds(width, height, TOUCH), `A phone on its side, {width} by {height}, doesn't fold`)
		checkFolded(10, width, height, false)
		checkFolded(1, width, height, true)
	end
end
for width = 320, 480, 10 do
	for height = 560, 960, 10 do
		assert(EdgeColumn.folds(width, height, TOUCH), `An upright phone, {width} by {height}, doesn't fold`)
		checkFolded(10, width, height, false)
		checkFolded(1, width, height, true)
	end
end
-- On foot the shop is right beside the hamburger button, with room for "SHOP (300)". In Studio on 2026-12-24 that was 63
-- wide after the 45 of its icon, and it moves 6 to the right while a finger or a controller is on it. On an upright phone
-- the level ends 46 down, and the tip and the match lines, which are as wide as the screen, start below the two buttons.
-- On its side it has room beside them.
for _, screen in { { 360, 582 }, { 402, 816 }, { 667, 317 }, { 786, 332 } } do
	local width, height = screen[1], screen[2]
	local burger = EdgeColumn.burger(width, height, false)
	local x, y, wide = EdgeColumn.shop(width, height, false)
	assert(
		y == burger.y and x > burger.x + TOUCH and x < burger.x + TOUCH + 10,
		"The shop isn't beside the other button"
	)
	assert(wide >= 45 + 63 + 6, "The shop's button cuts off its name")
	if width < height then
		assert(y - HALF > 46, "The level covers the shop's button on an upright phone")
		assert(EdgeColumn.rowEnds(width, height) == y + HALF, "The tip and the match lines start on the shop's button")
	else
		assert(EdgeColumn.rowEnds(width, height) == 0, "A phone on its side loses the room beside the two buttons")
	end
end
for _, screen in { { 768, 1024 }, { 1024, 768 }, { 1280, 720 }, { 1920, 1080 } } do
	for _, tall in { TOUCH, MOUSE } do
		assert(not EdgeColumn.folds(screen[1], screen[2], tall), "A tablet or a PC folds its menu")
	end
end
-- Where they don't fold, all eleven rows fit.
for _, tall in { TOUCH, MOUSE } do
	for height = 280, 1400, 2 do
		if not EdgeColumn.folds(1280, height, tall) then
			checkColumn({ -4, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6 }, height, false, tall)
		end
		checkColumn({ 0, EdgeColumn.pilotRow(0), EdgeColumn.pilotRow(2) }, height, true, tall)
	end
end
-- Bigger screens keep one column in the middle: buttons 40 high with 4 between them, 168 wide and 16 from the edge.
assert(EdgeColumn.BUTTON == 40 and EdgeColumn.WIDE == 168 and EdgeColumn.LEFT == 16)
assert(EdgeColumn.middle(1, 720, false) == 360 and EdgeColumn.middle(-3, 720, false) == 360 - 4 * 44)
assert(EdgeColumn.middle(0, 1080, true) == 540)

-- The level and Scrap stand in the strip at the top right on a PC and on a phone on its side, as in the Hangar frames, so
-- the tip starts right below the strip. An upright phone and an upright tablet have no room for them there.
for _, screen in { { 1280, 720 }, { 1920, 1080 }, { 844, 390 }, { 667, 375 }, { 1024, 768 } } do
	assert(EdgeColumn.hasLevel(screen[1], screen[2]), `no level on a screen {screen[1]} wide`)
end
for _, screen in { { 390, 844 }, { 768, 1024 } } do
	assert(not EdgeColumn.hasLevel(screen[1], screen[2]), `the level has no room on a screen {screen[1]} wide`)
end
-- The clock stays in the middle of the screen, unless that puts it over Roblox's own buttons at the left or over the
-- level at the right. A playtest found a button over the clock at 684 wide (HANDOFF D146).
for width = 360, 2000 do
	local plate = if width < 900 then 175 else 270
	local left = 104
	local right = if width >= 900 then 300 elseif width >= 640 then 210 else 10
	local middle = EdgeColumn.clock(width, plate, left, right)
	assert(middle - plate / 2 >= left, `The clock covers Roblox's buttons on a screen {width} wide`)
	if plate <= width - left - right then
		assert(middle + plate / 2 <= width - right, `The clock covers the level on a screen {width} wide`)
	end
	if width / 2 - plate / 2 >= left and width / 2 + plate / 2 <= width - right then
		assert(middle == width / 2, `The clock left the middle of a screen {width} wide for nothing`)
	end
end
print("ok: the buttons at the edges fit on every screen")
