--!strict
-- Every mech part and its stats. Sizes are in studs: width, height, depth.
-- A part joins its parent at its mount, and other parts join it at its snaps.
local Chassis = require("./Chassis")
local Designs = require("./Designs")
local Grades = require("./Grades")
local Styles = require("./Styles")

local Parts = {}

export type Face = "Top" | "Bottom" | "Left" | "Right" | "Front" | "Back"
-- `shift` moves the point sideways from the middle of the face, from -1 (left edge) to 1 (right edge).
export type Point = { face: Face, shift: number }
-- A slope rises from its front to its back. An inner corner is a slope that also rises to its right, and a corner one
-- that rises only where its back and right meet. A pyramid rises from every side to a point in the middle.
-- A rod is a thin bar, an elbow a bar that bends from its bottom to its back, and a hub has an arm to every side.
export type Shape =
	"Slope"
	| "Corner"
	| "InnerCorner"
	| "Pyramid"
	| "Point"
	| "CutCorner"
	| "RoundSlope"
	| "RoundCorner"
	| "RoundInner"
	| "HollowSlope"
	| "HollowCorner"
	| "HollowInner"
	| "Cone"
	| "Rod"
	| "Elbow"
	| "Hub"
export type Kind = "Structure" | "Movement" | "Weapon" | "Utility"
-- Damage for each shot, seconds between shots, and range in studs. A `punch` only swings when a mech is in range.
-- With a `charge`, the trigger has to be held on a target for that many seconds before each shot. A missile launcher
-- (`fly`) does it once and then fires for as long as the trigger stays held.
-- With `pellets`, every shot is that many hits of `damage` each, up to `spread` degrees off the aim.
-- With a `splash`, a shot also damages every part within that many studs of where it lands.
-- With `flak`, it bursts over that many studs as soon as it comes that close to a mech that is off the ground.
-- With `seek`, a shot that would miss turns onto the enemy mech nearest to the aim, up to that many degrees off it.
-- With `fly`, the shot is a missile that takes time to get there, at that many studs a second, and chases its mech.
-- With `mend`, it harms nothing: `damage` is the health it gives back to the squadmate it hits.
-- With a `lob`, it comes down on the aimed spot from above, that many seconds after it was fired.
-- `energy` is what one shot takes from the mech's pool of 100. A set of `full` guns of one kind fires as fast as that kind
-- ever does, and `alone` is the share of that pace that a single one reaches.
export type Gun = {
	damage: number,
	cooldown: number,
	range: number,
	punch: boolean?,
	charge: number?,
	pellets: number?,
	spread: number?,
	splash: number?,
	lob: number?,
	flak: number?,
	seek: number?,
	fly: number?,
	mend: boolean?,
	energy: number,
	alone: number,
	full: number,
	-- Railguns only: how many more parts a shot goes through after it breaks one, with the damage it has left.
	pierce: number?,
	-- Into how many more parts, joined to the one it broke, the damage goes on that is left after a hit. Lost without it.
	carries: number?,
	-- From the passive of a second or third design, see `Designs.twists`.
	direct: number?,
	splinters: Designs.Splinters?,
}
-- What a part does when its pilot presses the ability key. `wait` is the seconds until it works again, and `far` how
-- many studs it reaches: the jump of a blink, or the radius of an EMP. `lasts` is how long an EMP jams weapons. A cloak
-- hides its mech for `lasts` seconds with full weapon energy, and `far` is from how close others see it shimmer.
export type Ability = { name: "Blink" | "Emp" | "Cloak", wait: number, far: number, lasts: number? }
-- How a leg with wheels in its foot moves while it skates. The numbers mean the same as the ones it has for walking.
export type Skate = { speed: number, hold: number, climb: number }
export type Part = {
	name: string,
	kind: Kind,
	grade: number,
	power: number,
	health: number,
	weight: number,
	size: { number },
	-- Movement parts only: top speed in studs per second, and how much weight it carries without slowing down.
	speed: number?,
	carry: number?,
	-- Parts made for hitting: damage per stud per second of a collision, and the share of it they take themselves.
	impact: number?,
	recoil: number?,
	-- Blades only: damage each time it cuts, for as long as it touches an enemy. See `Saw`.
	cut: number?,
	gun: Gun?,
	ability: Ability?,
	-- Thrusters only: how hard it pushes in the direction it faces.
	thrust: number?,
	-- Movement parts only: the share of its speed it keeps on a 45 degree slope. All of it without one.
	climb: number?,
	-- Legs only: how high it jumps with the jump key, in studs, and for how many seconds it then hovers.
	jump: number?,
	float: number?,
	-- Legs only: what changes while they skate.
	skate: Skate?,
	-- Movement parts only: how hard it holds its ground when something pushes the mech, where 1 is usual.
	firm: number?,
	-- Movement parts only: too heavy to jump. Only thrusters lift a mech that has one.
	heavy: boolean?,
	-- Movement parts only: as long as half of these are left, they also carry what the lost ones did.
	shares: boolean?,
	-- Rotors and wings only: how well a mech on these holds its course, where 1 is as well as on legs.
	hold: number?,
	-- Rotors and wings only: lifts as much weight as it carries, so the mech flies.
	lifts: boolean?,
	-- Shaped chassis pieces only, like Robocraft's: which shape it has. Only its mount and its snaps hold other parts.
	shape: Shape?,
	-- The share of a spin that is left with this part on. Only one counts.
	steady: number?,
	-- Shields only: how much damage it soaks up for the whole mech. Extra ones on a mech add less, see Damage.shieldOf.
	shield: number?,
	mount: Face?,
	-- How far up its side a part with a side mount is joined, from -1 (bottom edge) to 1 (top edge).
	mountHeight: number?,
	-- Drones only: it floats this many studs off the snap it is on, and aims all the way around.
	gap: number?,
	-- As how many parts it counts toward the part limit. One without this.
	counts: number?,
	snaps: { Point },
}

