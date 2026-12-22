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
	JunkScattergun = {
		{ name = "Boiler Trio" },
		{ name = "Box Blaster" },
	},
	SalvageScattergun = {
		{ name = "Twin Horns" },
		{ name = "Crank Funnel" },
	},
	StreetScattergun = {
		{ name = "Step Cone" },
		{ name = "Alley Twins" },
	},
	RiotScattergun = {
		{ name = "Pan Breaker" },
		{ name = "Triple Warning" },
	},
	MilitaryScattergun = {
		{ name = "Wedge Gun" },
		{ name = "Cage Gun" },
	},
	SiegeScattergun = {
		{ name = "Ram Barrels" },
		{ name = "Shield Howitzer" },
	},
	WarlordScattergun = {
		{ name = "Tusk Drum", set = "Elephant Guard" },
		{ name = "Midnight Drum", set = "Night Raid" },
	},
	ColossusScattergun = {
		{ name = "Titan's Trumpet", set = "Titan" },
		{ name = "Icebreaker", set = "Glacier" },
	},
	CataclysmScattergun = {
		{ name = "Fire Cage", set = "Firestorm" },
		{ name = "Fallout Saucer", set = "Doomsday" },
	},
	ExtinctionScattergun = {
		{ name = "Skystone", set = "Meteor" },
		{ name = "Harvest Hook", set = "Reaper" },
	},
	GodScattergun = {
		{ name = "Six Petals", set = "Seraph" },
		{ name = "Four Halos", set = "Pilgrim" },
	},
	ForbiddenScattergun = {
		{ name = "Second Beak", set = "Nightmare" },
		{ name = "Broken Orbit", set = "World's End" },
	},
	JunkRailgun = {
		{ name = "Tank Shocker" },
		{ name = "Four Pipe" },
	},
	SalvageRailgun = {
		{ name = "Twin Cell" },
		{ name = "Lattice Rail" },
	},
	StreetRailgun = {
		{ name = "Open Hand" },
		{ name = "Bow Runner" },
	},
	RiotRailgun = {
		{ name = "Flat Edge" },
		{ name = "Star Vane" },
	},
	MilitaryRailgun = {
		{ name = "Revolver Rail" },
		{ name = "Tray Rail" },
	},
	SiegeRailgun = {
		{ name = "Telescope Rail" },
		{ name = "Bridge Rail" },
	},
	WarlordRailgun = {
		{ name = "Hook Pincer", set = "Beastmaster" },
		{ name = "Hooded Tusk", set = "Elephant Guard" },
	},
	ColossusRailgun = {
		{ name = "Storm Column", set = "Thunderhead" },
		{ name = "Four Towers", set = "Titan" },
	},
	CataclysmRailgun = {
		{ name = "Cracked Rail", set = "Faultline" },
		{ name = "Quake Screw", set = "Earthquake" },
	},
	ExtinctionRailgun = {
		{ name = "Ice Needles", set = "Ice Age" },
		{ name = "Comet Trail", set = "Meteor" },
	},
	GodRailgun = {
		{ name = "Eight Rays", set = "Sunrise" },
		{ name = "Verdict Blade", set = "Final Judgment" },
	},
	ForbiddenRailgun = {
		{ name = "Missing Pieces", set = "Forbidden Knowledge" },
		{ name = "Stopped Clock", set = "Zero Hour" },
	},
} :: { [string]: { Design } }

return Designs
