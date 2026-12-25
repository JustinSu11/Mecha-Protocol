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
	half: number?,
	paint: { number }?,
	finish: number?,
	grid: number?,
}
export type Build = { Placed }

BotBuilds.list = {
	-- A walker with two machine guns.
	{
		{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1, grid = 10 },
		{ id = "JunkFrame", parent = 1, cell = { x = 1, y = 0, z = 0 }, face = 4 },
		{ id = "JunkFrame", parent = 1, cell = { x = -2, y = -1, z = 0 }, face = 3 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 1, z = 0 }, face = 1 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 0, z = -2 }, face = 5 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = -1, z = 1 }, face = 6 },
		{ id = "JunkLeg", parent = 2, cell = { x = 2, y = -2, z = 0 }, face = 2 },
		{ id = "JunkMachineGun", parent = 2, cell = { x = 3, y = -1, z = 0 }, face = 4 },
		{ id = "JunkLeg", parent = 3, cell = { x = -3, y = -2, z = 0 }, face = 2 },
		{ id = "JunkMachineGun", parent = 3, cell = { x = -4, y = -1, z = 0 }, face = 3, turn = 2 },
	},
	-- A walker that shoots from afar and punches up close.
	{
		{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1, grid = 10 },
		{ id = "JunkFrame", parent = 1, cell = { x = 1, y = 0, z = 0 }, face = 4 },
		{ id = "JunkFrame", parent = 1, cell = { x = -2, y = -1, z = 0 }, face = 3 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 1, z = 0 }, face = 1 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = -1, z = 1 }, face = 6 },
		{ id = "JunkLeg", parent = 2, cell = { x = 2, y = -2, z = 0 }, face = 2 },
		{ id = "JunkLeg", parent = 3, cell = { x = -3, y = -2, z = 0 }, face = 2 },
		{ id = "JunkCannon", parent = 4, cell = { x = 1, y = 2, z = 1 }, face = 4 },
		{ id = "JunkMachineGun", parent = 4, cell = { x = -2, y = 2, z = 0 }, face = 3, turn = 2 },
		{ id = "JunkFist", parent = 2, cell = { x = 3, y = 0, z = 0 }, face = 4 },
		{ id = "JunkFist", parent = 3, cell = { x = -4, y = 0, z = 0 }, face = 3 },
	},
	-- A car with two scatterguns.
	{
		{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1, grid = 10 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 0, z = -2 }, face = 5 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = -1, z = 1 }, face = 6 },
		{ id = "JunkScattergun", parent = 1, cell = { x = 1, y = 0, z = 0 }, face = 4 },
		{ id = "JunkScattergun", parent = 1, cell = { x = -2, y = -1, z = 0 }, face = 3, turn = 2 },
		{ id = "JunkFrame", parent = 2, cell = { x = 1, y = 0, z = -2 }, face = 4 },
		{ id = "JunkFrame", parent = 2, cell = { x = -2, y = -1, z = -2 }, face = 3 },
		{ id = "JunkFrame", parent = 3, cell = { x = 1, y = 0, z = 2 }, face = 4 },
		{ id = "JunkFrame", parent = 3, cell = { x = -2, y = -1, z = 2 }, face = 3 },
		{ id = "JunkWheel", parent = 6, cell = { x = 2, y = -2, z = -2 }, face = 2 },
		{ id = "JunkWheel", parent = 7, cell = { x = -3, y = -2, z = -2 }, face = 2 },
		{ id = "JunkWheel", parent = 8, cell = { x = 2, y = -2, z = 2 }, face = 2 },
		{ id = "JunkWheel", parent = 9, cell = { x = -3, y = -2, z = 2 }, face = 2 },
	},
	-- A tank.
	{
		{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1, grid = 10 },
		{ id = "JunkFrame", parent = 1, cell = { x = 1, y = 0, z = 0 }, face = 4 },
		{ id = "JunkFrame", parent = 1, cell = { x = -2, y = -1, z = 0 }, face = 3 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 1, z = 0 }, face = 1 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 0, z = -2 }, face = 5 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = -1, z = 1 }, face = 6 },
		{ id = "JunkTrack", parent = 2, cell = { x = 2, y = -2, z = 1 }, face = 2, half = 4 },
		{ id = "JunkTrack", parent = 3, cell = { x = -3, y = -2, z = 1 }, face = 2, half = 4 },
		{ id = "JunkCannon", parent = 4, cell = { x = 1, y = 2, z = 1 }, face = 4 },
		{ id = "JunkMachineGun", parent = 4, cell = { x = -2, y = 2, z = 0 }, face = 3, turn = 2 },
	},
	-- A spider with a splash launcher.
	{
		{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1, grid = 10 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 0, z = -2 }, face = 5 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = -1, z = 1 }, face = 6 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 1, z = 0 }, face = 1 },
		{ id = "JunkSpiderLeg", parent = 2, cell = { x = 1, y = -2, z = -3 }, face = 4 },
		{ id = "JunkSpiderLeg", parent = 2, cell = { x = -2, y = -2, z = -3 }, face = 3 },
		{ id = "JunkSpiderLeg", parent = 3, cell = { x = 1, y = -2, z = 2 }, face = 4 },
		{ id = "JunkSpiderLeg", parent = 3, cell = { x = -2, y = -2, z = 2 }, face = 3 },
		{ id = "JunkLauncher", parent = 4, cell = { x = 1, y = 2, z = 0 }, face = 4 },
		{ id = "JunkMachineGun", parent = 4, cell = { x = -2, y = 2, z = 0 }, face = 3, turn = 2 },
	},
	-- A hovercraft with two seekers.
	{
		{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1, grid = 10 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 0, z = -2 }, face = 5 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = -1, z = 1 }, face = 6 },
		{ id = "JunkSeeker", parent = 1, cell = { x = 1, y = 0, z = 0 }, face = 4 },
		{ id = "JunkSeeker", parent = 1, cell = { x = -2, y = -1, z = 0 }, face = 3, turn = 2 },
		{ id = "JunkHoverStabilizer", parent = 1, cell = { x = 0, y = 1, z = 0 }, face = 1 },
		{ id = "JunkFrame", parent = 2, cell = { x = 1, y = 0, z = -2 }, face = 4 },
		{ id = "JunkFrame", parent = 2, cell = { x = -2, y = -1, z = -2 }, face = 3 },
		{ id = "JunkFrame", parent = 3, cell = { x = 1, y = 0, z = 2 }, face = 4 },
		{ id = "JunkFrame", parent = 3, cell = { x = -2, y = -1, z = 2 }, face = 3 },
		{ id = "JunkHoverPad", parent = 7, cell = { x = 1, y = -2, z = -2 }, face = 2 },
		{ id = "JunkHoverPad", parent = 8, cell = { x = -3, y = -2, z = -2 }, face = 2 },
		{ id = "JunkHoverPad", parent = 9, cell = { x = 1, y = -2, z = 2 }, face = 2 },
		{ id = "JunkHoverPad", parent = 10, cell = { x = -3, y = -2, z = 2 }, face = 2 },
	},
	-- A car that rams, with a blade above its plow. Its top block is a light one, so the wheels can carry it all.
	{
		{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1, grid = 10 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 0, z = -2 }, face = 5 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = -1, z = 1 }, face = 6 },
		{ id = "LightJunkFrame", parent = 1, cell = { x = -1, y = 1, z = 0 }, face = 1 },
		{ id = "JunkFrame", parent = 2, cell = { x = 1, y = 0, z = -2 }, face = 4 },
		{ id = "JunkFrame", parent = 2, cell = { x = -2, y = -1, z = -2 }, face = 3 },
		{ id = "JunkRamPlate", parent = 2, cell = { x = -1, y = -1, z = -4 }, face = 5 },
		{ id = "JunkFrame", parent = 3, cell = { x = 1, y = 0, z = 2 }, face = 4 },
		{ id = "JunkFrame", parent = 3, cell = { x = -2, y = -1, z = 2 }, face = 3 },
		{ id = "JunkBlade", parent = 4, cell = { x = 0, y = 2, z = -2 }, face = 5 },
		{ id = "JunkWheel", parent = 5, cell = { x = 2, y = -2, z = -2 }, face = 2 },
		{ id = "JunkWheel", parent = 6, cell = { x = -3, y = -2, z = -2 }, face = 2 },
		{ id = "JunkWheel", parent = 8, cell = { x = 2, y = -2, z = 2 }, face = 2 },
		{ id = "JunkWheel", parent = 9, cell = { x = -3, y = -2, z = 2 }, face = 2 },
	},
	-- A sniper on reverse-joint legs.
	{
		{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1, grid = 10 },
		{ id = "JunkFrame", parent = 1, cell = { x = 1, y = 0, z = 0 }, face = 4 },
		{ id = "JunkFrame", parent = 1, cell = { x = -2, y = -1, z = 0 }, face = 3 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 1, z = 0 }, face = 1 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 0, z = -2 }, face = 5 },
		{ id = "JunkReverseLeg", parent = 2, cell = { x = 2, y = -2, z = 0 }, face = 2 },
		{ id = "JunkReverseLeg", parent = 3, cell = { x = -3, y = -2, z = 0 }, face = 2 },
		{ id = "JunkRailgun", parent = 4, cell = { x = 1, y = 2, z = 1 }, face = 4, half = 4 },
		{ id = "JunkMachineGun", parent = 4, cell = { x = -2, y = 2, z = 0 }, face = 3, turn = 2 },
	},
	-- A low artillery mech on quadruped legs. Its machine gun and missile sit on towers of cubes behind the legs, so they
	-- fire forward over them.
	{
		{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1, grid = 10 },
		{ id = "JunkQuadLeg", parent = 1, cell = { x = 1, y = -1, z = 0 }, face = 4 },
		{ id = "JunkQuadLeg", parent = 1, cell = { x = -2, y = -1, z = -1 }, face = 3 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 1, z = 0 }, face = 1 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 0, z = -2 }, face = 5 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = -1, z = 1 }, face = 6 },
		{ id = "JunkMortar", parent = 4, cell = { x = -1, y = 3, z = 0 }, face = 1 },
		{ id = "JunkFrame", parent = 4, cell = { x = -1, y = 1, z = 1 }, face = 6 },
		{ id = "JunkCube", parent = 8, cell = { x = 1, y = 1, z = 1 }, face = 4 },
		{ id = "JunkCube", parent = 8, cell = { x = -2, y = 1, z = 1 }, face = 3 },
		{ id = "JunkCube", parent = 8, cell = { x = 1, y = 2, z = 1 }, face = 1 },
		{ id = "JunkCube", parent = 8, cell = { x = -2, y = 2, z = 1 }, face = 1 },
		{ id = "JunkCube", parent = 11, cell = { x = 1, y = 3, z = 1 }, face = 1 },
		{ id = "JunkCube", parent = 12, cell = { x = -2, y = 3, z = 1 }, face = 1 },
		{ id = "JunkMachineGun", parent = 13, cell = { x = 2, y = 3, z = 2 }, face = 4 },
		{ id = "JunkMissile", parent = 14, cell = { x = -3, y = 3, z = 1 }, face = 3, turn = 2, half = 4 },
	},
	-- A walker that guards against flying mechs.
	{
		{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1, grid = 10 },
		{ id = "JunkFrame", parent = 1, cell = { x = 1, y = 0, z = 0 }, face = 4 },
		{ id = "JunkFrame", parent = 1, cell = { x = -2, y = -1, z = 0 }, face = 3 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 1, z = 0 }, face = 1 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 0, z = -2 }, face = 5 },
		{ id = "JunkLeg", parent = 2, cell = { x = 2, y = -2, z = 0 }, face = 2 },
		{ id = "JunkLeg", parent = 3, cell = { x = -3, y = -2, z = 0 }, face = 2 },
		{ id = "JunkFlak", parent = 4, cell = { x = 1, y = 2, z = 0 }, face = 4, half = 4 },
		{ id = "JunkCannon", parent = 4, cell = { x = -2, y = 2, z = 1 }, face = 3, turn = 2 },
	},
	-- A flyer on legs with two machine guns. Its four thrusters hang under its front and back blocks, so they push up, and
	-- it still flies after one is shot off.
	{
		{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1, grid = 10 },
		{ id = "JunkFrame", parent = 1, cell = { x = 1, y = 0, z = 0 }, face = 4 },
		{ id = "JunkFrame", parent = 1, cell = { x = -2, y = -1, z = 0 }, face = 3 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = 0, z = -2 }, face = 5 },
		{ id = "JunkFrame", parent = 1, cell = { x = -1, y = -1, z = 1 }, face = 6 },
		{ id = "JunkLeg", parent = 2, cell = { x = 2, y = -2, z = 0 }, face = 2 },
		{ id = "JunkMachineGun", parent = 2, cell = { x = 3, y = -1, z = 0 }, face = 4 },
		{ id = "JunkLeg", parent = 3, cell = { x = -3, y = -2, z = 0 }, face = 2 },
		{ id = "JunkMachineGun", parent = 3, cell = { x = -4, y = -1, z = 0 }, face = 3, turn = 2 },
		{ id = "JunkThruster", parent = 4, cell = { x = 0, y = -2, z = -2 }, face = 2 },
		{ id = "JunkThruster", parent = 4, cell = { x = -1, y = -2, z = -2 }, face = 2 },
		{ id = "JunkThruster", parent = 5, cell = { x = 0, y = -2, z = 2 }, face = 2 },
		{ id = "JunkThruster", parent = 5, cell = { x = -1, y = -2, z = 2 }, face = 2 },
	},
} :: { Build }