local function at(face: Face, shift: number?): Point
	return { face = face, shift = shift or 0 }
end

-- The Junk-Grade parts. The higher grades are made from these below.
local list: { [string]: Part } = {
	-- The body blocks. Chassis has their Power, health and weight, which are filled in below for each kind of block.
	-- This one is two cells each way.
	JunkFrame = {
		name = "Big Cube",
		kind = "Structure",
		grade = 1,
		power = 0,
		health = 0,
		weight = 0,
		size = { 20, 20, 20 },
		mount = "Bottom",
		snaps = { at("Top"), at("Left"), at("Right"), at("Front"), at("Back"), at("Bottom") },
	},
	-- One grid cell of body, like Robocraft's cubes.
	JunkCube = {
		name = "Cube",
		kind = "Structure",
		grade = 1,
		power = 0,
		health = 0,
		weight = 0,
		size = { 10, 10, 10 },
		mount = "Bottom",
		snaps = { at("Top"), at("Left"), at("Right"), at("Front"), at("Back") },
	},
	-- Shaped cubes, like Robocraft's corners, inners and pyramids, so a body can have slopes and points.
	JunkSlope = {
		name = "Slope",
		kind = "Structure",
		grade = 1,
		power = 0,
		health = 0,
		weight = 0,
		size = { 10, 10, 10 },
		mount = "Bottom",
		shape = "Slope",
		snaps = { at("Back"), at("Left"), at("Right") },
	},
	JunkCorner = {
		name = "Corner",
		kind = "Structure",
		grade = 1,
		power = 0,
		health = 0,
		weight = 0,
		size = { 10, 10, 10 },
		mount = "Bottom",
		shape = "Corner",
		snaps = { at("Back"), at("Right") },
	},
	JunkInnerCorner = {
		name = "Inner Corner",
		kind = "Structure",
		grade = 1,
		power = 0,
		health = 0,
		weight = 0,
		size = { 10, 10, 10 },
		mount = "Bottom",
		shape = "InnerCorner",
		snaps = { at("Back"), at("Right"), at("Left"), at("Front") },
	},
	JunkPyramid = {
		name = "Pyramid",
		kind = "Structure",
		grade = 1,
		power = 0,
		health = 0,
		weight = 0,
		size = { 10, 10, 10 },
		mount = "Bottom",
		shape = "Pyramid",
		snaps = {},
	},
	-- The rest of Robocraft's chassis shapes. Each is highest at its back right.
	JunkPoint = {
		name = "Point",
		kind = "Structure",
		grade = 1,
		power = 0,
		health = 0,
		weight = 0,
		size = { 10, 10, 10 },
		mount = "Bottom",
		shape = "Point",
		snaps = { at("Back"), at("Right") },
	},
	JunkCutCorner = {
		name = "Cut Corner",
		kind = "Structure",
		grade = 1,
		power = 0,
		health = 0,
		weight = 0,
		size = { 10, 10, 10 },
		mount = "Bottom",
		shape = "CutCorner",
		snaps = { at("Top"), at("Back"), at("Right"), at("Left"), at("Front") },
	},
	JunkRoundSlope = {
		name = "Round Slope",
		kind = "Structure",
		grade = 1,
		power = 0,
		health = 0,
		weight = 0,
		size = { 10, 10, 10 },
		mount = "Bottom",
		shape = "RoundSlope",
		snaps = { at("Back"), at("Left"), at("Right") },
	},
	JunkRoundCorner = {
		name = "Round Corner",
		kind = "Structure",
		grade = 1,
		power = 0,
		health = 0,
		weight = 0,
		size = { 10, 10, 10 },
		mount = "Bottom",
		shape = "RoundCorner",
		snaps = { at("Back"), at("Right") },
	},
	JunkRoundInner = {
		name = "Round Inner Corner",
		kind = "Structure",
		grade = 1,
		power = 0,
		health = 0,
		weight = 0,
		size = { 10, 10, 10 },
		mount = "Bottom",
		shape = "RoundInner",
		snaps = { at("Top"), at("Back"), at("Right"), at("Left"), at("Front") },
	},
	JunkHollowSlope = {
		name = "Hollow Slope",
		kind = "Structure",
		grade = 1,
		power = 0,
		health = 0,
		weight = 0,
		size = { 10, 10, 10 },
		mount = "Bottom",
		shape = "HollowSlope",
		snaps = { at("Back"), at("Left"), at("Right") },
	},
	JunkHollowCorner = {
		name = "Hollow Corner",
		kind = "Structure",
		grade = 1,
		power = 0,
		health = 0,
		weight = 0,
		size = { 10, 10, 10 },
		mount = "Bottom",
		shape = "HollowCorner",
		snaps = { at("Back"), at("Right") },
	},
	JunkHollowInner = {
		name = "Hollow Inner Corner",
		kind = "Structure",
		grade = 1,
		power = 0,
		health = 0,
		weight = 0,
		size = { 10, 10, 10 },
		mount = "Bottom",
		shape = "HollowInner",
		snaps = { at("Top"), at("Back"), at("Right"), at("Left"), at("Front") },
	},
	JunkCone = {
		name = "Cone",
		kind = "Structure",
		grade = 1,
		power = 0,
		health = 0,
		weight = 0,
		size = { 10, 10, 10 },
		mount = "Bottom",
		shape = "Cone",
		snaps = { at("Back"), at("Right") },
	},
	-- Rods, like Robocraft's: thin and light, to reach a part that stands away from the body. For each cell they are long
	-- they have a cube's Power, nine tenths of its health and half its weight (Claude's choice). They hold at their ends.
	JunkShortRod = {
		name = "Scrap Short Rod",
		kind = "Structure",
		grade = 1,
		power = 10,
		health = 58,
		weight = 2,
		size = { 4, 20, 4 },
		mount = "Bottom",
		shape = "Rod",
		snaps = { at("Top") },
	},
	JunkRod = {
		name = "Scrap Rod",
		kind = "Structure",
		grade = 1,
		power = 15,
		health = 87,
		weight = 3,
		size = { 4, 30, 4 },
		mount = "Bottom",
		shape = "Rod",
		snaps = { at("Top") },
	},
	JunkLongRod = {
		name = "Scrap Long Rod",
		kind = "Structure",
		grade = 1,
		power = 25,
		health = 145,
		weight = 5,
		size = { 4, 50, 4 },
		mount = "Bottom",
		shape = "Rod",
		snaps = { at("Top") },
	},
	JunkRodElbow = {
		name = "Scrap Rod Elbow",
		kind = "Structure",
		grade = 1,
		power = 5,
		health = 29,
		weight = 1,
		size = { 10, 10, 10 },
		mount = "Bottom",
		shape = "Elbow",
		snaps = { at("Back") },
	},
	JunkRodHub = {
		name = "Scrap Rod Hub",
		kind = "Structure",
		grade = 1,
		power = 5,
		health = 29,
		weight = 1,
		size = { 10, 10, 10 },
		mount = "Bottom",
		shape = "Hub",
		snaps = { at("Top"), at("Left"), at("Right"), at("Front"), at("Back") },
	},
	JunkRamPlate = {
		name = "Snowplow",
		kind = "Utility",
		grade = 1,
		power = 60,
		health = 549,
		weight = 35,
		size = { 24, 16, 8 },
		impact = 3,
		recoil = 0.1,
		mount = "Back",
		snaps = {},
	},
	JunkLeg = {
		name = "Patchwork Leg",
		kind = "Movement",
		grade = 1,
		power = 80,
		health = 590,
		weight = 25,
		size = { 12, 50, 16 },
		speed = 205,
		carry = 120,
		climb = 0.7,
		jump = 20,
		mount = "Top",
		snaps = {},
	},
	JunkSpiderLeg = {
		name = "Rebar Crawler",
		kind = "Movement",
		grade = 1,
		power = 70,
		health = 576,
		weight = 15,
		-- Reaches out from the side of the mech. See `LegSkin.SHAPES` for its joints.
		size = { 30, 40, 12 },
		speed = 248,
		carry = 80,
		jump = 15,
		shares = true,
		mount = "Left",
		snaps = {},
	},
	-- The other shape of spider leg. Justin wants the same stats for both, so the choice is only about looks.
	JunkArchSpiderLeg = {
		name = "Coat Hanger",
		kind = "Movement",
		grade = 1,
		power = 70,
		health = 576,
		weight = 15,
		size = { 30, 40, 12 },
		speed = 248,
		carry = 80,
		jump = 15,
		shares = true,
		mount = "Left",
		snaps = {},
	},
	JunkReverseLeg = {
		name = "Pogo Stick",
		kind = "Movement",
		grade = 1,
		power = 80,
		health = 341,
		weight = 20,
		size = { 12, 50, 20 },
		speed = 220,
		carry = 90,
		climb = 0.7,
		jump = 35,
		mount = "Top",
		snaps = {},
	},
	JunkQuadLeg = {
		name = "Sawhorse",
		kind = "Movement",
		grade = 1,
		power = 100,
		health = 738,
		weight = 35,
		size = { 40, 43, 18 },
		speed = 173,
		carry = 160,
		climb = 0.8,
		jump = 18,
		float = 4,
		firm = 1.25,
		-- Goes on the side of the mech like a spider leg, with the body hanging between the hips.
		mount = "Left",
		snaps = {},
	},
	JunkSkateLeg = {
		name = "Shopping Cart",
		kind = "Movement",
		grade = 1,
		power = 90,
		health = 664,
		weight = 25,
		size = { 12, 50, 16 },
		speed = 113,
		carry = 100,
		climb = 0.7,
		skate = { speed = 250, hold = 0.5, climb = 0.3 },
		jump = 12,
		mount = "Top",
		snaps = {},
	},
	JunkWheel = {
		name = "Bald Tire",
		kind = "Movement",
		grade = 1,
		power = 60,
		health = 368,
		weight = 15,
		size = { 10, 24, 24 },
		speed = 275,
		carry = 60,
		climb = 0.4,
		mount = "Top",
		snaps = {},
	},
	JunkTrack = {
		name = "Dozer Tread",
		kind = "Movement",
		grade = 1,
		power = 100,
		health = 808,
		weight = 45,
		size = { 14, 20, 48 },
		speed = 220,
		carry = 200,
		climb = 0.8,
		firm = 1.25,
		heavy = true,
		mount = "Top",
		snaps = {},
	},
	-- Rotors and wings, as in Robocraft. Justin decided on 2026-12-24 that they come in. The numbers are Claude's choice.
	JunkRotor = {
		name = "Weed Whacker",
		kind = "Movement",
		grade = 1,
		power = 160,
		health = 580,
		weight = 20,
		size = { 60, 20, 60 },
		speed = 220,
		carry = 150,
		lifts = true,
		hold = 0.4,
		mount = "Bottom",
		snaps = {},
	},
	JunkWing = {
		name = "Car Door",
		kind = "Movement",
		grade = 1,
		power = 100,
		health = 215,
		weight = 10,
		size = { 60, 10, 30 },
		speed = 288,
		carry = 125,
		lifts = true,
		hold = 0.4,
		mount = "Left",
		snaps = {},
	},
	JunkCannon = {
		name = "Scrapshot",
		kind = "Weapon",
		grade = 1,
		power = 100,
		health = 305,
		weight = 25,
		size = { 12, 12, 36 },
		gun = { damage = 224, cooldown = 1.5, range = 2260, carries = math.huge, energy = 17.8, alone = 0.5, full = 4 },
		mount = "Left",
		snaps = {},
	},
	JunkBlade = {
		name = "Sawmill",
		kind = "Weapon",
		grade = 1,
		power = 80,
		health = 244,
		weight = 15,
		size = { 4, 12, 44 },
		recoil = 0.1,
		cut = 22,
		mount = "Back",
		snaps = {},
	},
	JunkFist = {
		name = "Engine Block",
		kind = "Weapon",
		grade = 1,
		power = 80,
		health = 590,
		weight = 30,
		-- A whole arm, as tall as a leg is long. It hangs from its shoulder on the side of the mech, see `MechLayout.goesOn`.
		size = { 24, 76, 30 },
		gun = {
			damage = 150,
			cooldown = 1,
			range = 70,
			punch = true,
			carries = 4,
			energy = 4.9,
			alone = 0.25,
			full = 4,
		},
		mount = "Left",
		snaps = {},
	},
	JunkMachineGun = {
		name = "Rivet Gun",
		kind = "Weapon",
		grade = 1,
		power = 90,
		health = 274,
		weight = 15,
		size = { 8, 8, 28 },
		gun = {
			damage = 32,
			cooldown = 0.294,
			range = 2260,
			carries = math.huge,
			energy = 1.47,
			alone = 0.34,
			full = 4,
		},
		mount = "Left",
		snaps = {},
	},
	JunkRailgun = {
		name = "Rebar Rifle",
		kind = "Weapon",
		grade = 1,
		power = 110,
		health = 335,
		weight = 30,
		size = { 10, 10, 48 },
		gun = {
			damage = 360,
			cooldown = 2.2,
			range = 2260,
			pierce = 2,
			carries = math.huge,
			energy = 36.2,
			alone = 0.7,
			full = 2,
		},
		mount = "Left",
		snaps = {},
	},
	JunkScattergun = {
		name = "Bucket of Bolts",
		kind = "Weapon",
		grade = 1,
		power = 90,
		health = 274,
		weight = 20,
		size = { 12, 10, 24 },
		gun = {
			damage = 51,
			cooldown = 0.87,
			range = 750,
			pellets = 8,
			spread = 3,
			carries = math.huge,
			energy = 14.3,
			alone = 0.58,
			full = 4,
		},
		mount = "Left",
		snaps = {},
	},
	JunkLauncher = {
		name = "Paint Can",
		kind = "Weapon",
		grade = 1,
		power = 100,
		health = 305,
		weight = 25,
		size = { 14, 14, 28 },
		gun = {
			damage = 78,
			cooldown = 0.36,
			range = 3000,
			splash = 44,
			carries = math.huge,
			energy = 4.35,
			alone = 0.35,
			full = 4,
		},
		mount = "Left",
		snaps = {},
	},
	JunkMortar = {
		name = "Stovepipe",
		kind = "Weapon",
		grade = 1,
		power = 110,
		health = 335,
		weight = 35,
		size = { 16, 20, 20 },
		gun = {
			damage = 422,
			cooldown = 1.15,
			range = 2850,
			splash = 80,
			lob = 2,
			carries = math.huge,
			energy = 23.9,
			alone = 0.77,
			full = 2,
		},
		mount = "Bottom",
		snaps = {},
	},
	JunkFlak = {
		name = "Bottle Rocket",
		kind = "Weapon",
		grade = 1,
		power = 90,
		health = 274,
		weight = 20,
		size = { 12, 14, 30 },
		gun = {
			damage = 24,
			cooldown = 0.222,
			range = 3000,
			flak = 85,
			carries = math.huge,
			energy = 2.77,
			alone = 0.58,
			full = 4,
		},
		mount = "Left",
		snaps = {},
	},
	JunkMissile = {
		name = "Roman Candle",
		kind = "Weapon",
		grade = 1,
		power = 100,
		health = 305,
		weight = 25,
		size = { 16, 14, 24 },
		gun = {
			damage = 93,
			cooldown = 0.556,
			range = 3000,
			charge = 2.5,
			seek = 12,
			fly = 700,
			carries = math.huge,
			energy = 8.67,
			alone = 0.5,
			full = 4,
		},
		mount = "Left",
		snaps = {},
	},
	JunkSeeker = {
		name = "Mosquito",
		kind = "Weapon",
		grade = 1,
		power = 80,
		health = 244,
		weight = 12,
		size = { 8, 8, 20 },
		gun = {
			damage = 15,
			cooldown = 0.25,
			range = 1500,
			seek = 8,
			carries = math.huge,
			energy = 1.2,
			alone = 0.3,
			full = 4,
		},
		mount = "Left",
		snaps = {},
	},
	JunkDrone = {
		name = "Toy Chopper",
		kind = "Weapon",
		grade = 1,
		power = 90,
		health = 183,
		weight = 10,
		size = { 12, 12, 12 },
		gun = {
			damage = 21,
			cooldown = 0.294,
			range = 1880,
			carries = math.huge,
			energy = 1.47,
			alone = 0.34,
			full = 4,
		},
		gap = 14,
		mount = "Bottom",
		snaps = {},
	},
	JunkRepairBeam = {
		name = "Duct Tape",
		kind = "Utility",
		grade = 1,
		power = 80,
		health = 244,
		weight = 15,
		size = { 8, 8, 20 },
		gun = { damage = 13, cooldown = 0.147, range = 1000, mend = true, energy = 0.89, alone = 0.34, full = 4 },
		mount = "Left",
		snaps = {},
	},
	JunkBlink = {
		name = "Fuse Box",
		kind = "Utility",
		grade = 1,
		power = 90,
		health = 226,
		weight = 20,
		size = { 14, 14, 14 },
		ability = { name = "Blink", wait = 26, far = 150 },
		mount = "Bottom",
		snaps = {},
	},
	JunkEmp = {
		name = "Car Battery",
		kind = "Utility",
		grade = 1,
		power = 100,
		health = 251,
		weight = 25,
		size = { 14, 14, 14 },
		ability = { name = "Emp", wait = 16, far = 200, lasts = 3 },
		mount = "Bottom",
		snaps = {},
	},
	JunkCloak = {
		name = "Shower Curtain",
		kind = "Utility",
		grade = 1,
		power = 110,
		health = 180,
		weight = 20,
		size = { 14, 14, 14 },
		-- How long and how soon again are from Robocraft's Ghost, in its last version.
		ability = { name = "Cloak", wait = 10, far = 200, lasts = 15.5 },
		mount = "Bottom",
		snaps = {},
	},
	JunkThruster = {
		name = "Water Heater",
		kind = "Utility",
		grade = 1,
		power = 60,
		health = 119,
		weight = 10,
		size = { 12, 12, 20 },
		thrust = 5000,
		mount = "Front",
		snaps = {},
	},
	JunkHoverStabilizer = {
		name = "Washing Drum",
		kind = "Utility",
		grade = 1,
		power = 40,
		health = 150,
		weight = 10,
		size = { 12, 12, 12 },
		steady = 0.25,
		mount = "Bottom",
		snaps = {},
	},
	JunkShield = {
		name = "Microwave",
		kind = "Utility",
		grade = 1,
		power = 100,
		health = 251,
		weight = 20,
		size = { 14, 14, 14 },
		shield = 600,
		mount = "Bottom",
		snaps = {},
	},
}

