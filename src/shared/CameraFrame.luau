--!strict
-- Where the mech sits in its pilot's view, as in Robocraft: whole, in the lower half of the screen, with the crosshair
-- in the clear just above it. The camera turns around a point above the mech instead of around its middle.
local CameraFrame = {}

-- How far below the middle of the screen the top of the mech is, as a share of its distance to the camera. In
-- Robocraft's own fight pictures the top of the robot is about 62% down the screen.
local BELOW = 0.17
-- How far away the camera starts, in heights of the mech, so the feet are on the screen too.
local AWAY = 2
-- How far down the camera looks at the start, in radians.
CameraFrame.TILT = math.rad(12)

-- How high above the mech's middle the camera turns. `top` is how high the mech reaches above its middle.
function CameraFrame.lift(top: number, distance: number): number
	return math.max(top, 0) + BELOW * distance
end

-- How far away the camera starts for a mech this tall.
function CameraFrame.start(height: number, nearest: number, farthest: number): number
	return math.clamp(AWAY * height, nearest, farthest)
end

return CameraFrame
