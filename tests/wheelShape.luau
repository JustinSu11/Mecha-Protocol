--!strict
-- The wheel of options, from docs/screens/emotes: equal wedges, the first at the top, the rest clockwise.
local WheelShape = require("../src/shared/WheelShape")

-- Eight emotes: pointing up, right, down and left picks 1, 3, 5 and 7, and the corners the ones between.
local directions = { { 0, -1 }, { 1, -1 }, { 1, 0 }, { 1, 1 }, { 0, 1 }, { -1, 1 }, { -1, 0 }, { -1, -1 } }
for index, toward in directions do
	assert(WheelShape.at(toward[1] * 150, toward[2] * 150, 8, 90) == index, `Direction {index} picks another emote`)
end
-- Six options around a pilot: the fourth is straight down.
assert(
	WheelShape.at(0, 200, 6, 120) == 4 and WheelShape.at(5, -200, 6, 120) == 1 and WheelShape.at(-5, -200, 6, 120) == 1
)
-- Two options: top and bottom.
assert(WheelShape.at(30, -200, 2, 90) == 1 and WheelShape.at(30, 200, 2, 90) == 2)
-- The middle picks nothing, and pointing far past the ring still picks.
assert(
	WheelShape.at(0, -89, 8, 90) == nil and WheelShape.at(0, 0, 8, 90) == nil and WheelShape.at(0, -2000, 8, 90) == 1
)
assert(WheelShape.at(0, -200, 0, 90) == nil, "An empty wheel picked something")

for count = 2, 8 do
	for index = 1, count do
		local x, y = WheelShape.middle(index, count, 200)
		assert(WheelShape.at(x, y, count, 90) == index, `The name of option {index} of {count} sits in another wedge`)
		-- Neighbors are exactly the gap apart, at the outer edge and at the inner one.
		for _, radius in { 100, 260 } do
			local _, ends = WheelShape.span(index, count, radius, 5)
			local starts = WheelShape.span(index + 1, count, radius, 5)
			assert(math.abs((starts - ends) * radius - 5) < 1e-6, `The gap after option {index} of {count} is off`)
		end
	end
end

-- The whole ring fits on the screen, with room above and below, also on a phone.
for _, screen in { { 390, true }, { 720, false }, { 1080, false } } do
	for _, isAroundPilot in { true, false } do
		local height = screen[1] :: number
		local outer, inner = WheelShape.radii(height, screen[2] :: boolean, isAroundPilot)
		assert(outer * 2 < height * 0.9 and inner > 0 and inner < outer, `The wheel doesn't fit {height} pixels`)
	end
end
print("ok: which option a point picks, the gaps between wedges and the size of the wheel")
