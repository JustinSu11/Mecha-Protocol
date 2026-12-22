--!strict
-- How high the "Looking for squad" sign floats over a pilot, in pixels.
local SignPlace = {}

-- Clear of the name tag, which starts at the same spot over the head.
SignPlace.ABOVE_TAG = 106
-- The least room to the top of the screen.
local MARGIN = 6

-- How far above its spot the sign's bottom edge is. It normally clears the name tag. With the camera close to the
-- pilot it comes down, so all of it stays below `top`, where Roblox's bar ends. It never goes below the spot, which
-- keeps the pilot's face clear.
function SignPlace.above(spotY: number, top: number, height: number): number
	return math.clamp(spotY - top - MARGIN - height, 0, SignPlace.ABOVE_TAG)
end

return SignPlace
