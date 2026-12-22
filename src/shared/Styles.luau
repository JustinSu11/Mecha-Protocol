--!strict
-- The four styles of every type of part, from the part roster in docs/DESIGN.md. A style gains something and pays for
-- it with something else, so parts of one type differ in more than their grade.
local Styles = {}

-- `gains` and `pays` say it in words, for the player. The plain style may have neither.
-- `times` multiplies the plain part's numbers, and `sets` replaces them.
export type Style = {
	name: string,
	gains: string?,
	pays: string?,
	passive: string?,
	times: { [string]: number }?,
	sets: { [string]: number }?,
}
-- `order` has the style of each grade, from Junk up: A is the first one.
export type Set = { order: string, styles: { Style } }

local list: { [string]: Set } = {
	Leg = {
		order = "ACDBADBCDCAB",
		styles = {
			{ name = "Walker" },
			{
				name = "Sprinter",
				gains = "25% faster",
				pays = "Carries 25% less, 15% less health",
				times = { speed = 1.25, carry = 0.75, health = 0.85 },
			},
			{
				name = "Hauler",
				gains = "Carries 35% more, 15% more health",
				pays = "20% slower",
				times = { carry = 1.35, health = 1.15, speed = 0.8 },
			},
			{ name = "Springer", pays = "15% less health", passive = "Spring", times = { health = 0.85 } },
		},
	},
	SpiderLeg = {
		order = "ADBCBDACDBAC",
		styles = {
			{ name = "Climber", passive = "Grip" },
			{
				name = "Skitterer",
				gains = "20% faster",
				pays = "25% less health",
				times = { speed = 1.2, health = 0.75 },
			},
			{
				name = "Carrier",
				gains = "Carries 30% more",
				pays = "15% slower",
				times = { carry = 1.3, speed = 0.85 },
			},
			{ name = "Digger", pays = "10% slower", passive = "Dig in", times = { speed = 0.9 } },
		},
	},
	ReverseLeg = {
		order = "ADCBCADBDCAB",
		styles = {
			{ name = "Hopper" },
			{
				name = "Leaper",
				gains = "Jumps 40% higher",
				pays = "Carries 20% less",
				times = { jump = 1.4, carry = 0.8 },
			},
			{
				name = "Strider",
				gains = "20% faster",
				pays = "15% less health",
				times = { speed = 1.2, health = 0.85 },
			},
			{
				name = "Packer",
				gains = "Carries 25% more",
				pays = "15% slower",
				times = { carry = 1.25, speed = 0.85 },
			},
		},
	},
	QuadLeg = {
		order = "ABCDDABCDBCA",
		styles = {
			{ name = "Stander" },
			{ name = "Hauler", gains = "Carries 30% more", pays = "15% slower", times = { carry = 1.3, speed = 0.85 } },
			{
				name = "Floater",
				gains = "Hovers twice as long",
				pays = "15% less health",
				times = { float = 2, health = 0.85 },
			},
			{
				name = "Bulwark",
				gains = "Pushed around 40% less instead of 20%",
				pays = "15% slower",
				times = { speed = 0.85 },
				sets = { firm = 1 / 0.6 },
			},
		},
	},
	SkateLeg = {
		order = "ADCBBDACDCAB",
		styles = {
			{ name = "Skater" },
			{
				name = "Racer",
				gains = "Skates 20% faster",
				pays = "15% less health",
				times = { skate = 1.2, health = 0.85 },
			},
			{ name = "Hauler", gains = "Carries 30% more", pays = "15% slower", times = { carry = 1.3, speed = 0.85 } },
			{
				name = "Carver",
				gains = "Drifts about half as much while skating",
				pays = "Carries 15% less",
				times = { carry = 0.85 },
				sets = { skateHold = 0.75 },
			},
		},
	},
	Wheel = {
		order = "ADBCACBDCBAD",
		styles = {
			{ name = "Roller" },
			{
				name = "Racer",
				gains = "20% faster",
				pays = "Carries 25% less, 10% less health",
				times = { speed = 1.2, carry = 0.75, health = 0.9 },
			},
			{ name = "Hauler", gains = "Carries 40% more", pays = "20% slower", times = { carry = 1.4, speed = 0.8 } },
			{
				name = "Off-roader",
				gains = "Keeps 80% of its speed on a steep slope instead of 40%",
				pays = "10% slower",
				times = { speed = 0.9 },
				sets = { climb = 0.8 },
			},
		},
	},
	Track = {
		order = "ABCDACBDDBAC",
		styles = {
			{ name = "Anchor", passive = "Anchor" },
			{
				name = "Runner",
				gains = "30% faster",
				pays = "Carries 25% less, 15% less health",
				times = { speed = 1.3, carry = 0.75, health = 0.85 },
			},
			{
				name = "Fortress",
				gains = "30% more health",
				pays = "20% slower",
				times = { health = 1.3, speed = 0.8 },
			},
			{ name = "Crusher", pays = "15% less health", passive = "Crush", times = { health = 0.85 } },
		},
	},
	HoverPad = {
		order = "ADBCCBADBDCA",
		styles = {
			{ name = "Floater" },
			{ name = "Racer", gains = "20% faster", pays = "30% less health", times = { speed = 1.2, health = 0.7 } },
			{ name = "Lifter", gains = "Carries 40% more", pays = "20% slower", times = { carry = 1.4, speed = 0.8 } },
			{
				name = "Glider",
				gains = "Drifts about half as much",
				pays = "10% slower",
				times = { speed = 0.9 },
				sets = { hold = 0.7 },
			},
		},
	},
	Cannon = {
		order = "ACDBBDCAABCD",
		styles = {
			{ name = "Cannon" },
			{
				name = "Longshot",
				gains = "40% more range",
				pays = "10% less damage",
				passive = "Overpressure",
				times = { range = 1.4, damage = 0.9 },
			},
			{
				name = "Quickloader",
				gains = "Fires every 1.5 seconds instead of 2.5",
				pays = "35% less damage",
				times = { cooldown = 0.6, damage = 0.65 },
			},
			{
				name = "Charger",
				gains = "20% more damage",
				pays = "Charges for 1.5 seconds before each shot, where everyone sees it. It fires as often as a plain cannon",
				times = { damage = 1.2 },
				sets = { charge = 1.5 },
			},
		},
	},
	Railgun = {
		order = "ABCDCDABDBCA",
		styles = {
			{ name = "Railgun" },
			{
				name = "Heavy rail",
				gains = "30% more damage",
				pays = "Reloads 40% slower",
				times = { damage = 1.3, cooldown = 1.4 },
			},
			{
				name = "Repeater",
				gains = "Fires every 3.6 seconds instead of 6",
				pays = "35% less damage",
				times = { cooldown = 0.6, damage = 0.65 },
			},
			{
				name = "Long rail",
				gains = "30% more range",
				pays = "15% less damage",
				times = { range = 1.3, damage = 0.85 },
			},
		},
	},
	Scattergun = {
		order = "ADBCBACDCADB",
		styles = {
			{ name = "Scattergun" },
			{
				name = "Choke",
				gains = "Half the spread, 30% more range",
				pays = "15% less damage",
				times = { range = 1.3, damage = 0.85 },
				sets = { spread = 3 },
			},
			{
				name = "Auto",
				gains = "Fires every 0.7 seconds instead of 1.2",
				pays = "35% less damage",
				times = { cooldown = 0.6, damage = 0.65 },
			},
			{
				name = "Blunderbuss",
				gains = "30% more damage",
				pays = "30% less range",
				times = { damage = 1.3, range = 0.7 },
			},
		},
	},
	Launcher = {
		order = "ACBDDBACBDCA",
		styles = {
			{ name = "Launcher" },
			{
				name = "Wide burst",
				gains = "The burst reaches 45 studs instead of 30",
				pays = "20% less damage",
				times = { damage = 0.8 },
				sets = { splash = 45 },
			},
			{
				name = "Rapid",
				gains = "Fires every 1.2 seconds instead of 2",
				pays = "35% less damage",
				times = { cooldown = 0.6, damage = 0.65 },
			},
			{
				name = "Long tube",
				gains = "40% more range",
				pays = "10% less damage",
				times = { range = 1.4, damage = 0.9 },
			},
		},
	},
	Mortar = {
		order = "ADCBBCDACABD",
		styles = {
			{ name = "Mortar" },
			{
				name = "Siege mortar",
				gains = "30% more damage",
				pays = "Reloads 40% slower",
				times = { damage = 1.3, cooldown = 1.4 },
			},
			{
				name = "Quick fuse",
				gains = "Lands after 1.2 seconds instead of 2",
				pays = "20% less damage",
				times = { damage = 0.8 },
				sets = { lob = 1.2 },
			},
			{
				name = "Carpet",
				gains = "The burst reaches 75 studs instead of 50",
				pays = "20% less damage",
				times = { damage = 0.8 },
				sets = { splash = 75 },
			},
		},
	},
	Flak = {
		order = "ABDCDCBACDAB",
		styles = {
			{ name = "Flak" },
			{
				name = "Airburst",
				gains = "The burst reaches 90 studs instead of 60",
				pays = "20% less damage",
				times = { damage = 0.8 },
				sets = { flak = 90 },
			},
			{
				name = "Pom-pom",
				gains = "Fires every 0.4 seconds instead of 0.6",
				pays = "30% less damage",
				times = { cooldown = 2 / 3, damage = 0.7 },
			},
			{
				name = "High angle",
				gains = "30% more range",
				pays = "10% less damage",
				times = { range = 1.3, damage = 0.9 },
			},
		},
	},
	Missile = {
		order = "ACDBBADCDBCA",
		styles = {
			{ name = "Missile" },
			{
				name = "Wide lock",
				gains = "Turns onto a mech up to 20 degrees off the aim instead of 12",
				pays = "15% less damage",
				times = { damage = 0.85 },
				sets = { seek = 20 },
			},
			{
				name = "Fast lock",
				gains = "Locks in 0.8 seconds instead of 1.5",
				pays = "15% less damage",
				times = { damage = 0.85 },
				sets = { charge = 0.8 },
			},
			{
				name = "Warhead",
				gains = "30% more damage",
				pays = "Fires every 5 seconds instead of 4",
				times = { damage = 1.3, cooldown = 1.4 },
			},
		},
	},
	Drone = {
		order = "ABCDDCABCDBA",
		styles = {
			{ name = "Drone" },
			{
				name = "Gunship",
				gains = "35% more damage",
				pays = "30% less health",
				times = { damage = 1.35, health = 0.7 },
			},
			{
				name = "Lookout",
				gains = "40% more range",
				pays = "15% less damage",
				times = { range = 1.4, damage = 0.85 },
			},
			{
				name = "Buzzer",
				gains = "Fires every 0.1 seconds instead of 0.2, for 20% more damage over time",
				pays = "Each hit is 40% weaker, 20% less health",
				times = { cooldown = 0.5, damage = 0.6, health = 0.8 },
			},
		},
	},
	Seeker = {
		order = "ADBCCBADBCDA",
		styles = {
			{ name = "Seeker" },
			{
				name = "Wide eye",
				gains = "Turns onto a mech up to 14 degrees off the aim instead of 8",
				pays = "15% less damage",
				times = { damage = 0.85 },
				sets = { seek = 14 },
			},
			{
				name = "Swarm",
				gains = "Fires every 0.1 seconds instead of 0.2",
				pays = "45% less damage",
				times = { cooldown = 0.5, damage = 0.55 },
			},
			{
				name = "Long leash",
				gains = "40% more range",
				pays = "10% less damage",
				times = { range = 1.4, damage = 0.9 },
			},
		},
	},
	RepairBeam = {
		order = "ABCDDCBABADC",
		styles = {
			{ name = "Repair beam" },
			{
				name = "Long beam",
				gains = "50% more range",
				pays = "Repairs 15% less",
				times = { range = 1.5, damage = 0.85 },
			},
			{
				name = "Surge",
				gains = "Repairs 30% more",
				pays = "30% less range",
				times = { damage = 1.3, range = 0.7 },
			},
			{
				name = "Pulse",
				gains = "Repairs 10% more",
				pays = "In one pulse a second, so it misses a squadmate who moves out of the aim",
				times = { damage = 5.5, cooldown = 5 },
			},
		},
	},
	Blink = {
		order = "ABCDCDABBADC",
		styles = {
			{ name = "Blink" },
			{
				name = "Long jump",
				gains = "Jumps 40% further",
				pays = "Takes 30% longer to work again",
				times = { far = 1.4, wait = 1.3 },
			},
			{
				name = "Quick charge",
				gains = "Works again 30% sooner",
				pays = "Jumps 25% less far",
				times = { wait = 0.7, far = 0.75 },
			},
			{
				name = "Armored",
				gains = "50% more health",
				pays = "50% heavier",
				times = { health = 1.5, weight = 1.5 },
			},
		},
	},
	Emp = {
		order = "ACBDBDCADBAC",
		styles = {
			{ name = "EMP" },
			{
				name = "Wide pulse",
				gains = "Reaches 40% further",
				pays = "Jams for 25% less time",
				times = { far = 1.4, lasts = 0.75 },
			},
			{
				name = "Long jam",
				gains = "Jams for 40% longer",
				pays = "Takes 30% longer to work again",
				times = { lasts = 1.4, wait = 1.3 },
			},
			{
				name = "Fast cycle",
				gains = "Works again 30% sooner",
				pays = "Reaches 25% less far",
				times = { wait = 0.7, far = 0.75 },
			},
		},
	},
	MachineGun = {
		order = "ADCBBCDAABDC",
		styles = {
			{ name = "Gunner" },
			{
				name = "Long barrel",
				gains = "40% more range",
				pays = "15% less damage",
				times = { range = 1.4, damage = 0.85 },
			},
			{ name = "Rotary", pays = "Starts 20% slower", passive = "Spin-up" },
			{
				name = "Slugger",
				gains = "Each shot deals 3 times the damage",
				pays = "Fires at a third of the rate, 20% less range",
				times = { damage = 3, cooldown = 3, range = 0.8 },
			},
		},
	},
	Blade = {
		order = "ADBCCDABDCBA",
		styles = {
			{ name = "Blade" },
			{
				name = "Cleaver",
				gains = "25% more damage",
				pays = "60% heavier",
				times = { impact = 1.25, weight = 1.6 },
			},
			{
				name = "Razor",
				gains = "40% lighter",
				pays = "15% less damage",
				times = { weight = 0.6, impact = 0.85 },
			},
			{ name = "Shredder", pays = "15% less damage", passive = "Shred", times = { impact = 0.85 } },
		},
	},
	Fist = {
		order = "ABCDDBCABDCA",
		styles = {
			{ name = "Fist" },
			{
				name = "Hammer",
				gains = "70% more damage",
				pays = "Punches every 1.8 seconds instead of every second",
				times = { damage = 1.7, cooldown = 1.8 },
			},
			{
				name = "Jab",
				gains = "Punches every 0.6 seconds",
				pays = "35% less damage",
				times = { cooldown = 0.6, damage = 0.65 },
			},
			{
				name = "Long reach",
				gains = "Reaches 100 studs instead of 70",
				pays = "25% less damage",
				times = { range = 100 / 70, damage = 0.75 },
			},
		},
	},
	Cpu = {
		order = "ACDBADCBDCAB",
		styles = {
			{ name = "Core" },
			{
				name = "Armored",
				gains = "30% more health",
				pays = "50% heavier",
				times = { health = 1.3, weight = 1.5 },
			},
			{
				name = "Light",
				gains = "40% lighter",
				pays = "25% less health",
				times = { weight = 0.6, health = 0.75 },
			},
			{ name = "Overclocked", pays = "25% less health", passive = "Overclock", times = { health = 0.75 } },
		},
	},
	Frame = {
		order = "ADCBADCBDBCA",
		styles = {
			{ name = "Frame" },
			{ name = "Heavy", gains = "30% more health", pays = "40% heavier", times = { health = 1.3, weight = 1.4 } },
			{
				name = "Light",
				gains = "35% lighter",
				pays = "25% less health",
				times = { weight = 0.65, health = 0.75 },
			},
			{ name = "Crumple", pays = "10% less health", passive = "Crumple zone", times = { health = 0.9 } },
		},
	},
	Plate = {
		order = "ACDBCBDACBAD",
		styles = {
			{ name = "Plate" },
			{ name = "Thick", gains = "30% more health", pays = "50% heavier", times = { health = 1.3, weight = 1.5 } },
			{
				name = "Light",
				gains = "40% lighter",
				pays = "25% less health",
				times = { weight = 0.6, health = 0.75 },
			},
			{ name = "Cloaked", pays = "20% less health", passive = "Cloak", times = { health = 0.8 } },
		},
	},
	RamPlate = {
		order = "ADCBDCBACBAD",
		styles = {
			{ name = "Plow" },
			{
				name = "Spiked",
				gains = "25% more collision damage",
				pays = "25% less health",
				times = { impact = 1.25, health = 0.75 },
			},
			{ name = "Heavy", gains = "30% more health", pays = "40% heavier", times = { health = 1.3, weight = 1.4 } },
			{ name = "Braced", pays = "10% less collision damage dealt", passive = "Brace", times = { impact = 0.9 } },
		},
	},
	Beam = {
		order = "ACDBABDCCDBA",
		styles = {
			{ name = "Beam" },
			{
				name = "Reinforced",
				gains = "30% more health",
				pays = "40% heavier",
				times = { health = 1.3, weight = 1.4 },
			},
			{
				name = "Light",
				gains = "35% lighter",
				pays = "25% less health",
				times = { weight = 0.65, health = 0.75 },
			},
			{ name = "Balanced", pays = "10% less health", passive = "Balance", times = { health = 0.9 } },
		},
	},
	Hinge = {
		order = "ADCBDBCACBAD",
		styles = {
			{ name = "Hinge" },
			{ name = "Tough", gains = "40% more health", pays = "40% heavier", times = { health = 1.4, weight = 1.4 } },
			{
				name = "Light",
				gains = "40% lighter",
				pays = "25% less health",
				times = { weight = 0.6, health = 0.75 },
			},
			{
				name = "Wide",
				gains = "Guns behind it reach 20 degrees further",
				pays = "25% less health",
				times = { health = 0.75 },
				sets = { reach = 20 },
			},
		},
	},
	BallJoint = {
		order = "ABCDDBACCDAB",
		styles = {
			{ name = "Ball joint" },
			{ name = "Tough", gains = "40% more health", pays = "40% heavier", times = { health = 1.4, weight = 1.4 } },
			{
				name = "Light",
				gains = "40% lighter",
				pays = "25% less health",
				times = { weight = 0.6, health = 0.75 },
			},
			{
				name = "Wide",
				gains = "Guns behind it reach 15 degrees further",
				pays = "25% less health",
				times = { health = 0.75 },
				sets = { reach = 15 },
			},
		},
	},
	Arm = {
		order = "ABCDADCBDCAB",
		styles = {
			{ name = "Arm" },
			{
				name = "Tough",
				gains = "35% more health",
				pays = "40% heavier",
				times = { health = 1.35, weight = 1.4 },
			},
			{
				name = "Light",
				gains = "40% lighter",
				pays = "25% less health",
				times = { weight = 0.6, health = 0.75 },
			},
			{ name = "Swinger", pays = "15% less health", passive = "Follow-through", times = { health = 0.85 } },
		},
	},
	Tail = {
		order = "ACDBCBDADCAB",
		styles = {
			{ name = "Tail" },
			{
				name = "Tough",
				gains = "35% more health",
				pays = "40% heavier",
				times = { health = 1.35, weight = 1.4 },
			},
			{
				name = "Light",
				gains = "40% lighter",
				pays = "25% less health",
				times = { weight = 0.6, health = 0.75 },
			},
			{
				name = "Spiked",
				gains = "Deals three times the collision damage of a plain tail",
				pays = "20% less health",
				times = { health = 0.8 },
				-- A plain tail has the usual 2 of `Damage` at every grade, so this doesn't grow with the grade either.
				sets = { impact = 6 },
			},
		},
	},
	Thruster = {
		order = "ACBDBDACBDCA",
		styles = {
			{ name = "Thruster" },
			{
				name = "Burner",
				gains = "30% more thrust",
				pays = "40% less health",
				times = { thrust = 1.3, health = 0.6 },
			},
			{
				name = "Light",
				gains = "40% lighter",
				pays = "15% less thrust",
				times = { weight = 0.6, thrust = 0.85 },
			},
			{ name = "Ramjet", pays = "15% less thrust", passive = "Ramjet", times = { thrust = 0.85 } },
		},
	},
	HoverStabilizer = {
		order = "ADBCBACDDBAC",
		styles = {
			{ name = "Stabilizer" },
			{
				name = "Strong",
				gains = "Leaves 10% of a spin",
				pays = "60% heavier",
				times = { weight = 1.6 },
				sets = { steady = 0.1 },
			},
			{
				name = "Light",
				gains = "40% lighter",
				pays = "Leaves 35% of a spin",
				times = { weight = 0.6 },
				sets = { steady = 0.35 },
			},
			{
				name = "Loose",
				gains = "Leaves half of a spin, for builds that want to spin a little. 40% more health",
				pays = "Holds the mech steady the least",
				times = { health = 1.4 },
				sets = { steady = 0.5 },
			},
		},
	},
	Shield = {
		order = "ACDBCBDABDAC",
		styles = {
			{ name = "Shield" },
			{ name = "Big", gains = "30% stronger", pays = "60% heavier", times = { shield = 1.3, weight = 1.6 } },
			{ name = "Light", gains = "40% lighter", pays = "20% weaker", times = { weight = 0.6, shield = 0.8 } },
			{ name = "Second wind", pays = "15% weaker", passive = "Second wind", times = { shield = 0.85 } },
		},
	},
}

-- Justin chose on 2026-12-22 that the two shapes of spider leg differ in looks only.
list.ArchSpiderLeg = list.SpiderLeg

Styles.list = list

-- Chassis cubes come in Junk grade only, like Robocraft's free health cubes, so they have one plain style and no set
-- (Claude's choice).
local CHASSIS: Style = { name = "Plain" }

-- The style of a type's part in a grade.
function Styles.of(job: string, grade: number): Style
	local set = list[job]
	if not set then
		return CHASSIS
	end
	return set.styles[string.byte(set.order, grade) - string.byte("A") + 1]
end

return Styles