-- What each part does, whatever its grade, such as "Cannon" for MilitaryCannon.
local jobs: { [string]: string } = {}

-- A higher grade is stronger, and the part's style trades one thing for another. Every part of a type keeps its size,
-- so any of them fits where another one was.
local function improve(junk: Part, grade: number, name: string, style: Styles.Style): Part
	local strength = 1 + Grades.STEP * (grade - 1)
	local times: { [string]: number } = style.times or {}
	local sets: { [string]: number } = style.sets or {}
	local function strong(value: number?, stat: string): number?
		return if value then value * strength * (times[stat] or 1) else nil
	end
	local part = table.clone(junk)
	part.name = name
	part.grade = grade
	part.power = math.round(junk.power * strength)
	part.health = math.round(junk.health * strength * (times.health or 1))
	part.weight = math.round(junk.weight * (times.weight or 1))
	part.speed = if junk.speed then math.round(junk.speed * (times.speed or 1)) else nil
	part.carry = strong(junk.carry, "carry")
	part.impact = sets.impact or strong(junk.impact, "impact")
	part.cut = strong(junk.cut, "cut")
	part.thrust = strong(junk.thrust, "thrust")
	part.shield = strong(junk.shield, "shield")
	part.climb = sets.climb or junk.climb
	part.jump = if junk.jump then junk.jump * (times.jump or 1) else nil
	part.float = if junk.float then junk.float * (times.float or 1) else nil
	part.firm = sets.firm or junk.firm
	if junk.skate then
		local skate = table.clone(junk.skate)
		skate.speed = math.round(skate.speed * (times.speed or 1) * (times.skate or 1))
		skate.hold = sets.skateHold or skate.hold
		part.skate = skate
	end
	part.hold = sets.hold or junk.hold
	part.steady = sets.steady or junk.steady
	if junk.ability then
		-- A higher grade reaches further, or hides the mech for longer. Everything else only changes with the style.
		local ability = table.clone(junk.ability)
		local isCloak = ability.name == "Cloak"
		ability.far = math.round(ability.far * (if isCloak then 1 else strength) * (times.far or 1))
		ability.wait *= times.wait or 1
		ability.lasts = if ability.lasts
			then ability.lasts * (if isCloak then strength else 1) * (times.lasts or 1)
			else nil
		part.ability = ability
	end
	if junk.gun then
		local gun = table.clone(junk.gun)
		gun.damage *= strength * (times.damage or 1)
		gun.range = math.round(gun.range * (times.range or 1))
		-- A gun that charges fires as often as one that doesn't, because the charge is part of its reload. A missile
		-- launcher only locks once, when the trigger goes down.
		gun.charge = sets.charge or junk.gun.charge
		gun.spread = sets.spread or gun.spread
		gun.splash = sets.splash or gun.splash
		gun.lob = sets.lob or gun.lob
		gun.flak = sets.flak or gun.flak
		gun.seek = sets.seek or gun.seek
		-- A style that fires faster or slower uses as much energy a second as the plain one.
		gun.energy *= times.cooldown or 1
		gun.cooldown *= times.cooldown or 1
		if not gun.fly then
			gun.cooldown += (junk.gun.charge or 0) - (gun.charge or 0)
		end
		part.gun = gun
	end
	return part
