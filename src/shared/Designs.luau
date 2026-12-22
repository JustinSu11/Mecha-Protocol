--!strict
-- The second and further designs of a part. All designs of a part have the same type, grade, style and stats: only the
-- name, the model and the set differ. Justin asked on 2026-12-22 for several designs in each grade.
--
-- How to add one, in the pull request that brings its mesh IDs:
-- 1. Take the ID of the first design, such as ColossusCannon, and add 2 or 3: ColossusCannon2. That is the name of its
--    build script in models/parts/, of its .glb and of its model in PartModels.
-- 2. Add its name to the list of the first design below. The second design is the first entry, the third the second.
-- 3. From grade 7 up, also give it a set of its grade from Sets.luau. The set must not have that type of part yet.
-- Crates, the shop, fusing, the inventory, the builder and the tester kit then have it. Saves store the ID, so never
-- remove a design or change the order.
local Designs = {}

export type Design = { name: string, set: string? }

-- For example: ColossusCannon = { { name = "Second Cannon", set = "Titan" }, { name = "Third Cannon", set = "Glacier" } },
Designs.list = {
	JunkFrame = { { name = "Crusher Bale" }, { name = "Broken Crate" } },
	SalvageFrame = { { name = "Freight Block" }, { name = "Strongbox Block" } },
	StreetFrame = { { name = "Muscle Block" }, { name = "Arrow Block" } },
	RiotFrame = { { name = "Shield Block" }, { name = "Zipper Block" } },
	MilitaryFrame = { { name = "Reactive Block" }, { name = "Glacis Block" } },
	SiegeFrame = { { name = "Castle Gate" }, { name = "Lockstone" } },
	WarlordFrame = {
		{ name = "Ivory Guard", set = "Elephant Guard" },
		{ name = "Claw Mark Block", set = "Beastmaster" },
	},
	ColossusFrame = { { name = "Basalt Block", set = "Living Mountain" }, { name = "Split Sky", set = "Thunderhead" } },
	CataclysmFrame = { { name = "Storm Eye Block", set = "Hurricane" }, { name = "Warning Block", set = "Doomsday" } },
	ExtinctionFrame = { { name = "Drift Ice Block", set = "Ice Age" }, { name = "Scythe Block", set = "Reaper" } },
	GodFrame = { { name = "Golden Doors", set = "Heaven's Gate" }, { name = "First Light Block", set = "Sunrise" } },
	ForbiddenFrame = { { name = "Night Jaws", set = "Nightmare" }, { name = "Last Minute", set = "Zero Hour" } },
} :: { [string]: { Design } }

return Designs
