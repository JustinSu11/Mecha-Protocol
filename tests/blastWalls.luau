--!strict
-- The walls around a lift hide its mechs from everyone else until they have had a few seconds. What they have to do comes
-- from docs/DESIGN.md, "Where the lifts come up".
local Plan = require("../src/server/BlastWallPlan")

-- The biggest lift the arena has room for: 360 studs, and its neighbor may stand 40 studs away.
local HALF, GAP, THICK = 180, 40, 10

-- Whether a point is inside one of the walls, seen from above.
local function isWalled(sides: { Plan.Side }, thick: number, x: number, z: number): boolean
	for _, side in sides do
		-- The wall runs along its own X, turned around the vertical.
		local c, s = math.cos(side.turn), math.sin(side.turn)
		local dx, dz = x - side.x, z - side.z
		local across, along = dx * c - dz * s, dx * s + dz * c
		if math.abs(across) <= side.long / 2 + 0.001 and math.abs(along) <= thick / 2 + 0.001 then
			return true
		end
	end
	return false
end

for _, lift in { { HALF, HALF }, { 90, 90 }, { 230, 100 } } do
	local sides = Plan.sides(lift[1], lift[2], THICK)
	-- Nobody sees in or out, in any direction, corners included.
	for degree = 0, 359.5, 0.5 do
		local x, z = math.cos(math.rad(degree)), math.sin(math.rad(degree))
		local walled = false
		for far = 0, 400, 1 do
			if isWalled(sides, THICK, x * far, z * far) then
				walled = true
				break
			end
		end
		assert(walled, `There is a gap in the walls at {degree} degrees`)
	end
	-- The whole platform stays free, so no mech gets stuck in a wall.
	for x = -lift[1] + 1, lift[1] - 1, 7 do
		for z = -lift[2] + 1, lift[2] - 1, 7 do
			assert(not isWalled(sides, THICK, x, z), `A wall stands on the platform at {x}, {z}`)
		end
	end
	-- Two lifts side by side don't touch each other's walls.
	for _, side in sides do
		local reach = if math.abs(side.x) > lift[1] then math.abs(side.x) - lift[1] else math.abs(side.z) - lift[2]
		assert(reach + THICK / 2 <= GAP / 2, `A wall reaches {reach + THICK / 2} studs over`)
	end
end

-- A mech is hidden from its feet to its top, whatever its size, up to the full height of the walls.
for tall = 10, 330, 10 do
	assert(Plan.rise(tall, 345) > tall, `A mech of {tall} studs looks over its walls`)
end
-- The walls never come out further than they are tall, or they would float.
assert(Plan.rise(330, 172) == 172, "The walls came out of the ground with their foot")
