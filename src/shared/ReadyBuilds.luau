--!strict
-- The mechs that come ready made: every player can copy them from the archive, and bots drive them too. They are built on
-- the grid from Junk-Grade parts only, a part on the left is the mirror image of one on the right, and they are painted
-- with colors everyone has. Both fight up close, as Robocraft's melee robots did.
local BuildRules = require("./BuildRules")

local ReadyBuilds = {}

export type Ready = { id: string, name: string, build: BuildRules.Build }

-- The archive lists them under this maker. No player has the user ID 0.
ReadyBuilds.MAKER = "Mechyard"
ReadyBuilds.OWNER = 0

local function painted(coat: { number }, build: BuildRules.Build): BuildRules.Build
	for _, placed in build do
		placed.paint = coat
	end
	return build
end

ReadyBuilds.list = {
	-- A fast car with eight blades on its prow, in four rows over each other. They reach from low cars up to the chest of a
	-- mech on legs, so it doesn't just drive between the legs. Every blade sits on a cube of its own, so losing one part
	-- takes at most one blade. The wheels stand out wide, so it doesn't roll over.
	{
		id = "ready-buzzsaw",
		name = "Buzzsaw",
		build = painted({ 7, 3, 5 }, {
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
		}),
	},
	-- A walker with a broad, armored chest, four punching arms, two on each side, and thrusters to get close. It has no guns.
	{
		id = "ready-gorilla",
		name = "Gorilla",
		build = painted({ 3, 2, 4 }, {
			{ id = "CompactJunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1, grid = 10 },
			{ id = "CompactJunkCube", parent = 1, cell = { x = 1, y = -1, z = 0 }, face = 4 },
			{ id = "CompactJunkCube", parent = 1, cell = { x = -2, y = -1, z = 0 }, face = 3 },
			{ id = "CompactJunkFrame", parent = 1, cell = { x = -1, y = 1, z = 0 }, face = 1 },
			{ id = "CompactJunkFrame", parent = 4, cell = { x = 1, y = 2, z = 0 }, face = 4 },
			{ id = "CompactJunkFrame", parent = 4, cell = { x = -2, y = 1, z = 0 }, face = 3 },
			-- The head.
			{ id = "CompactJunkCube", parent = 4, cell = { x = 0, y = 3, z = -1 }, face = 1 },
			{ id = "CompactJunkCube", parent = 4, cell = { x = -1, y = 3, z = -1 }, face = 1 },
			{ id = "JunkLeg", parent = 2, cell = { x = 1, y = -2, z = 0 }, face = 2 },
			{ id = "JunkLeg", parent = 3, cell = { x = -2, y = -2, z = 0 }, face = 2 },
			{ id = "JunkFist", parent = 5, cell = { x = 3, y = 1, z = -2 }, face = 4 },
			{ id = "JunkFist", parent = 6, cell = { x = -4, y = 1, z = -2 }, face = 3 },
			{ id = "JunkFist", parent = 5, cell = { x = 3, y = 1, z = 1 }, face = 4 },
			{ id = "JunkFist", parent = 6, cell = { x = -4, y = 1, z = 1 }, face = 3 },
			-- Armor over the chest and the belly, and hunched shoulders. An arm swings past it.
			{ id = "CompactJunkCube", parent = 4, cell = { x = 0, y = 1, z = -2 }, face = 5 },
			{ id = "CompactJunkCube", parent = 4, cell = { x = -1, y = 1, z = -2 }, face = 5 },
			{ id = "CompactJunkCube", parent = 5, cell = { x = 1, y = 1, z = -2 }, face = 5 },
			{ id = "CompactJunkCube", parent = 6, cell = { x = -2, y = 1, z = -2 }, face = 5 },
			{ id = "CompactJunkCube", parent = 5, cell = { x = 2, y = 1, z = -2 }, face = 5 },
			{ id = "CompactJunkCube", parent = 6, cell = { x = -3, y = 1, z = -2 }, face = 5 },
			{ id = "CompactJunkCube", parent = 4, cell = { x = 0, y = 2, z = -2 }, face = 5 },
			{ id = "CompactJunkCube", parent = 4, cell = { x = -1, y = 2, z = -2 }, face = 5 },
			{ id = "CompactJunkCube", parent = 5, cell = { x = 1, y = 2, z = -2 }, face = 5 },
			{ id = "CompactJunkCube", parent = 6, cell = { x = -2, y = 2, z = -2 }, face = 5 },
			{ id = "CompactJunkCube", parent = 5, cell = { x = 2, y = 2, z = -2 }, face = 5 },
			{ id = "CompactJunkCube", parent = 6, cell = { x = -3, y = 2, z = -2 }, face = 5 },
			{ id = "CompactJunkCube", parent = 1, cell = { x = 0, y = -1, z = -2 }, face = 5 },
			{ id = "CompactJunkCube", parent = 1, cell = { x = -1, y = -1, z = -2 }, face = 5 },
			{ id = "CompactJunkCube", parent = 1, cell = { x = 0, y = 0, z = -2 }, face = 5 },
			{ id = "CompactJunkCube", parent = 1, cell = { x = -1, y = 0, z = -2 }, face = 5 },
			{ id = "CompactJunkCube", parent = 5, cell = { x = 1, y = 3, z = -1 }, face = 1 },
			{ id = "CompactJunkCube", parent = 6, cell = { x = -2, y = 3, z = -1 }, face = 1 },
			{ id = "CompactJunkCube", parent = 5, cell = { x = 2, y = 3, z = -1 }, face = 1 },
			{ id = "CompactJunkCube", parent = 6, cell = { x = -3, y = 3, z = -1 }, face = 1 },
			{ id = "CompactJunkCube", parent = 5, cell = { x = 1, y = 3, z = 0 }, face = 1 },
			{ id = "CompactJunkCube", parent = 6, cell = { x = -2, y = 3, z = 0 }, face = 1 },
			{ id = "CompactJunkCube", parent = 5, cell = { x = 2, y = 3, z = 0 }, face = 1 },
			{ id = "CompactJunkCube", parent = 6, cell = { x = -3, y = 3, z = 0 }, face = 1 },
			-- Thrusters on its back, so it catches other walkers.
			{ id = "JunkThruster", parent = 5, cell = { x = 1, y = 2, z = 1 }, face = 6 },
			{ id = "JunkThruster", parent = 6, cell = { x = -2, y = 2, z = 1 }, face = 6 },
		}),
	},
} :: { Ready }

-- The ready-made build with this ID, if there is one.
function ReadyBuilds.find(id: string): Ready?
	for _, ready in ReadyBuilds.list do
		if ready.id == id then
			return ready
		end
	end
	return nil
end

-- An archive list with the ready-made builds on top, as the server sends its entries. `entries` is what the server
-- answered, or nothing if it couldn't, so they show then too. Nobody counts their copies.
function ReadyBuilds.listed(entries: unknown): { unknown }
	local listed: { unknown } = {}
	for slot, ready in ReadyBuilds.list do
		table.insert(listed, {
			owner = ReadyBuilds.OWNER,
			ownerName = ReadyBuilds.MAKER,
			slot = slot,
			id = ready.id,
			name = ready.name,
			build = ready.build,
			copies = 0,
			hidden = false,
		})
	end
	if type(entries) == "table" then
		for _, entry in entries :: { unknown } do
			table.insert(listed, entry)
		end
	end
	return listed
end

return ReadyBuilds
