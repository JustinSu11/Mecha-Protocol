--!strict
local EdgeColumn = require("../src/shared/EdgeColumn")
local TouchLayout = require("../src/shared/TouchLayout")

local SIZE = TouchLayout.SIZE

local function check(room: TouchLayout.Room, jumpSize: number, label: string)
	local spots = TouchLayout.spots(room)
	local jump = room.jump
	for name, spot in spots do
		assert(spot.x + SIZE <= room.width, `{name} runs off the side on {label}`)
		assert(spot.y >= room.top and spot.y + SIZE <= room.bottom, `{name} runs off the top or bottom on {label}`)
		for other, at in spots do
			local apart = math.abs(at.x - spot.x) >= SIZE or math.abs(at.y - spot.y) >= SIZE
			-- A mech that can sink floats on hover pads alone, so it never has skating legs.
			local never = (name == "Sink" and other == "Skate") or (name == "Skate" and other == "Sink")
			-- The emotes are for a pilot on foot, and the rest are for the mech.
			never = never or name == "Emote" or other == "Emote"
			assert(name == other or never or apart, `{name} covers {other} on {label}`)
		end
		if jump then
			local apart = spot.x + SIZE <= jump.x
				or spot.x >= jump.x + jumpSize
				or spot.y + SIZE <= jump.y
				or spot.y >= jump.y + jumpSize
			assert(apart, `{name} covers Jump on {label}`)
		end
	end
end

-- A small phone on its side, measured in Studio: 280 pixels high, with Roblox's frame 140 from the top.
local small = { width = 211.5, top = -140, bottom = 140, jump = { x = 116.5, y = 50, size = 70 } }
check(small, 70, "a small phone on its side")
local spots = TouchLayout.spots(small)
assert(spots.Ability.y == -70 and spots.Boost.y == -6 and spots.Repair.y == 58)
assert(spots.Emote, "The Emote button has no place, so Roblox may put it on Jump")
assert(spots.Fire.y == -70 and spots.Skate.y == -6)

-- From the narrowest frame seen on an upright phone to a wide one, with each size and place that Roblox gives Jump.
for width = 100, 400, 5 do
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
-- On foot the hangar's buttons are at the right edge of a low screen. In a playtest Emote sat behind Clan on both of
-- these, so a tap opened the clan window. It belongs to the left of Jump, level with its bottom.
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
	for row = -3, 3 do
		if EdgeColumn.isRight(row, height, false) then
			-- The buttons are 150 wide, 44 high and 10 from the edge.
			local middle = EdgeColumn.middle(row, height, false)
			local x, y = left + emote.x, top + emote.y
			local apart = x + SIZE <= width - 160 or y >= middle + 22 or y + SIZE <= middle - 22
			assert(apart, `Emote covers the hangar button in row {row} on {label}`)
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
