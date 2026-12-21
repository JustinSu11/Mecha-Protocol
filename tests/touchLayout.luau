--!strict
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
local small = { width = 211.5, top = -140, bottom = 140, jump = { x = 116.5, y = 50 } }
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
			local at = { x = width - jump[2], y = 140 - jump[3] }
			check({ width = width, top = top, bottom = 140, jump = at }, jump[1], `{width} by {height}`)
		end
	end
end
print("ok: the pilot's buttons stay on screen, apart and clear of Jump")
