--!strict
-- The "Looking for squad" sign: above the name tag from afar, and still on screen with the camera close to the pilot.
local SignPlace = require("../src/shared/SignPlace")

-- The tag's text ends 99 pixels above the spot both start from. See PilotTag.
assert(SignPlace.above(500, 58, 74) > 99, "The sign covers the name")
for _, height in { 74, 50 } do
	-- As the playtest saw it: a low window with the camera close, so the spot is just below the top bar.
	for spot = 58 + 6 + height, 600 do
		local top = spot - SignPlace.above(spot, 58, height) - height
		assert(top >= 58, `The sign is cut off with the spot at {spot}`)
	end
end
-- Closer still, it stays above the pilot's face.
assert(SignPlace.above(20, 58, 74) == 0)
print("ok: the squad sign stays on screen")
