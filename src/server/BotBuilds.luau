--!strict
-- The mechs that bots drive, made only from Junk-Grade parts that a new player can own. No Roblox objects, so Lune can
-- test it. They are built on the grid, and a part on the left is the mirror image of one on the right. Bots also drive
-- the melee mechs in `ReadyBuilds`, which players can copy.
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
