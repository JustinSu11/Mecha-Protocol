--!strict
-- The mechs that bots drive, made only from Junk-Grade parts that a new player can own. No Roblox objects, so Lune can
-- test it. A gun on the left side is turned half around its snap, or it would face backward.
local BotBuilds = {}

-- The same shape as in BuildRules.
type Placed = {
	id: string,
	parent: number?,
	snap: number?,
	turn: number?,
	paint: { number }?,
	finish: number?,
}
export type Build = { Placed }

BotBuilds.list = {
	-- A walker with two machine guns.
	{
		{ id = "JunkCpu" },
		{ id = "JunkBeam", parent = 1, snap = 2 },
		{ id = "JunkLeg", parent = 2, snap = 1 },
		{ id = "JunkLeg", parent = 2, snap = 2 },
		{ id = "JunkFrame", parent = 1, snap = 1 },
		{ id = "JunkPlate", parent = 1, snap = 5 },
		{ id = "JunkPlate", parent = 1, snap = 6 },
		{ id = "JunkPlate", parent = 5, snap = 4 },
		{ id = "JunkMachineGun", parent = 1, snap = 4 },
		{ id = "JunkMachineGun", parent = 1, snap = 3, turn = 2 },
	},
	-- A walker that shoots from afar and punches up close.
	{
		{ id = "JunkCpu" },
		{ id = "JunkBeam", parent = 1, snap = 2 },
		{ id = "JunkLeg", parent = 2, snap = 1 },
		{ id = "JunkLeg", parent = 2, snap = 2 },
		{ id = "JunkFrame", parent = 1, snap = 1 },
		{ id = "JunkCannon", parent = 5, snap = 3 },
		{ id = "JunkMachineGun", parent = 5, snap = 2, turn = 2 },
		{ id = "JunkFist", parent = 1, snap = 5 },
		{ id = "JunkPlate", parent = 1, snap = 6 },
	},
	-- A car with two scatterguns.
	{
		{ id = "JunkCpu" },
		{ id = "JunkFrame", parent = 1, snap = 5 },
		{ id = "JunkFrame", parent = 1, snap = 6 },
		{ id = "JunkBeam", parent = 2, snap = 4 },
		{ id = "JunkBeam", parent = 3, snap = 5 },
		{ id = "JunkWheel", parent = 4, snap = 1 },
		{ id = "JunkWheel", parent = 4, snap = 2 },
		{ id = "JunkWheel", parent = 5, snap = 1 },
		{ id = "JunkWheel", parent = 5, snap = 2 },
		{ id = "JunkScattergun", parent = 1, snap = 4 },
		{ id = "JunkScattergun", parent = 1, snap = 3, turn = 2 },
		{ id = "JunkPlate", parent = 2, snap = 1 },
	},
	-- A tank.
	{
		{ id = "JunkCpu" },
		{ id = "JunkBeam", parent = 1, snap = 2 },
		{ id = "JunkTrack", parent = 2, snap = 1 },
		{ id = "JunkTrack", parent = 2, snap = 2 },
		{ id = "JunkFrame", parent = 1, snap = 1 },
		{ id = "JunkCannon", parent = 5, snap = 3 },
		{ id = "JunkMachineGun", parent = 5, snap = 2, turn = 2 },
		{ id = "JunkPlate", parent = 1, snap = 5 },
		{ id = "JunkPlate", parent = 1, snap = 6 },
		{ id = "JunkPlate", parent = 5, snap = 4 },
	},
	-- A spider with a splash launcher.
	{
		{ id = "JunkCpu" },
		{ id = "JunkFrame", parent = 1, snap = 6 },
		{ id = "JunkFrame", parent = 1, snap = 5 },
		{ id = "JunkSpiderLeg", parent = 2, snap = 3, turn = 3 },
		{ id = "JunkSpiderLeg", parent = 2, snap = 2, turn = 1 },
		{ id = "JunkSpiderLeg", parent = 3, snap = 3, turn = 1 },
		{ id = "JunkSpiderLeg", parent = 3, snap = 2, turn = 3 },
		{ id = "JunkFrame", parent = 1, snap = 1 },
		{ id = "JunkLauncher", parent = 8, snap = 3 },
		{ id = "JunkMachineGun", parent = 8, snap = 2, turn = 2 },
		{ id = "JunkPlate", parent = 8, snap = 4 },
	},
	-- A hovercraft with two seekers.
	{
		{ id = "JunkCpu" },
		{ id = "JunkFrame", parent = 1, snap = 5 },
		{ id = "JunkFrame", parent = 1, snap = 6 },
		{ id = "JunkBeam", parent = 2, snap = 4 },
		{ id = "JunkBeam", parent = 3, snap = 5 },
		{ id = "JunkHoverPad", parent = 4, snap = 1 },
		{ id = "JunkHoverPad", parent = 4, snap = 2 },
		{ id = "JunkHoverPad", parent = 5, snap = 1 },
		{ id = "JunkHoverPad", parent = 5, snap = 2 },
		{ id = "JunkSeeker", parent = 1, snap = 4 },
		{ id = "JunkSeeker", parent = 1, snap = 3, turn = 2 },
		{ id = "JunkHoverStabilizer", parent = 1, snap = 1 },
		{ id = "JunkPlate", parent = 2, snap = 1 },
	},
	-- A car that rams, with a blade above its plow.
	{
		{ id = "JunkCpu" },
		{ id = "JunkFrame", parent = 1, snap = 5 },
		{ id = "JunkFrame", parent = 1, snap = 6 },
		{ id = "JunkBeam", parent = 2, snap = 4 },
		{ id = "JunkBeam", parent = 3, snap = 5 },
		{ id = "JunkWheel", parent = 4, snap = 1 },
		{ id = "JunkWheel", parent = 4, snap = 2 },
		{ id = "JunkWheel", parent = 5, snap = 1 },
		{ id = "JunkWheel", parent = 5, snap = 2 },
		{ id = "JunkRamPlate", parent = 2, snap = 1 },
		{ id = "JunkFrame", parent = 1, snap = 1 },
		{ id = "JunkBlade", parent = 11, snap = 4 },
		{ id = "JunkMachineGun", parent = 1, snap = 4 },
	},
	-- A sniper on reverse-joint legs.
	{
		{ id = "JunkCpu" },
		{ id = "JunkBeam", parent = 1, snap = 2 },
		{ id = "JunkReverseLeg", parent = 2, snap = 1 },
		{ id = "JunkReverseLeg", parent = 2, snap = 2 },
		{ id = "JunkFrame", parent = 1, snap = 1 },
		{ id = "JunkRailgun", parent = 5, snap = 3 },
		{ id = "JunkMachineGun", parent = 5, snap = 2, turn = 2 },
		{ id = "JunkPlate", parent = 1, snap = 5 },
	},
	-- A low artillery mech on quadruped legs.
	{
		{ id = "JunkCpu" },
		{ id = "JunkQuadLeg", parent = 1, snap = 4 },
		{ id = "JunkQuadLeg", parent = 1, snap = 3 },
		{ id = "JunkFrame", parent = 1, snap = 1 },
		{ id = "JunkMortar", parent = 4, snap = 1 },
		{ id = "JunkMachineGun", parent = 4, snap = 3 },
		{ id = "JunkMissile", parent = 4, snap = 2, turn = 2 },
		{ id = "JunkPlate", parent = 1, snap = 5 },
		{ id = "JunkPlate", parent = 1, snap = 6 },
	},
	-- A walker that guards against flying mechs.
	{
		{ id = "JunkCpu" },
		{ id = "JunkBeam", parent = 1, snap = 2 },
		{ id = "JunkLeg", parent = 2, snap = 1 },
		{ id = "JunkLeg", parent = 2, snap = 2 },
		{ id = "JunkFrame", parent = 1, snap = 1 },
		{ id = "JunkFlak", parent = 5, snap = 3 },
		{ id = "JunkCannon", parent = 1, snap = 4 },
		{ id = "JunkPlate", parent = 1, snap = 5 },
	},
} :: { Build }

-- Colors for the Primary, Secondary and Accent pieces, from the part of the palette that everyone has.
BotBuilds.COATS = {
	{ 1, 3, 5 },
	{ 4, 2, 7 },
	{ 9, 3, 6 },
	{ 13, 1, 7 },
	{ 14, 2, 12 },
	{ 6, 3, 1 },
	{ 11, 4, 1 },
	{ 15, 3, 10 },
}

-- A copy of a build in these colors.
function BotBuilds.painted(build: Build, coat: { number }): Build
	local copy: Build = {}
	for index, placed in build do
		local part = table.clone(placed)
		part.paint = coat
		copy[index] = part
	end
	return copy
end

return BotBuilds
