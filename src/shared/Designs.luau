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
	JunkLeg = { { name = "Downspout" }, { name = "Odd Boot" } },
	SalvageLeg = { { name = "Tow Truck" }, { name = "Toolbox Leg" } },
	StreetLeg = { { name = "Coilover" }, { name = "Fire Shutter" } },
	RiotLeg = { { name = "Nightstick" }, { name = "Shield Wall" } },
	MilitaryLeg = { { name = "Puttee" }, { name = "Field Splint" } },
	SiegeLeg = { { name = "Trebuchet" }, { name = "Double Barrel" } },
	WarlordLeg = { { name = "Cutthroat", set = "Night Raid" }, { name = "Standard Bearer", set = "Red Banner" } },
	ColossusLeg = { { name = "Storm Pillar", set = "Thunderhead" }, { name = "Caldera", set = "Volcano" } },
	CataclysmLeg = { { name = "Breakwater", set = "Hurricane" }, { name = "Fire Dancer", set = "Firestorm" } },
	ExtinctionLeg = { { name = "Permafrost", set = "Ice Age" }, { name = "Bare Bones", set = "Reaper" } },
	GodLeg = { { name = "Pillar of Law", set = "Sunrise" }, { name = "Gatekeeper", set = "Heaven's Gate" } },
	ForbiddenLeg = { { name = "Last Second", set = "Zero Hour" }, { name = "Collapsed Star", set = "Event Horizon" } },
} :: { [string]: { Design } }

return Designs
