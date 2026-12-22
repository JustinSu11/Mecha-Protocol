--!strict
-- Justin asked on 2026-12-22 for Robocraft's camera angle. In Robocraft's own fight pictures
-- (store.steampowered.com/app/301520) the robot is in the lower half of the screen, its top 62% to 68% of the way down,
-- and the crosshair in the middle of the screen is clear of it.
local CameraFrame = require("../src/shared/CameraFrame")

-- Roblox's own field of view, from the top of the screen to the bottom.
local HALF_VIEW = math.tan(math.rad(70 / 2))
local NEAREST, FARTHEST = 140, 320

-- How far down the screen a point is, from 0 to 1. The point is `up` above the mech's middle and `back` behind it, and
-- the camera looks `tilt` down at the point it turns around.
local function down(up: number, back: number, lift: number, distance: number, tilt: number): number
	local above = up - lift
	local depth = distance - back * math.cos(tilt) - above * math.sin(tilt)
	local height = above * math.cos(tilt) - back * math.sin(tilt)
	assert(depth > 0, "The mech is behind the camera")
	return 0.5 - height / depth / HALF_VIEW / 2
end

for tall = 20, 160, 10 do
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
