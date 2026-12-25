--!strict
local EdgeColumn = require("../src/shared/EdgeColumn")
local TouchLayout = require("../src/shared/TouchLayout")

local SIZE = TouchLayout.SIZE

local function check(room: TouchLayout.Room, jumpSize: number, label: string)
	local spots = TouchLayout.spots(room)
	local jump = room.jump
	for name, spot in spots do
		local size = spot.size
		assert(size >= SIZE, `{name} is too small for a thumb on {label}`)
		assert(spot.x + size <= room.width, `{name} runs off the side on {label}`)
		assert(spot.y >= room.top and spot.y + size <= room.bottom, `{name} runs off the top or bottom on {label}`)
		for other, at in spots do
			local apart = spot.x + size <= at.x
				or at.x + at.size <= spot.x
				or spot.y + size <= at.y
				or at.y + at.size <= spot.y
			-- A mech gets Sink in the air, on kneeling legs, and never with skating legs on the ground.
			local never = (name == "Sink" and other == "Skate") or (name == "Skate" and other == "Sink")
			-- The emotes are for a pilot on foot, and the rest are for the mech.
			never = never or name == "Emote" or other == "Emote"
			assert(name == other or never or apart, `{name} covers {other} on {label}`)
		end
		if jump then
			local apart = spot.x + size <= jump.x
				or spot.x >= jump.x + jumpSize
				or spot.y + size <= jump.y
				or spot.y >= jump.y + jumpSize
			assert(apart, `{name} covers Jump on {label}`)
		end
	end
end

-- A small phone on its side, measured in Studio: 280 pixels high, with Roblox's frame 140 from the top.
local small = { width = 211.5, top = -140, bottom = 140, jump = { x = 116.5, y = 50, size = 70 } }
check(small, 70, "a small phone on its side")
local spots = TouchLayout.spots(small)
assert(spots.Ability.y == -70 and spots.Boost.y == -6)
assert(spots.Emote, "The Emote button has no place, so Roblox may put it on Jump")
assert(spots.Skate.y == -6)
-- Spot is right beside Boost, as in docs/screens/robocraft/tags.jpg.
assert(spots.Spot.y == spots.Boost.y and spots.Spot.x + SIZE + 16 == spots.Boost.x)
-- The design draws Fire at 84 pixels, and Justin approved it on 2026-12-21. A playtest found it at 48, like the rest.
assert(spots.Fire.size == 84 and spots.Boost.size == 48)
for _, screen in { { 685, 280 }, { 750, 323 }, { 844, 390 }, { 390, 760 } } do
	local width, height = screen[1], screen[2]
	local jump = { x = width * 0.3 - 95, y = height / 2 - 90, size = 70 }
	local room = { width = width * 0.3, top = -height / 2, bottom = height / 2, jump = jump }
	assert(TouchLayout.spots(room).Fire.size == 84, `Fire isn't 84 pixels at {width} by {height}`)
end

-- From the narrowest frame seen on an upright phone to a wide one, with each size and place that Roblox gives Jump.
for width = 100, 400, 5 do
	-- Roblox's stick takes the left 40% of the screen, and its frame for buttons starts at 70%.
	local screen = width / 0.3
	local spot = TouchLayout.spots({ width = width, top = -200, bottom = 140 }).Spot
	assert(0.7 * screen + spot.x >= 0.4 * screen, `Spot is under the stick on a screen {screen} wide`)
	for height = 280, 900, 20 do
		local top = 140 - height
		check({ width = width, top = top, bottom = 140 }, 0, `{width} by {height} without Jump`)
		local jumps = if height <= 500 then { { 70, 95, 90 } } else { { 70, 95, 90 }, { 120, 170, 210 } }
		for _, jump in jumps do
			local at = { x = width - jump[2], y = 140 - jump[3], size = jump[1] }
			check({ width = width, top = top, bottom = 140, jump = at }, jump[1], `{width} by {height}`)
		end
	end