-- A melee mech with about twice the Power of the others, so it only comes once every player has a few fights behind them, as
-- the Gorilla in `ReadyBuilds` does. The Buzzsaw there has half as much Power again, too much for a bot among small mechs.
BotBuilds.strong = {
	-- A car with eight blades on its prow, in four rows over each other. They reach from low cars up to the chest of a mech on
	-- legs, so it doesn't just drive between the legs. Every blade sits on a cube of its own, so losing one part takes at
	-- most one blade. The wheels stand out wide, so it doesn't roll over.
	{
		{ id = "CompactJunkCube", cell = { x = -1, y = 0, z = 0 }, face = 1, grid = 10 },
		{ id = "CompactJunkCube", parent = 1, cell = { x = 0, y = 0, z = 0 }, face = 4 },
		{ id = "CompactJunkCube", parent = 1, cell = { x = -1, y = 0, z = -1 }, face = 5 },
		{ id = "CompactJunkCube", parent = 2, cell = { x = 0, y = 0, z = -1 }, face = 5 },
		{ id = "CompactJunkCube", parent = 3, cell = { x = -1, y = 0, z = -2 }, face = 5 },
		{ id = "CompactJunkCube", parent = 4, cell = { x = 0, y = 0, z = -2 }, face = 5 },
		{ id = "CompactJunkCube", parent = 5, cell = { x = -1, y = 0, z = -3 }, face = 5 },
		{ id = "CompactJunkCube", parent = 6, cell = { x = 0, y = 0, z = -3 }, face = 5 },
		{ id = "CompactJunkCube", parent = 1, cell = { x = -1, y = 0, z = 1 }, face = 6 },
		{ id = "CompactJunkCube", parent = 2, cell = { x = 0, y = 0, z = 1 }, face = 6 },
		{ id = "CompactJunkCube", parent = 9, cell = { x = -1, y = 0, z = 2 }, face = 6 },
		{ id = "CompactJunkCube", parent = 10, cell = { x = 0, y = 0, z = 2 }, face = 6 },
		-- Out to the sides, over the wheels.
		{ id = "CompactJunkCube", parent = 6, cell = { x = 1, y = 0, z = -2 }, face = 4 },
		{ id = "CompactJunkCube", parent = 5, cell = { x = -2, y = 0, z = -2 }, face = 3 },
		{ id = "CompactJunkCube", parent = 12, cell = { x = 1, y = 0, z = 2 }, face = 4 },
		{ id = "CompactJunkCube", parent = 11, cell = { x = -2, y = 0, z = 2 }, face = 3 },
		-- The prow: a wedge of cubes that carries the blades and still holds together when one of them breaks.
		{ id = "CompactJunkCube", parent = 8, cell = { x = 0, y = 1, z = -3 }, face = 1 },
		{ id = "CompactJunkCube", parent = 7, cell = { x = -1, y = 1, z = -3 }, face = 1 },
		{ id = "CompactJunkCube", parent = 17, cell = { x = 0, y = 2, z = -3 }, face = 1 },
		{ id = "CompactJunkCube", parent = 18, cell = { x = -1, y = 2, z = -3 }, face = 1 },
		{ id = "CompactJunkCube", parent = 19, cell = { x = 0, y = 3, z = -3 }, face = 1 },
		{ id = "CompactJunkCube", parent = 20, cell = { x = -1, y = 3, z = -3 }, face = 1 },
		{ id = "CompactJunkCube", parent = 21, cell = { x = 0, y = 4, z = -3 }, face = 1 },
		{ id = "CompactJunkCube", parent = 22, cell = { x = -1, y = 4, z = -3 }, face = 1 },
		{ id = "CompactJunkCube", parent = 23, cell = { x = 0, y = 5, z = -3 }, face = 1 },
		{ id = "CompactJunkCube", parent = 24, cell = { x = -1, y = 5, z = -3 }, face = 1 },
		{ id = "CompactJunkCube", parent = 25, cell = { x = 0, y = 6, z = -3 }, face = 1 },
		{ id = "CompactJunkCube", parent = 26, cell = { x = -1, y = 6, z = -3 }, face = 1 },
		{ id = "CompactJunkCube", parent = 6, cell = { x = 0, y = 1, z = -2 }, face = 1 },
		{ id = "CompactJunkCube", parent = 5, cell = { x = -1, y = 1, z = -2 }, face = 1 },
		{ id = "CompactJunkCube", parent = 29, cell = { x = 0, y = 2, z = -2 }, face = 1 },
		{ id = "CompactJunkCube", parent = 30, cell = { x = -1, y = 2, z = -2 }, face = 1 },
		{ id = "CompactJunkCube", parent = 31, cell = { x = 0, y = 3, z = -2 }, face = 1 },
		{ id = "CompactJunkCube", parent = 32, cell = { x = -1, y = 3, z = -2 }, face = 1 },
		{ id = "CompactJunkCube", parent = 33, cell = { x = 0, y = 4, z = -2 }, face = 1 },
		{ id = "CompactJunkCube", parent = 34, cell = { x = -1, y = 4, z = -2 }, face = 1 },
		{ id = "CompactJunkCube", parent = 4, cell = { x = 0, y = 1, z = -1 }, face = 1 },
		{ id = "CompactJunkCube", parent = 3, cell = { x = -1, y = 1, z = -1 }, face = 1 },
		{ id = "CompactJunkCube", parent = 37, cell = { x = 0, y = 2, z = -1 }, face = 1 },
		{ id = "CompactJunkCube", parent = 38, cell = { x = -1, y = 2, z = -1 }, face = 1 },
		{ id = "JunkWheel", parent = 13, cell = { x = 1, y = -1, z = -2 }, face = 2 },
		{ id = "JunkWheel", parent = 14, cell = { x = -2, y = -1, z = -2 }, face = 2 },
		{ id = "JunkWheel", parent = 15, cell = { x = 1, y = -1, z = 2 }, face = 2 },
		{ id = "JunkWheel", parent = 16, cell = { x = -2, y = -1, z = 2 }, face = 2 },
		-- Four rows of blades over each other.
		{ id = "JunkBlade", parent = 8, cell = { x = 0, y = 0, z = -4 }, face = 5 },
		{ id = "JunkBlade", parent = 7, cell = { x = -1, y = 0, z = -4 }, face = 5 },
		{ id = "JunkBlade", parent = 19, cell = { x = 0, y = 2, z = -4 }, face = 5 },
		{ id = "JunkBlade", parent = 20, cell = { x = -1, y = 2, z = -4 }, face = 5 },
		{ id = "JunkBlade", parent = 23, cell = { x = 0, y = 4, z = -4 }, face = 5 },
		{ id = "JunkBlade", parent = 24, cell = { x = -1, y = 4, z = -4 }, face = 5 },
		{ id = "JunkBlade", parent = 27, cell = { x = 0, y = 6, z = -4 }, face = 5 },
		{ id = "JunkBlade", parent = 28, cell = { x = -1, y = 6, z = -4 }, face = 5 },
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

-- A copy of a build with a random design for each part it has. Copies of one part on a mech keep the same design, so its
-- two legs match. `designs` is `Parts.designs`, and `random` gives numbers from 0 up to but not including 1.
function BotBuilds.varied(build: Build, designs: { [string]: { string } }, random: () -> number): Build
	local picked: { [string]: string } = {}
	local copy: Build = {}
	for index, placed in build do
		local all = designs[placed.id]
		local id = picked[placed.id] or all[math.floor(random() * #all) + 1]
		picked[placed.id] = id
		local part = table.clone(placed)
		part.id = id
		copy[index] = part
	end
	return copy
end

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
