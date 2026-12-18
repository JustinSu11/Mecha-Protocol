--!strict
-- What every new player owns, and a mech made from exactly those parts.
local BuildRules = require("./BuildRules")

local build: BuildRules.Build = {
	{ id = "JunkCpu" },
	{ id = "JunkBeam", parent = 1, snap = 2 },
	{ id = "JunkLeg", parent = 2, snap = 1 },
	{ id = "JunkLeg", parent = 2, snap = 2 },
	{ id = "JunkFrame", parent = 1, snap = 1 },
	{ id = "JunkPlate", parent = 1, snap = 5 },
	{ id = "JunkPlate", parent = 1, snap = 6 },
	{ id = "JunkCannon", parent = 1, snap = 4 },
}

local owned: { [string]: number } = {
	JunkCpu = 1,
	JunkBeam = 1,
	JunkLeg = 2,
	JunkFrame = 1,
	JunkPlate = 2,
	JunkCannon = 1,
}

return { build = build, owned = owned }
