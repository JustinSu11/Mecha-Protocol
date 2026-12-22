--!strict
-- The second and further designs of a part. All designs of a part have the same type, grade, style and stats: only the
-- name, the model and the set differ. Justin asked on 2026-12-22 for several designs in each grade.
--
-- How to add one, in the pull request that brings its mesh IDs:
-- 1. Take the ID of the first design, such as ColossusCannon, and add 2 or 3: ColossusCannon2. That is the name of its
--    build script in models/parts/, of its .glb and of its model in PartModels.
-- 2. Add its name to the list of the first design below. The second design is the first entry, the third the second.
-- 3. From grade 7 up, also give it a set of its grade from Sets.luau. The set must not have that type of part yet. Body
--    blocks have no grade and no set.
-- Crates, the shop, fusing, the inventory, the builder and the tester kit then have it. Saves store the ID, so never
-- remove a design or change the order.
local Designs = {}

-- `id` is only for a design that isn't called after the first one with a number.
export type Design = { name: string, set: string?, id: string? }

-- For example: ColossusCannon = { { name = "Second Cannon", set = "Titan" }, { name = "Third Cannon", set = "Glacier" } },
Designs.list = {
	-- The looks of the big body block. Until 2026-12-22 they were parts with a grade, so they keep those IDs. Justin took
	-- the grades off all body blocks, so any of them is free and as strong as the others.
	JunkFrame = {
		{ name = "Patched Frame", id = "SalvageFrame" },
		{ name = "Roll Cage", id = "StreetFrame" },
		{ name = "Barricade Frame", id = "RiotFrame" },
		{ name = "Steel Core", id = "MilitaryFrame" },
		{ name = "Bunker Block", id = "SiegeFrame" },
		{ name = "Iron Throne", id = "WarlordFrame" },
		{ name = "Colossus Core", id = "ColossusFrame" },
		{ name = "Faultline Frame", id = "CataclysmFrame" },
		{ name = "Fossil Frame", id = "ExtinctionFrame" },
		{ name = "Halo Frame", id = "GodFrame" },
		{ name = "Null Frame", id = "ForbiddenFrame" },
		-- 24 more, which Justin approved on 2026-12-22.
		{ name = "Crusher Bale", id = "JunkFrame2" },
		{ name = "Broken Crate", id = "JunkFrame3" },
		{ name = "Freight Block", id = "SalvageFrame2" },
		{ name = "Strongbox Block", id = "SalvageFrame3" },
		{ name = "Muscle Block", id = "StreetFrame2" },
		{ name = "Arrow Block", id = "StreetFrame3" },
		{ name = "Shield Block", id = "RiotFrame2" },
		{ name = "Zipper Block", id = "RiotFrame3" },
		{ name = "Reactive Block", id = "MilitaryFrame2" },
		{ name = "Glacis Block", id = "MilitaryFrame3" },
		{ name = "Castle Gate", id = "SiegeFrame2" },
		{ name = "Lockstone", id = "SiegeFrame3" },
		{ name = "Ivory Guard", id = "WarlordFrame2" },
		{ name = "Claw Mark Block", id = "WarlordFrame3" },
		{ name = "Basalt Block", id = "ColossusFrame2" },
		{ name = "Split Sky", id = "ColossusFrame3" },
		{ name = "Storm Eye Block", id = "CataclysmFrame2" },
		{ name = "Warning Block", id = "CataclysmFrame3" },
		{ name = "Drift Ice Block", id = "ExtinctionFrame2" },
		{ name = "Scythe Block", id = "ExtinctionFrame3" },
		{ name = "Golden Doors", id = "GodFrame2" },
		{ name = "First Light Block", id = "GodFrame3" },
		{ name = "Night Jaws", id = "ForbiddenFrame2" },
		{ name = "Last Minute", id = "ForbiddenFrame3" },
	},
} :: { [string]: { Design } }

return Designs
