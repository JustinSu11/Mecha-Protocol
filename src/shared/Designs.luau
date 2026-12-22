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
	JunkSpiderLeg = { { name = "Exhaust Crawler" }, { name = "Fender Crawler" } },
	SalvageSpiderLeg = { { name = "Forklift Crawler" }, { name = "Backhoe Crawler" } },
	StreetSpiderLeg = { { name = "Billboard Crawler" }, { name = "Hubcap Crawler" } },
	RiotSpiderLeg = { { name = "Truncheon" }, { name = "Riot Visor" } },
	MilitarySpiderLeg = { { name = "Tread Crawler" }, { name = "Bayonet Crawler" } },
	SiegeSpiderLeg = { { name = "Mortar Crawler" }, { name = "Trebuchet Crawler" } },
	WarlordSpiderLeg = { { name = "Blood Fang", set = "Blood Throne" }, { name = "Night Heron", set = "Night Raid" } },
	ColossusSpiderLeg = { { name = "Cumulus", set = "Thunderhead" }, { name = "Ice Shelf", set = "Glacier" } },
	CataclysmSpiderLeg = { { name = "Tidal Crawler", set = "Hurricane" }, { name = "Rift Crawler", set = "Faultline" } },
	ExtinctionSpiderLeg = { { name = "Icicle Crawler", set = "Ice Age" }, { name = "Impact Crawler", set = "Meteor" } },
	GodSpiderLeg = { { name = "Choir Crawler", set = "Heaven's Gate" }, { name = "Verdict", set = "Final Judgment" } },
	ForbiddenSpiderLeg = { { name = "Doomjaw", set = "World's End" }, { name = "Singularity", set = "Event Horizon" } },
	JunkArchSpiderLeg = { { name = "Drainpipe" }, { name = "Trolley Strider" } },
	SalvageArchSpiderLeg = { { name = "Jib Strider" }, { name = "Dig Arm" } },
	StreetArchSpiderLeg = { { name = "Market Awning" }, { name = "Street Lamp" } },
	RiotArchSpiderLeg = { { name = "Long Baton" }, { name = "Phalanx" } },
	MilitaryArchSpiderLeg = { { name = "Caterpillar" }, { name = "Ammo Strider" } },
	SiegeArchSpiderLeg = { { name = "Road Roller" }, { name = "Girder Strider" } },
	WarlordArchSpiderLeg = {
		{ name = "Lion Rider", set = "Beastmaster" },
		{ name = "War Tusk", set = "Elephant Guard" },
	},
	ColossusArchSpiderLeg = { { name = "Ziggurat", set = "Titan" }, { name = "Caldera Strider", set = "Volcano" } },
	CataclysmArchSpiderLeg = { { name = "Wildfire", set = "Firestorm" }, { name = "Twister", set = "Hurricane" } },
	ExtinctionArchSpiderLeg = { { name = "Whale Fall", set = "Fossil" }, { name = "Glacier Spider", set = "Ice Age" } },
	GodArchSpiderLeg = { { name = "Open Hand", set = "Pilgrim" }, { name = "Archangel", set = "Heaven's Gate" } },
	ForbiddenArchSpiderLeg = {
		{ name = "Eleventh Hour", set = "Zero Hour" },
		{ name = "Banned Verse", set = "Forbidden Knowledge" },
	},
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
	JunkLauncher = {
		{ name = "Oil Drums" },
		{ name = "Sewer Pipe" },
	},
	SalvageLauncher = {
		{ name = "Coil Drum" },
		{ name = "Three Pipes" },
	},
	StreetLauncher = {
		{ name = "Door Buster" },
		{ name = "Eight Corners" },
	},
	RiotLauncher = {
		{ name = "Slide Gasser" },
		{ name = "See-Through" },
	},
	MilitaryLauncher = {
		{ name = "Snail Drum" },
		{ name = "Field Clip" },
	},
	SiegeLauncher = {
		{ name = "Steel Block" },
		{ name = "Three Rods" },
	},
	WarlordLauncher = {
		{ name = "Throne Bombard", set = "Blood Throne" },
		{ name = "Beast Drums", set = "Beastmaster" },
	},
	ColossusLauncher = {
		{ name = "Pillar Drum", set = "Titan" },
		{ name = "Frost Wheel", set = "Glacier" },
	},
	CataclysmLauncher = {
		{ name = "Burning Cracks", set = "Faultline" },
		{ name = "Doomsday Wheel", set = "Doomsday" },
	},
	ExtinctionLauncher = {
		{ name = "Ice Shards", set = "Ice Age" },
		{ name = "Twin Scythes", set = "Reaper" },
	},
	GodLauncher = {
		{ name = "White Gates", set = "Heaven's Gate" },
		{ name = "Feather Ring", set = "Seraph" },
	},
	ForbiddenLauncher = {
		{ name = "Green Jaws", set = "Nightmare" },
		{ name = "Splinter Sun", set = "World's End" },
	},
} :: { [string]: { Design } }

return Designs
