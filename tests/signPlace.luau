--!strict
-- The "Looking for squad" sign: above the name tag from afar, and still on screen with the camera close to the pilot.
local SignPlace = require("../src/shared/SignPlace")

-- Where Roblox's top bar ends.
local BAR = 58

-- Where the sign's bottom edge is on the screen.
local function bottomOf(spot: number, head: number, height: number): number
	return head - SignPlace.above(spot, head, BAR, height)
end

-- The name tag's text ends 99 pixels above the spot it starts from.
assert(bottomOf(500, 520, 74) < 500 - 99, "The sign covers the name")
for _, height in { 74, 50 } do
	-- As the playtests saw it: the tag's spot just below the top bar, and 79 pixels above the screen in a dock, where
	-- the wall pushes the camera close. The top of the head is lower.
	for spot = -79, 600 do
		local head = math.max(spot + 40, 200)
		local bottom = bottomOf(spot, head, height)
		assert(bottom - height >= BAR, `The sign is cut off with the spot at {spot}`)
		assert(bottom <= head, `The sign covers the face with the spot at {spot}`)
	end
end
-- Its own pilot sees it under the match lines too. The run of 2026-12-22: the lines ended at 192, the middle of the
-- head was at 325.
local ownBottom = 325 - SignPlace.above(-79, 325, 192, 74)
assert(ownBottom - 74 >= 192 and ownBottom <= 325, "The match lines cover the pilot's own sign")
-- Closer still, it stays above the pilot's face.
assert(bottomOf(-300, 80, 74) == 80, "The sign covers the face")
print("ok: the squad sign stays on screen")
