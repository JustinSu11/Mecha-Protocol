--!strict
-- The second and further designs of a part. All designs of a part have the same type, grade, style and stats: only the
-- name, the model and the set differ, and in the types under `Designs.twists` also how they fire. Justin asked on
-- 2026-12-22 for several designs in each grade.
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

-- Small hits on up to `count` more parts of a mech that a burst damages, within `reach` studs of where it landed. Each
-- deals this share of what the burst dealt.
export type Splinters = { count: number, share: number, reach: number }

-- A passive, and what it changes about the gun of the first design. `reload`, `damage` and `burst` are how many times as
-- much as the first design's, so they follow when those numbers change. `direct` is how many times its damage a shot
-- deals to the mech it lands on.
export type Twist = {
	passive: string,
	reload: number?,
	damage: number?,
	burst: number?,
	direct: number?,
	splinters: Splinters?,
}

-- What the second and the third design do differently, in every grade. Justin asked on 2026-12-28 for a passive on parts
-- that only differed by look. These two and their numbers are Claude's choice, from a simulation.
Designs.twists = {
	Launcher = {
		{ passive = "Direct hit", direct = 1.4, reload = 1.4, burst = 1 / 3 },
		{ passive = "Splinters", damage = 0.9, splinters = { count = 3, share = 0.08, reach = 30 } },
	},
} :: { [string]: { Twist } }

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
	StreetArchSpiderLeg = { { name = "Market Awning" }, { name = "Nitro Strider" } },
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
	SalvageLeg = { { name = "Leaf Spring" }, { name = "Toolbox Leg" } },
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
	WarlordReverseLeg = { { name = "Royal Elephant", set = "Elephant Guard" } },
	JunkScattergun = {
		{ name = "Boiler Pump" },
		{ name = "Four Drainpipes" },
	},
	SalvageScattergun = {
		{ name = "Twin Horns" },
		{ name = "Duck Bill" },
	},
	StreetScattergun = {
		{ name = "Rail Rider" },
		{ name = "Alley Twins" },
	},
	RiotScattergun = {
		{ name = "Pan Breaker" },
		{ name = "Last Warning" },
	},
	MilitaryScattergun = {
		{ name = "Wedge Gun" },
		{ name = "Cage Gun" },
	},
	SiegeScattergun = {
		{ name = "Door Knocker" },
		{ name = "Shield Pump" },
	},
	WarlordScattergun = {
		{ name = "Tusk Drums", set = "Elephant Guard" },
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
		{ name = "Three Halos", set = "Pilgrim" },
	},
	ForbiddenScattergun = {
		{ name = "Second Beak", set = "Nightmare" },
		{ name = "Broken Orbit", set = "World's End" },
	},
	ForbiddenEmp = { { name = "Dragonstorm", set = "Event Horizon" } },
	ForbiddenBlink = { { name = "Absolute Zero", set = "Zero Hour" } },
	ForbiddenShield = { { name = "The Other Side", set = "Nightmare" } },
	ForbiddenWheel = { { name = "Slow Burn", set = "World's End" } },
	ForbiddenThruster = { { name = "Dead Star", set = "Event Horizon" } },
	ForbiddenRamPlate = { { name = "Dead Stop", set = "Zero Hour" } },
	JunkRailgun = {
		{ name = "Tank Shocker" },
		{ name = "Four Pipe" },
	},
	SalvageRailgun = {
		{ name = "Twin Cell" },
		{ name = "Lattice Rail" },
	},
	StreetRailgun = {
		{ name = "Long Fingers" },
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
		{ name = "Six Scythes", set = "Reaper" },
	},
	GodLauncher = {
		{ name = "White Gates", set = "Heaven's Gate" },
		{ name = "Feather Ring", set = "Seraph" },
	},
	ForbiddenLauncher = {
		{ name = "Green Jaws", set = "Nightmare" },
		{ name = "Splinter Sun", set = "World's End" },
	},
	JunkMortar = {
		{ name = "Boiler Shot" },
		{ name = "Drain Lobber" },
	},
	SalvageMortar = {
		{ name = "Organ Grinder" },
		{ name = "Muffler Rack" },
	},
	StreetMortar = {
		{ name = "Rooftop Drum" },
		{ name = "Curb Jumper" },
	},
	RiotMortar = {
		{ name = "Crowd Drummer" },
		{ name = "Kettle Drum" },
	},
	MilitaryMortar = {
		{ name = "Dug In" },
		{ name = "Long Arm" },
	},
	SiegeMortar = {
		{ name = "Belfry" },
		{ name = "Stone Thrower" },
	},
	WarlordMortar = {
		{ name = "Three Banners", set = "Red Banner" },
		{ name = "Raid Bells", set = "Night Raid" },
	},
	ColossusMortar = {
		{ name = "Magma Pipe", set = "Volcano" },
		{ name = "Titan's Grip", set = "Titan" },
	},
	CataclysmMortar = {
		{ name = "Second Tremor", set = "Earthquake" },
		{ name = "Rift Vent", set = "Faultline" },
	},
	ExtinctionMortar = {
		{ name = "Crater Maker", set = "Meteor" },
		{ name = "Old Bones", set = "Fossil" },
	},
	GodMortar = {
		{ name = "Sun Bell", set = "Final Judgment" },
		{ name = "The Gavel", set = "Heaven's Gate" },
	},
	ForbiddenMortar = {
		{ name = "Three Moons", set = "Event Horizon" },
		{ name = "Unsaid", set = "Forbidden Knowledge" },
	},
} :: { [string]: { Design } }

return Designs
