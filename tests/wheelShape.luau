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

-- The playtest of 2026-12-21 showed ragged sides and thin lines inside the wedges. The arcs overlap and reach from the
-- hole to the edge on any screen, up to 4K.
for _, height in { 280, 390, 559, 720, 1080, 1440, 2160 } do
	for _, isAround in { false, true } do
		local outer, inner = WheelShape.radii(height, height < 500, isAround)
		local rings = WheelShape.rings(inner, outer, 6)
		assert(math.abs(rings[1].radius - rings[1].thickness / 2 - inner) < 0.01, "The first arc misses the hole")
		local last = rings[#rings]
		assert(math.abs(last.radius + last.thickness / 2 - outer) < 0.01, "The last arc misses the edge")
		for index, ring in rings do
			assert(ring.thickness <= 100, `Roblox can't draw an arc that thick at {height}`)
			local next = rings[index + 1]
			if next then
				local shared = (ring.radius + ring.thickness / 2) - (next.radius - next.thickness / 2)
				assert(math.abs(shared - 6) < 0.01, `Two arcs don't overlap at {height}`)
			end
		end

		-- The gap between two wedges is equally wide all the way, and the strips stay inside the wheel.
		for count = 2, 8 do
			for index = 1, count do
				local mine = WheelShape.sides(index, count, inner, outer, 5, 16)[2]
				local theirs = WheelShape.sides(index % count + 1, count, inner, outer, 5, 16)[1]
				local near = math.sqrt((mine.fromX - theirs.fromX) ^ 2 + (mine.fromY - theirs.fromY) ^ 2)
				local far = math.sqrt((mine.toX - theirs.toX) ^ 2 + (mine.toY - theirs.toY) ^ 2)
				assert(math.abs(near - 21) < 0.01 and math.abs(far - 21) < 0.01, `The gap changes at {height}`)
				assert(math.abs(math.sqrt(mine.toX ^ 2 + mine.toY ^ 2) - outer) < 0.01)
				assert(math.abs(math.sqrt(mine.fromX ^ 2 + mine.fromY ^ 2) - inner) < 0.01)
				local x, y = (mine.fromX + mine.toX) / 2, (mine.fromY + mine.toY) / 2
				assert(WheelShape.at(x, y, count, inner) == index, "A strip lies in another wedge")
			end
		end
	end
end
print("ok: which option a point picks, the gaps between wedges and the size of the wheel")