end

for job, names in Grades.parts do
	local junk = list[`Junk{job}`]
	jobs[`Junk{job}`] = job
	for index, name in names do
		local id = `{Grades.names[index + 1]}{job}`
		list[id] = improve(junk, index + 1, name, Styles.of(job, index + 1))
		jobs[id] = job
	end
end

-- The free pieces of a body have no grades, so they are all in the first one.
jobs.JunkFrame = "Frame"
jobs.JunkCube = "Cube"
jobs.JunkSlope = "Slope"
jobs.JunkCorner = "Corner"
jobs.JunkInnerCorner = "InnerCorner"
jobs.JunkPyramid = "Pyramid"
jobs.JunkPoint = "Point"
jobs.JunkCutCorner = "CutCorner"
jobs.JunkRoundSlope = "RoundSlope"
jobs.JunkRoundCorner = "RoundCorner"
jobs.JunkRoundInner = "RoundInner"
jobs.JunkHollowSlope = "HollowSlope"
jobs.JunkHollowCorner = "HollowCorner"
jobs.JunkHollowInner = "HollowInner"
jobs.JunkCone = "Cone"
jobs.JunkShortRod = "ShortRod"
jobs.JunkRod = "Rod"
jobs.JunkLongRod = "LongRod"
jobs.JunkRodElbow = "RodElbow"
jobs.JunkRodHub = "RodHub"

