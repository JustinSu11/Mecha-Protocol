--!strict
-- Where the mech sits in its pilot's view, as in Robocraft: whole, in the lower half of the screen, with the crosshair
-- in the clear just above it. The camera turns around a point above the mech instead of around its middle.
local CameraFrame = {}

-- How far below the middle of the screen the top of the mech is, as a share of its distance to the camera. In
-- Robocraft's own fight pictures the top of the robot is about 62% down the screen.
local BELOW = 0.17
-- How far away the camera starts, in heights of the mech, so the feet are on the screen too.
local AWAY = 2
-- The closest and the farthest the camera goes, in studs, for a mech of up to 120 studs.
local NEAREST, FARTHEST = 140, 320
-- How much closer and farther it goes for each stud that a bigger mech sticks out past that. The corners stick out more
-- than the sides, so the closest view stays outside of them. The farthest one shows the mech as big as before.
local CLOSER, FARTHER = 1.45, 16 / 3
-- How far down the camera looks at the start, in radians.
CameraFrame.TILT = math.rad(12)

-- How high above the mech's middle the camera turns. `top` is how high the mech reaches above its middle.
function CameraFrame.lift(top: number, distance: number): number
	return math.max(top, 0) + BELOW * distance
end

-- The closest and the farthest the camera goes for a mech that sticks out this many studs `beyond` one of 120 studs.
function CameraFrame.range(beyond: number): (number, number)
	return NEAREST + CLOSER * beyond, FARTHEST + FARTHER * beyond
end

-- How far away the camera starts for a mech this tall.
function CameraFrame.start(height: number, nearest: number, farthest: number): number
	return math.clamp(AWAY * height, nearest, farthest)
end

-- Which way the camera has to look so the crosshair points along `way`. `aim` is where the crosshair points, seen from the
-- camera. On a phone with a notch that isn't straight ahead: the camera also draws behind the notch, and the crosshair is in
-- the middle of the rest (https://create.roblox.com/docs/reference/engine/classes/Camera#ViewportSize).
function CameraFrame.toward(way: Vector3, aim: Vector3): (number, number)
	local pitch = math.asin(way.Unit.Y) - math.asin(aim.Unit.Y)
	local yaw = math.atan2(-way.X, -way.Z) - math.atan2(-aim.X, -aim.Z)
	return pitch, yaw
end

-- How high above the mech's middle the camera is from this far away, before the player tilts it.
function CameraFrame.eye(top: number, distance: number): number
	return CameraFrame.lift(top, distance) + distance * math.sin(CameraFrame.TILT)
end

return CameraFrame
