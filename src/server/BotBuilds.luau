--!strict
-- The mechs that bots drive, made only from Junk-Grade parts that a new player can own. No Roblox objects, so Lune can
-- test it. They are built on the grid, and a part on the left is the mirror image of one on the right.
local BotBuilds = {}

-- The same shape as in BuildRules. Each build sits on the grid: `cell` and `face` as BuildRules says, and `parent` the
-- part it hangs from. A part on the left is the mirror image of the one on the right, so a gun there is upside down.
type Placed = {
	id: string,
	parent: number?,
	snap: number?,
	cell: { x: number, y: number, z: number }?,
	face: number?,
	turn: number?,
	paint: { number }?,
	finish: number?,
}
export type Build = { Placed }

BotBuilds.list = {
	-- A walker with two machine guns.
	{
		{ id = "JunkCpu" },
		{ id = "JunkFrame", parent = 1, cell = { x = 1, y = 0, z = 0 }, face = 4 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 0, z = 0 }, face = 3 },
		{ id = "JunkFrame", parent = 1, cell = { x = 0, y = 1, z = 0 }, face = 1 },
		{ id = "JunkPlate", parent = 1, cell = { x = 0, y = 0, z = -1 }, face = 5 },
		{ id = "JunkPlate", parent = 1, cell = { x = 0, y = 0, z = 1 }, face = 6 },
		{ id = "JunkLeg", parent = 2, cell = { x = 1, y = -1, z = 0 }, face = 2 },
		{ id = "JunkMachineGun", parent = 2, cell = { x = 2, y = 0, z = 0 }, face = 4 },
		{ id = "JunkLeg", parent = 3, cell = { x = -1, y = -1, z = 0 }, face = 2 },
		{ id = "JunkMachineGun", parent = 3, cell = { x = -2, y = 0, z = 0 }, face = 3, turn = 2 },
	},
	-- A walker that shoots from afar and punches up close.
	{
		{ id = "JunkCpu" },
		{ id = "JunkFrame", parent = 1, cell = { x = 1, y = 0, z = 0 }, face = 4 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 0, z = 0 }, face = 3 },
		{ id = "JunkFrame", parent = 1, cell = { x = 0, y = 1, z = 0 }, face = 1 },
		{ id = "JunkFist", parent = 1, cell = { x = 0, y = 0, z = -1 }, face = 5 },
		{ id = "JunkPlate", parent = 1, cell = { x = 0, y = 0, z = 1 }, face = 6 },
		{ id = "JunkLeg", parent = 2, cell = { x = 1, y = -1, z = 0 }, face = 2 },
		{ id = "JunkLeg", parent = 3, cell = { x = -1, y = -1, z = 0 }, face = 2 },
		{ id = "JunkCannon", parent = 4, cell = { x = 1, y = 1, z = 0 }, face = 4 },
		{ id = "JunkMachineGun", parent = 4, cell = { x = -1, y = 1, z = 0 }, face = 3, turn = 2 },
	},
	-- A car with two scatterguns.
	{
		{ id = "JunkCpu" },
		{ id = "JunkFrame", parent = 1, cell = { x = 0, y = 0, z = -1 }, face = 5 },
		{ id = "JunkFrame", parent = 1, cell = { x = 0, y = 0, z = 1 }, face = 6 },
		{ id = "JunkScattergun", parent = 1, cell = { x = 1, y = 0, z = 0 }, face = 4 },
		{ id = "JunkScattergun", parent = 1, cell = { x = -1, y = 0, z = 0 }, face = 3, turn = 2 },
		{ id = "JunkFrame", parent = 2, cell = { x = 1, y = 0, z = -1 }, face = 4 },
		{ id = "JunkFrame", parent = 2, cell = { x = -1, y = 0, z = -1 }, face = 3 },
		{ id = "JunkFrame", parent = 3, cell = { x = 1, y = 0, z = 1 }, face = 4 },
		{ id = "JunkFrame", parent = 3, cell = { x = -1, y = 0, z = 1 }, face = 3 },
		{ id = "JunkWheel", parent = 6, cell = { x = 1, y = -1, z = -1 }, face = 2 },
		{ id = "JunkWheel", parent = 7, cell = { x = -1, y = -1, z = -1 }, face = 2 },
		{ id = "JunkWheel", parent = 8, cell = { x = 1, y = -1, z = 1 }, face = 2 },
		{ id = "JunkWheel", parent = 9, cell = { x = -1, y = -1, z = 1 }, face = 2 },
	},
	-- A tank.
	{
		{ id = "JunkCpu" },
		{ id = "JunkFrame", parent = 1, cell = { x = 1, y = 0, z = 0 }, face = 4 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 0, z = 0 }, face = 3 },
		{ id = "JunkFrame", parent = 1, cell = { x = 0, y = 1, z = 0 }, face = 1 },
		{ id = "JunkPlate", parent = 1, cell = { x = 0, y = 0, z = -1 }, face = 5 },
		{ id = "JunkPlate", parent = 1, cell = { x = 0, y = 0, z = 1 }, face = 6 },
		{ id = "JunkTrack", parent = 2, cell = { x = 1, y = -1, z = 0 }, face = 2 },
		{ id = "JunkTrack", parent = 3, cell = { x = -1, y = -1, z = 0 }, face = 2 },
		{ id = "JunkCannon", parent = 4, cell = { x = 1, y = 1, z = 0 }, face = 4 },
		{ id = "JunkMachineGun", parent = 4, cell = { x = -1, y = 1, z = 0 }, face = 3, turn = 2 },
	},
	-- A spider with a splash launcher.
	{
		{ id = "JunkCpu" },
		{ id = "JunkFrame", parent = 1, cell = { x = 0, y = 0, z = -1 }, face = 5 },
		{ id = "JunkFrame", parent = 1, cell = { x = 0, y = 0, z = 1 }, face = 6 },
		{ id = "JunkFrame", parent = 1, cell = { x = 0, y = 1, z = 0 }, face = 1 },
		{ id = "JunkSpiderLeg", parent = 2, cell = { x = 1, y = 0, z = -1 }, face = 4 },
		{ id = "JunkSpiderLeg", parent = 2, cell = { x = -1, y = 0, z = -1 }, face = 3 },
		{ id = "JunkSpiderLeg", parent = 3, cell = { x = 1, y = 0, z = 1 }, face = 4 },
		{ id = "JunkSpiderLeg", parent = 3, cell = { x = -1, y = 0, z = 1 }, face = 3 },
		{ id = "JunkLauncher", parent = 4, cell = { x = 1, y = 1, z = 0 }, face = 4 },
		{ id = "JunkMachineGun", parent = 4, cell = { x = -1, y = 1, z = 0 }, face = 3, turn = 2 },
	},
	-- A hovercraft with two seekers.
	{
		{ id = "JunkCpu" },
		{ id = "JunkFrame", parent = 1, cell = { x = 0, y = 0, z = -1 }, face = 5 },
		{ id = "JunkFrame", parent = 1, cell = { x = 0, y = 0, z = 1 }, face = 6 },
		{ id = "JunkSeeker", parent = 1, cell = { x = 1, y = 0, z = 0 }, face = 4 },
		{ id = "JunkSeeker", parent = 1, cell = { x = -1, y = 0, z = 0 }, face = 3, turn = 2 },
		{ id = "JunkHoverStabilizer", parent = 1, cell = { x = 0, y = 1, z = 0 }, face = 1 },
		{ id = "JunkFrame", parent = 2, cell = { x = 1, y = 0, z = -1 }, face = 4 },
		{ id = "JunkFrame", parent = 2, cell = { x = -1, y = 0, z = -1 }, face = 3 },
		{ id = "JunkFrame", parent = 3, cell = { x = 1, y = 0, z = 1 }, face = 4 },
		{ id = "JunkFrame", parent = 3, cell = { x = -1, y = 0, z = 1 }, face = 3 },
		{ id = "JunkHoverPad", parent = 7, cell = { x = 1, y = -1, z = -1 }, face = 2 },
		{ id = "JunkHoverPad", parent = 8, cell = { x = -1, y = -1, z = -1 }, face = 2 },
		{ id = "JunkHoverPad", parent = 9, cell = { x = 1, y = -1, z = 1 }, face = 2 },
		{ id = "JunkHoverPad", parent = 10, cell = { x = -1, y = -1, z = 1 }, face = 2 },
	},
	-- A car that rams, with a blade above its plow.
	{
		{ id = "JunkCpu" },
		{ id = "JunkFrame", parent = 1, cell = { x = 0, y = 0, z = -1 }, face = 5 },
		{ id = "JunkFrame", parent = 1, cell = { x = 0, y = 0, z = 1 }, face = 6 },
		{ id = "JunkFrame", parent = 1, cell = { x = 0, y = 1, z = 0 }, face = 1 },
		{ id = "JunkFrame", parent = 2, cell = { x = 1, y = 0, z = -1 }, face = 4 },
		{ id = "JunkFrame", parent = 2, cell = { x = -1, y = 0, z = -1 }, face = 3 },
		{ id = "JunkRamPlate", parent = 2, cell = { x = 0, y = 0, z = -2 }, face = 5 },
		{ id = "JunkFrame", parent = 3, cell = { x = 1, y = 0, z = 1 }, face = 4 },
		{ id = "JunkFrame", parent = 3, cell = { x = -1, y = 0, z = 1 }, face = 3 },
		{ id = "JunkBlade", parent = 4, cell = { x = 0, y = 1, z = -1 }, face = 5 },
		{ id = "JunkWheel", parent = 5, cell = { x = 1, y = -1, z = -1 }, face = 2 },
		{ id = "JunkWheel", parent = 6, cell = { x = -1, y = -1, z = -1 }, face = 2 },
		{ id = "JunkWheel", parent = 8, cell = { x = 1, y = -1, z = 1 }, face = 2 },
		{ id = "JunkWheel", parent = 9, cell = { x = -1, y = -1, z = 1 }, face = 2 },
	},
	-- A sniper on reverse-joint legs.
	{
		{ id = "JunkCpu" },
		{ id = "JunkFrame", parent = 1, cell = { x = 1, y = 0, z = 0 }, face = 4 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 0, z = 0 }, face = 3 },
		{ id = "JunkFrame", parent = 1, cell = { x = 0, y = 1, z = 0 }, face = 1 },
		{ id = "JunkPlate", parent = 1, cell = { x = 0, y = 0, z = -1 }, face = 5 },
		{ id = "JunkReverseLeg", parent = 2, cell = { x = 1, y = -1, z = 0 }, face = 2 },
		{ id = "JunkReverseLeg", parent = 3, cell = { x = -1, y = -1, z = 0 }, face = 2 },
		{ id = "JunkRailgun", parent = 4, cell = { x = 1, y = 1, z = 0 }, face = 4 },
		{ id = "JunkMachineGun", parent = 4, cell = { x = -1, y = 1, z = 0 }, face = 3, turn = 2 },
	},
	-- A low artillery mech on quadruped legs.
	{
		{ id = "JunkCpu" },
		{ id = "JunkQuadLeg", parent = 1, cell = { x = 1, y = 0, z = 0 }, face = 4 },
		{ id = "JunkQuadLeg", parent = 1, cell = { x = -1, y = 0, z = 0 }, face = 3 },
		{ id = "JunkFrame", parent = 1, cell = { x = 0, y = 1, z = 0 }, face = 1 },
		{ id = "JunkPlate", parent = 1, cell = { x = 0, y = 0, z = -1 }, face = 5 },
		{ id = "JunkPlate", parent = 1, cell = { x = 0, y = 0, z = 1 }, face = 6 },
		{ id = "JunkMortar", parent = 4, cell = { x = 0, y = 2, z = 0 }, face = 1 },
		{ id = "JunkFrame", parent = 4, cell = { x = 0, y = 1, z = 1 }, face = 6 },
		{ id = "JunkMachineGun", parent = 8, cell = { x = 1, y = 1, z = 1 }, face = 4 },
		{ id = "JunkMissile", parent = 8, cell = { x = -1, y = 1, z = 1 }, face = 3, turn = 2 },
	},
	-- A walker that guards against flying mechs.
	{
		{ id = "JunkCpu" },
		{ id = "JunkFrame", parent = 1, cell = { x = 1, y = 0, z = 0 }, face = 4 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 0, z = 0 }, face = 3 },
		{ id = "JunkFrame", parent = 1, cell = { x = 0, y = 1, z = 0 }, face = 1 },
		{ id = "JunkPlate", parent = 1, cell = { x = 0, y = 0, z = -1 }, face = 5 },
		{ id = "JunkLeg", parent = 2, cell = { x = 1, y = -1, z = 0 }, face = 2 },
		{ id = "JunkLeg", parent = 3, cell = { x = -1, y = -1, z = 0 }, face = 2 },
		{ id = "JunkFlak", parent = 4, cell = { x = 1, y = 1, z = 0 }, face = 4 },
		{ id = "JunkCannon", parent = 4, cell = { x = -1, y = 1, z = 0 }, face = 3, turn = 2 },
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
