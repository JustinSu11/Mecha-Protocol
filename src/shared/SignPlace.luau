--!strict
-- How high the "Looking for squad" sign floats over a pilot, in pixels.
local SignPlace = {}

-- Clear of the name tag, which starts at the same spot over the head.
SignPlace.ABOVE_TAG = 106
-- The least room to the top of the screen.
local MARGIN = 6

-- How far above `lowest` the sign's bottom edge is. `spotY` is where the name tag starts on the screen. The sign normally
-- clears the name tag. With the camera close to the pilot it comes down, so all of it stays below `top`, where Roblox's
-- bar or the match lines end. It never goes below `lowest`, a point of the head, which keeps the pilot's face clear.
function SignPlace.above(spotY: number, lowest: number, top: number, height: number): number
	local bottom = math.max(spotY - SignPlace.ABOVE_TAG, top + MARGIN + height)
	return math.max(lowest - bottom, 0)
end

return SignPlace