-- The gun of a second or third design, which has the passive in `twist`. It uses as much energy a second as the first.
local function twisted(first: Gun, twist: Designs.Twist): Gun
	local gun = table.clone(first)
	gun.damage *= twist.damage or 1
	gun.cooldown *= twist.reload or 1
	gun.energy *= twist.reload or 1
	gun.splash = if gun.splash then gun.splash * (twist.burst or 1) else nil
	gun.direct = twist.direct
	gun.splinters = twist.splinters
	return gun
end

-- All designs of a part by the ID of the first one, and the first one of each. Most parts have only one.
local designs: { [string]: { string } } = {}
local first: { [string]: string } = {}
for id in list do
	designs[id] = { id }
	first[id] = id
end
for id, more in Designs.list do
	local base = assert(list[id], `There is no part {id}, so it can't have more designs`)
	for index, design in more do
		local again = `{id}{index + 1}`
		local part = table.clone(base)
		part.name = design.name
		local twists = Designs.twists[jobs[id]]
		if twists and part.gun then
			part.gun = twisted(part.gun, twists[index])
		end
		list[again] = part
		jobs[again] = jobs[id]
		first[again] = id
		table.insert(designs[id], again)
	end
end

-- Every body block in each kind. `block` is the name of its kind, and `shape` the ID of the medium block that it looks
-- like, which is the one with a model.
local block: { [string]: string } = {}
local shape: { [string]: string } = {}
for _, base in Chassis.SHAPES do
	local looks = designs[base.id]
	for _, look in looks do
		local plain = list[look]
		for _, kind in Chassis.KINDS do
			local id = kind.prefix .. look
			local part = table.clone(plain)
			-- The big medium blocks go by the name of their look alone, such as Big Cube.
			part.name = if base.cells > 1 and kind.prefix == "" then plain.name else `{kind.name} {plain.name}`
			part.power = kind.power * base.cells
			part.health = kind.health * base.cells
			part.weight = kind.weight * base.cells
			part.counts = kind.counts
			list[id] = part
			jobs[id] = jobs[look]
			block[id] = kind.name
			shape[id] = look
			if kind.prefix ~= "" then
				local original = kind.prefix .. base.id
				first[id] = original
				designs[original] = designs[original] or {}
				table.insert(designs[original], id)
			end
		end
	end
end

Parts.list = list

-- What a whole shot deals to a mech that it lands on, with its passive.
function Parts.shotDamage(gun: Gun): number
	local splinters = gun.splinters
	return gun.damage
		* (gun.pellets or 1)
		* (gun.direct or 1)
		* (1 + if splinters then splinters.count * splinters.share else 0)
end
Parts.block = block

-- The same block in another kind, such as HeavyJunkSlope for JunkSlope. Nothing if `id` isn't a body block.
function Parts.inKind(id: string, name: string): string?
	local kind = Chassis.kind(name)
	return if kind and block[id] then kind.prefix .. shape[id] else nil
end

Parts.shape = shape
Parts.jobs = jobs
Parts.designs = designs
Parts.first = first

-- Every part of a grade in the order of the shop: by type, with the designs of a type side by side. The free pieces
-- of a body aren't in it, only the types that have all grades.
function Parts.ofGrade(grade: number): { string }
	local types: { string } = {}
	for job in Grades.parts do
		table.insert(types, job)
	end
	table.sort(types)
	local ids: { string } = {}
	for _, job in types do
		for _, id in designs[Grades.names[grade] .. job] do
			table.insert(ids, id)
		end
	end
	return ids
end

return Parts
