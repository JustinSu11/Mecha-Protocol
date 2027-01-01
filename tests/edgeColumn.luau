--!strict
-- Checks that the buttons at the edges fit on every screen, and stay off the thumb that steers.
local EdgeColumn = require("../src/shared/EdgeColumn")
local TextPx = require("../src/shared/TextPx")

-- A thumb's button on a phone and a tablet is 44 high, and the Hangar frame's on a PC 40.
local TOUCH, MOUSE = 44, 40
local THUMB = 96
local SHOP, MENU, SETTINGS, LEAVE = EdgeColumn.SHOP, EdgeColumn.MENU, EdgeColumn.SETTINGS, EdgeColumn.LEAVE

type Box = { name: string, x: number, y: number, wide: number }

-- Everything at the left edge with the menu open and `count` buttons in it: on the screen, off the thumb and clear of
-- each other.
local function check(count: number, width: number, height: number, isPiloting: boolean, tall: number)
	local label = `on a screen {width} by {height}{if isPiloting then " in a mech" else ""}`
	local boxes: { Box } = {}
	for name, row in
		if isPiloting then { Shop = SHOP, Menu = MENU } else { Shop = SHOP, Menu = MENU, Settings = SETTINGS }
	do
		local x, y, wide = EdgeColumn.place(row, width, height, isPiloting, tall)
		table.insert(boxes, { name = name, x = x, y = y, wide = wide })
	end
	if isPiloting then
		local x, y = EdgeColumn.place(LEAVE, width, height, true, tall)
		local wide = EdgeColumn.leaveWide(width, height, false)
		table.insert(boxes, { name = "Leave", x = x, y = y, wide = wide })
		-- The arcs of the weapon energy reach 38 to each side of the crosshair on a phone, and the percent beside them,
		-- 44 wide, is at the left where FIRE takes the right. On 2027-01-01 Leave covered both on an upright phone, and
		-- the mech that a new player aims at.
		assert(x + wide <= width / 2 - 38 - 6 - 44, `Leave reaches into the crosshair {label}`)
	end
	-- On a big screen a pilot has no menu, but Invite in its place.
	for at = 1, if isPiloting and not EdgeColumn.isSmall(width, height) then 0 else count do
		local x, y, wide = EdgeColumn.grid(at, count, width, height, isPiloting, tall)
		-- LEADERBOARD is the longest name, in letters of 16 as in the frame, and a fifth smaller on a phone. It starts after 45 for its icon, and moves 6 to the right under a finger.
		local letters = if width < 500 or height < 500 then 16 * TextPx.PHONE else 16
		assert(
			wide >= 45 + TextPx.capitals("LEADERBOARD", letters) + 6,
			`Button {at} is too narrow for its name {label}`
		)
		table.insert(boxes, { name = `{at}`, x = x, y = y, wide = wide })
	end
	-- Only a touch screen has a thumb on it. A pilot's own numbers stand at the bottom on every screen.
	local below = if isPiloting or tall == TOUCH then THUMB else 10
	for at, box in boxes do
		assert(box.wide >= tall, `{box.name} is too small {label}`)
		assert(box.x >= 0 and box.x + box.wide <= width, `{box.name} runs off the side {label}`)
		assert(box.y - tall / 2 >= 0 and box.y + tall / 2 <= height - below, `{box.name} is too high or low {label}`)
		for other = 1, at - 1 do
			local past = boxes[other]
			local apart = box.x >= past.x + past.wide or past.x >= box.x + box.wide or math.abs(box.y - past.y) >= tall
			assert(apart, `{box.name} covers {past.name} {label}`)
		end
	end
end

-- Justin asked on 2026-12-24 for three buttons on every screen: the shop, under it the menu with everything else, and
-- under that the settings. That leaves ten in the menu since FEEDBACK on 2026-12-28, eleven with ADMIN, and Invite in a mech. 280 high is the Galaxy A06
-- on its side, the smallest screen measured in Studio, and 640 the narrowest phone.
for _, count in { 10, 11 } do
	for height = 280, 480, 2 do
		for width = 640, 1000, 20 do
			check(count, width, height, false, TOUCH)
			check(1, width, height, true, TOUCH)
		end
	end
	for width = 360, 480, 10 do
		for height = 560, 960, 10 do
			check(count, width, height, false, TOUCH)
			check(1, width, height, true, TOUCH)
		end
	end
	for width = 760, 1400, 20 do
		for height = 500, 1400, 10 do
			for _, tall in { TOUCH, MOUSE } do
				check(count, width, height, false, tall)
				check(1, width, height, true, tall)
			end
		end
	end
