--!strict
-- Justin chose on 2026-12-24 that mechs can be 33 cubes, as in Robocraft: 330 studs instead of 120. The numbers that were
-- tuned for mechs up to 120 studs stay the same for those.
local MechSize = require("../src/shared/MechSize")
local MechStats = require("../src/shared/MechStats")

local function mechOf(size: number?): any
	return {
		GetAttribute = function(_, name: string)
			return if name == "Size" then size else nil
		end,
	}
end

for _, size in { 40, 100, 120 } do
	assert(MechSize.past(size) == 0 and MechSize.beyond(mechOf(size)) == 0)
	assert(MechSize.looksAway(mechOf(size), 500) == 500, `A mech {size} studs big changed`)
end
assert(MechSize.beyond(mechOf(nil)) == 0, "A mech that only stands on a screen has no size of its own")
-- Its sides are 165 studs from its middle instead of 60.
assert(MechSize.beyond(mechOf(330)) == 105)
-- From 330 studs away it fills the screen like a 120-stud mech from 120.
assert(math.abs(MechSize.looksAway(mechOf(330), 330) - 120) < 1e-6)
-- A row of 33 cubes, each 10 studs, whichever way it lies.
for _, axis in { "x", "y", "z" } do
	local row: { any } = {}
	for step = -16, 16 do
		local cell = { x = 0, y = 0, z = 0 }
		cell[axis] = step
		table.insert(row, { id = "JunkCube", cell = cell, face = 1, turn = 0, grid = 10 })
	end
	assert(math.abs(MechStats.of(row).size - 330) < 1e-6, `33 cubes along {axis} are {MechStats.of(row).size} studs`)
end
print("ok: distances grow with mechs over 120 studs")
