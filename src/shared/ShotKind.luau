--!strict
-- What a gun shoots, so that it sounds and looks like its name. Justin on 2026-12-24: "Some of our weapons are actual
-- bullets, where some of our weapons are energy and plasma. Their names should be pretty obvious as to which is which".
-- Which gun is which is Claude's choice, by its name, and by what its model has inside where the name doesn't say.
local Parts = require("./Parts")

local ShotKind = {}

-- A bullet is anything solid: shells, grenades, pellets, darts and rockets too. Energy is electricity, light and the
-- black hole. Plasma is burning gas: fire, lava, suns and an open reactor.
export type Kind = "Bullet" | "Energy" | "Plasma"

-- Every gun of these types. All others shoot bullets, except the ones by ID below.
local TYPES: { [string]: Kind } = { Railgun = "Energy", RepairBeam = "Energy" }

local GUNS: { [string]: Kind } = {
	-- Thunderhead and Thunderclap
	ColossusMachineGun = "Energy",
	GodScattergun = "Energy",
	-- Cloudbreaker runs on a storm in a glass ball, and Lightkeeper on the lens of a lighthouse
	ColossusFlak = "Energy",
	GodFlak = "Energy",
	-- Singularity Seed
	ForbiddenLauncher = "Energy",
	-- Stormchaser, and Seraph's Arrow, which is an arrow of light
	ColossusMissile = "Energy",
	GodMissile = "Energy",
	-- Thunderbird
	ColossusDrone = "Energy",
	-- Cataclysm Cannon has an open reactor, and World-Breaker a burning core
	CataclysmCannon = "Plasma",
	ForbiddenCannon = "Plasma",
	-- Firestorm and Fire Cage
	CataclysmMachineGun = "Plasma",
	CataclysmScattergun2 = "Plasma",
	-- Magma Pipe, Rift Vent with fire between its blades, and Sun Bell
	ColossusMortar2 = "Plasma",
	CataclysmMortar3 = "Plasma",
	GodMortar2 = "Plasma",
	-- Eruptor, Firebloom, Burning Cracks, Chorus of Suns and Splinter Sun
	ColossusLauncher = "Plasma",
	CataclysmLauncher = "Plasma",
	CataclysmLauncher2 = "Plasma",
	GodLauncher = "Plasma",
	ForbiddenLauncher3 = "Plasma",
	-- Meteor Shower, whose rounds circle a knot of fire, and Icarus with its star
	CataclysmFlak = "Plasma",
	ForbiddenFlak = "Plasma",
}
ShotKind.guns = GUNS

-- What the gun with this part ID shoots.
function ShotKind.of(id: string): Kind
	return GUNS[id] or TYPES[Parts.jobs[id] or ""] or "Bullet"
end

return ShotKind
