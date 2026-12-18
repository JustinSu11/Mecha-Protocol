--!strict
local TouchLayout = require("../src/shared/TouchLayout")

local SIZE = TouchLayout.SIZE
-- From the narrowest frame seen on an upright phone to a wide one.
for width = 100, 400, 5 do
	local spots = TouchLayout.spots(width)
	for name, spot in spots do
		assert(spot.x + SIZE <= width, `{name} runs off the screen at {width} pixels`)
		for other, at in spots do
			local apart = math.abs(at.x - spot.x) >= SIZE or math.abs(at.y - spot.y) >= SIZE
			assert(name == other or apart, `{name} covers {other} at {width} pixels`)
		end
	end
end
assert(TouchLayout.spots(300).Fire.x == 114 and TouchLayout.spots(300).Boost.x == 26)
print("ok: the pilot's buttons stay on screen and apart")
