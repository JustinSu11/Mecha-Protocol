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
	JunkQuadLeg = { { name = "Radiator Leg" }, { name = "Boiler Leg" } },
	SalvageQuadLeg = { { name = "Shock Tower" }, { name = "Lattice Boom" } },
	StreetQuadLeg = { { name = "Dumpster" }, { name = "Front Steps" } },
	RiotQuadLeg = { { name = "Door Breaker" }, { name = "Picket Line" } },
	MilitaryQuadLeg = { { name = "Reactive Armor" }, { name = "Landing Craft" } },
	SiegeQuadLeg = { { name = "Portcullis" }, { name = "Forge Block" } },
	WarlordQuadLeg = { { name = "Nightstalker", set = "Night Raid" }, { name = "Ridgeback", set = "Beastmaster" } },
	ColossusQuadLeg = { { name = "Basalt Column", set = "Volcano" }, { name = "Hoplite", set = "Titan" } },
	CataclysmQuadLeg = { { name = "Backdraft", set = "Firestorm" }, { name = "Cyclone", set = "Hurricane" } },
	ExtinctionQuadLeg = { { name = "Rib Vault", set = "Fossil" }, { name = "Last Ember", set = "Ashfall" } },
	GodQuadLeg = { { name = "Daybreak", set = "Sunrise" }, { name = "Stone Tablets", set = "Final Judgment" } },
	ForbiddenQuadLeg = {
		{ name = "Broken Crown", set = "World's End" },
		{ name = "Blind Eye", set = "Event Horizon" },
	},
} :: { [string]: { Design } }

return Designs