end
-- It keeps its name where there is room, and while a prompt says to tap it.
assert(EdgeColumn.leaveWide(667, 317, false) > 100 and EdgeColumn.leaveWide(1920, 1022, false) > 100)
assert(EdgeColumn.leaveWide(360, 582, true) > 100, "Nobody finds the button that the prompt names")
for _, screen in
	{ { 360, 582 }, { 402, 816 }, { 667, 317 }, { 786, 332 }, { 768, 1024 }, { 1280, 662 }, { 1920, 1022 } }
do
	local width, height = screen[1], screen[2]
	local isPhone = width < 500 or height < 500
	assert(EdgeColumn.isSmall(width, height) == isPhone, `{width} by {height} counts as the wrong kind of screen`)
	local x, y, wide = EdgeColumn.place(SHOP, width, height, false)
	local menuX, menuY, menuWide = EdgeColumn.place(MENU, width, height, false)
	local lastX, lastY, lastWide = EdgeColumn.place(SETTINGS, width, height, false)
	assert(y < menuY and menuY < lastY, "the shop, the menu and the settings aren't one below the other")
	assert(x == menuX and menuX == lastX, "the three don't start at the same edge")
	-- In Studio on 2026-12-24 "SHOP (300)" was 63 wide after the 45 of its icon, and it moves 6 to the right while a finger or
	-- a controller is on it.
	assert(wide >= 45 + 63 + 6, "The shop's button cuts off its name")
	-- An upright phone has squares there, beside the cards at the right. Elsewhere the names show, "SETTINGS" in full.
	local isSquare = isPhone and width < height
	assert(isSquare == (menuWide == 44), "the menu's button has the wrong width")
	assert(isSquare or lastWide >= 45 + TextPx.capitals("SETTINGS", 16 * TextPx.PHONE) + 6, "SETTINGS is cut off")
	assert(lastWide == menuWide, "the settings and the menu aren't alike")
	if width < height and isPhone then
		-- On an upright phone the level ends 46 down. The cards at the right start below the shop, and the match lines, which
		-- are as wide as the screen, below all three.
		assert(y - 22 > 46, "The level covers the shop's button on an upright phone")
		assert(EdgeColumn.rowEnds(width, height) == y + 22, "The tip starts on the shop's button")
		assert(EdgeColumn.ends(width, height) == lastY + 22, "The match lines start on the settings")
	else
		assert(EdgeColumn.rowEnds(width, height) == 0, "Other screens lose the room beside the buttons")
		assert(EdgeColumn.ends(width, height) == 0, "Other screens lose the room beside the buttons")
	end
end
-- Bigger screens have the menu in the middle: buttons 40 high with 4 between them, 168 wide and 16 from the edge.
assert(EdgeColumn.BUTTON == 40 and EdgeColumn.WIDE == 168 and EdgeColumn.LEFT == 16)
for row, middle in { [SHOP] = 316, [MENU] = 360, [SETTINGS] = 404 } do
	local x, y, wide = EdgeColumn.place(row, 1280, 720, false)
	assert(x == 16 and y == middle and wide == 168, `row {row} is in the wrong place on a PC`)
end
-- The first nine buttons of the open menu are three rows there, level with the three buttons. In two columns they reached down
-- to CLIMB IN and FIGHT on a PC and a TV.
for _, screen in { { 1280, 720 }, { 1180, 820 }, { 820, 1180 }, { 1109, 590 } } do
	for at = 1, 9 do
		local _, y = EdgeColumn.grid(at, 10, screen[1], screen[2], false)
		local _, beside = EdgeColumn.place(SHOP + (at - 1) // 3, screen[1], screen[2], false)
		assert(y == beside, `Button {at} of the menu isn't level with the column on a screen {screen[1]} wide`)
	end
end
local _, leave = EdgeColumn.place(LEAVE, 1920, 1080, true)
assert(leave == 540)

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
