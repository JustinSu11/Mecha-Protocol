--!strict
-- Justin asked on 2026-12-22 for Robocraft's camera angle. In Robocraft's own fight pictures
-- (store.steampowered.com/app/301520) the robot is in the lower half of the screen, its top 62% to 68% of the way down,
-- and the crosshair in the middle of the screen is clear of it.
local CameraFrame = require("../src/shared/CameraFrame")
local Detail = require("../src/shared/Detail")
local MechSize = require("../src/shared/MechSize")

-- Roblox's own field of view, from the top of the screen to the bottom.
local HALF_VIEW = math.tan(math.rad(70 / 2))

-- How far down the screen a point is, from 0 to 1. The point is `up` above the mech's middle and `back` behind it, and
-- the camera looks `tilt` down at the point it turns around.
local function down(up: number, back: number, lift: number, distance: number, tilt: number): number
	local above = up - lift
	local depth = distance - back * math.cos(tilt) - above * math.sin(tilt)
	local height = above * math.cos(tilt) - back * math.sin(tilt)
	assert(depth > 0, "The mech is behind the camera")
	return 0.5 - height / depth / HALF_VIEW / 2
end

local usual, usualFar = CameraFrame.range(MechSize.past(120))
assert(usual == 140 and usualFar == 320, "The camera moved for a mech of the old size")
-- Up to 33 cubes, the most since 2026-12-24.
for tall = 20, 330, 10 do
	local NEAREST, FARTHEST = CameraFrame.range(MechSize.past(tall))
	-- A mech can be as wide and as deep as it is tall. Its corners never turn into the camera.
	assert(NEAREST > tall / 2 * math.sqrt(2) + 40, `The camera gets into a mech {tall} studs big`)
	assert(FARTHEST >= 2.5 * tall and FARTHEST <= 1000, `The camera goes {FARTHEST} studs away for {tall}`)
	local mech: any = {
		GetAttribute = function()
			return tall
		end,
	}
	assert(Detail.interval(MechSize.looksAway(mech, FARTHEST)) == 0, "A pilot's own mech moves every frame")
	local start = CameraFrame.start(tall, NEAREST, FARTHEST)
	assert(start >= NEAREST and start <= FARTHEST)
	local half = tall / 2
	-- Straight ahead at the start: as in Robocraft, and all of the mech is on the screen.
	local lift = CameraFrame.lift(half, start)
	local top, feet = down(half, 0, lift, start, 0), down(-half, 0, lift, start, 0)
	assert(top >= 0.58 and top <= 0.68, `The top of a mech {tall} tall is {top} down the screen`)
	assert(feet <= 1, `The feet of a mech {tall} tall are {feet} down the screen`)
	for distance = NEAREST, FARTHEST, 20 do
		for degrees = -20, 30, 5 do
			local at = CameraFrame.lift(half, distance)
			local edge = down(half, 0, at, distance, math.rad(degrees))
			assert(edge > 0.53, `A mech {tall} tall covers the crosshair at {degrees} degrees from {distance}`)
		end
	end
end
print("ok: the mech is in the lower half of the screen, and the crosshair is clear of it")
