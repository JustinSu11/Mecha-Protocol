--!strict
-- What every new player owns, and a mech made from exactly those parts. It sits on the grid: frames on both sides of
-- the middle one with a leg under each, a frame on top with the cannon beside it, and one in front and one behind as armor.
local BuildRules = require("./BuildRules")

local build: BuildRules.Build = {
	{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1, grid = 10 },
	{ id = "JunkFrame", parent = 1, cell = { x = 1, y = 0, z = 0 }, face = 4 },
	{ id = "JunkFrame", parent = 1, cell = { x = -2, y = -1, z = 0 }, face = 3 },
	{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 1, z = 0 }, face = 1 },
	{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 0, z = -2 }, face = 5 },
	{ id = "JunkFrame", parent = 1, cell = { x = -1, y = -1, z = 1 }, face = 6 },
	{ id = "JunkLeg", parent = 2, cell = { x = 2, y = -2, z = 0 }, face = 2 },
	{ id = "JunkLeg", parent = 3, cell = { x = -3, y = -2, z = 0 }, face = 2 },
	{ id = "JunkCannon", parent = 4, cell = { x = 1, y = 2, z = 1 }, face = 4 },
}

local owned: { [string]: number } = {
	JunkLeg = 2,
	JunkCannon = 1,
}

return { build = build, owned = owned }