end
-- In a playtest Emote sat behind the hangar's Clan button on both of these, so a tap opened the clan window. It belongs to the left of Jump, level with its bottom.
local function besideJump(width: number, height: number, label: string)
	local left, top = width * 0.7, height / 2
	-- Roblox's own place and size for Jump, which is bigger on a big screen.
	local size, fromRight, fromBottom = 70, 95, 90
	if math.min(width, height) > 500 then
		size, fromRight, fromBottom = 120, 170, 210
	end
	local jump = { x = width - fromRight - left, y = height - fromBottom - top, size = size }
	local emote = TouchLayout.spots({ width = width - left, top = -top, bottom = height - top, jump = jump }).Emote
	assert(emote.x + SIZE < jump.x, `Emote isn't to the left of Jump on {label}`)
	assert(emote.y + SIZE == jump.y + size, `Emote isn't level with the bottom of Jump on {label}`)
	-- Nine buttons in the open menu, and from the narrowest phone on its side also ADMIN.
	if EdgeColumn.isSmall(width, height) then
		local count = if width < 640 then 9 else 10
		for at = 1, count do
			local spotX, spotY, wide = EdgeColumn.grid(at, count, width, height, false)
			local x, y = left + emote.x, top + emote.y
			local apart = x >= spotX + wide or x + SIZE <= spotX or y >= spotY + 22 or y + SIZE <= spotY - 22
			assert(apart, `Emote covers button {at} of the open menu on {label}`)
		end
	end
end
-- What Studio's emulator leaves of the screen under Roblox's top bar.
besideJump(685, 280, "a Galaxy A16 on its side")
besideJump(750, 323, "an iPhone 17 Pro on its side")
for width = 480, 1400, 20 do
	for height = 280, 1000, 10 do
		besideJump(width, height, `{width} by {height}`)
	end
end
print("ok: the pilot's buttons stay on screen, apart and clear of Jump")

-- The Power bar is 300 pixels wide in the middle of a touch screen and 68 high. On an upright phone the thumbstick lay
-- over "100%" and Jump over "explodes at 25%" (seen in Studio on 2026-12-24), so it has to keep clear of both.
local BAR_WIDE, BAR_HIGH, EDGE = 300, 68, 20
for _, screen in { { 402, 778 }, { 360, 740 }, { 360, 640 }, { 750, 381 }, { 640, 360 }, { 600, 960 }, { 820, 1180 } } do
	local width, height = screen[1], screen[2]
	local label = `{width} by {height}`
	local jump, side, up = 70, 95, 90
	if math.min(width, height) > 500 then
		jump, side, up = 120, 170, 210
	end
	local bottom = height - TouchLayout.middleUp(width, height, BAR_WIDE, EDGE)
	local right = (width + BAR_WIDE) / 2
	-- The thumbstick takes the same room at the left, so one side stands for both.
	assert(right <= width - side or bottom <= height - up, `The Power bar runs under Jump on {label}`)
	assert(bottom <= height - EDGE and bottom - BAR_HIGH >= height / 2, `The Power bar isn't at the bottom on {label}`)
	if right <= width - side - 8 then
		assert(bottom == height - EDGE, `The Power bar leaves the edge without a need on {label}`)
	end
	local left, top = width * 0.7, height / 2
	local at = { x = width - side - left, y = height - up - top, size = jump }
	local spots = TouchLayout.spots({ width = width - left, top = -top, bottom = height - top, jump = at })
	for _, name in { "Boost", "Fire", "Sink" } do
		local spot = spots[name]
		local apart = left + spot.x >= right or top + spot.y + spot.size <= bottom - BAR_HIGH
		assert(apart, `The Power bar covers {name} on {label}`)
	end
end

-- In Studio on 2026-12-25, the emote button lay over the edge of HANGAR on the card of a destroyed mech, on an iPhone 7
-- on its side. What stands in the middle has to end before it. Below 600 pixels the card stands above the thumbs.
for width = 600, 900, 5 do
	local height, corner = 375, width * 0.7
	local jump = { x = width - 95 - corner, y = height - 90 - height / 2, size = 70 }
	local room = { width = width - corner, top = -height / 2, bottom = height / 2, jump = jump }
	local right = (width + TouchLayout.middleWide(width)) / 2
	local emote = corner + TouchLayout.spots(room).Emote.x
	assert(right + 8 <= emote and right > emote - 24, `The card ends at {right} beside EMOTE at {emote}, {width} wide`)
end
