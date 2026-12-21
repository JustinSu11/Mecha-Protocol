--!strict
-- What every new player owns, and a mech made from exactly those parts. It sits on the grid: frames on both sides of
-- the CPU with a leg under each, a frame on top with the cannon beside it, and armor in front and behind.
local BuildRules = require("./BuildRules")

local build: BuildRules.Build = {
	{ id = "JunkCpu", grid = 10 },
	{ id = "JunkFrame", parent = 1, cell = { x = 1, y = 0, z = 0 }, face = 4 },
	{ id = "JunkFrame", parent = 1, cell = { x = -2, y = -1, z = 0 }, face = 3 },
	{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 1, z = 0 }, face = 1 },
	{ id = "JunkPlate", parent = 1, cell = { x = -1, y = -1, z = -2 }, face = 5 },
	{ id = "JunkPlate", parent = 1, cell = { x = 0, y = -1, z = 1 }, face = 6 },
	{ id = "JunkLeg", parent = 2, cell = { x = 2, y = -2, z = 0 }, face = 2 },
	{ id = "JunkLeg", parent = 3, cell = { x = -3, y = -2, z = 0 }, face = 2 },
	{ id = "JunkCannon", parent = 4, cell = { x = 1, y = 2, z = 0 }, face = 4 },
}

-- Frames are free, so the beam the first starter mech stood on stays in the kit as a spare part.
local owned: { [string]: number } = {
	JunkCpu = 1,
	JunkBeam = 1,
	JunkLeg = 2,
	JunkFrame = 1,
	JunkPlate = 2,
	JunkCannon = 1,
}

return { build = build, owned = owned }
