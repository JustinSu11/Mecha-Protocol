--!strict
-- A mech on the Stats page is never cut off, however narrow its room is and whichever way it is turned. A playtest found
-- it clipped between the two panels at 684 by 559 (HANDOFF D146).
local ViewFit = require("../src/shared/ViewFit")

local FIELD, TILT = math.rad(30), math.rad(-18)

-- The furthest any corner gets from the middle of the picture, where 1 is its edge.
local function reach(size: { X: number, Y: number, Z: number }, aspect: number, distance: number): number
	local most = 0
	local slope = math.tan(FIELD / 2)
	for degrees = 0, 355, 5 do
		local turn = math.rad(degrees)
		for corner = 0, 7 do
			local x = (if corner % 2 == 0 then 0.5 else -0.5) * size.X
			local y = (if corner // 2 % 2 == 0 then 0.5 else -0.5) * size.Y
			local z = (if corner // 4 == 0 then 0.5 else -0.5) * size.Z
			local side, near = x * math.cos(turn) - z * math.sin(turn), x * math.sin(turn) + z * math.cos(turn)
			-- The camera looks down, so a near corner is lower in the picture.
			local up = y * math.cos(TILT) + near * math.sin(TILT)
			local depth = distance - near * math.cos(TILT) + y * math.sin(TILT)
			assert(depth > 0, "in front of the camera")
			most = math.max(most, math.abs(side) / (depth * slope * aspect), math.abs(up) / (depth * slope))
		end
	end
	return most
end

local mech, wide, tower = { X = 50, Y = 100, Z = 40 }, { X = 120, Y = 40, Z = 90 }, { X = 20, Y = 140, Z = 20 }
for _, size in { mech, wide, tower } do
	for _, aspect in { 0.25, 0.4, 0.8, 1, 1.6, 3 } do
		local most = reach(size, aspect, ViewFit.distance(size, TILT, FIELD, aspect))
		assert(most <= 1, `cut off at {aspect}: {most}`)
		assert(most > 0.6, `needlessly small at {aspect}: {most}`)
	end
end

-- A part's picture shows it whole in a frame of any shape. The tall tiles of an iPad held upright cut the shop's parts
-- off at both sides (Studio's device emulator, 2026-12-25).
for _, size in { mech, wide, tower, { X = 12, Y = 12, Z = 60 } } do
	for _, aspect in { 0.25, 0.42, 0.7, 1, 1.6, 3 } do
		local most = reach(size, aspect, ViewFit.around(size, FIELD, aspect))
		assert(most <= 1, `a part is cut off in a picture {aspect} wide for its height: {most}`)
	end
	for _, aspect in { 1, 1.6, 3 } do
		assert(ViewFit.around(size, FIELD, aspect) == ViewFit.around(size, FIELD), "a wide picture looks as before")
	end
end

-- Shop cards show a part bigger than its frame. A playtest on 2026-12-22 found the top and bottom of tall legs cut off.
local MOST = 1.24
for _, size in { mech, wide, tower, { X = 12, Y = 60, Z = 16 }, { X = 40, Y = 43, Z = 18 }, { X = 30, Y = 8, Z = 30 } } do
	local grow = ViewFit.grow(size, TILT, FIELD, MOST)
	-- So wide a picture that only its height counts.
	local tall = reach(size, 100, ViewFit.around(size, FIELD)) * grow
	assert(tall <= 1, `the card cuts off a part {size.Y} studs high: {tall}`)
	assert(grow >= 1 and grow <= MOST, "never smaller than its frame")
end
assert(ViewFit.grow({ X = 30, Y = 8, Z = 30 }, TILT, FIELD, MOST) == MOST, "a flat part still fills its card")
print("ok: a turning mech always fits its picture")
