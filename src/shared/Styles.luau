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
				pays = "30% less health",
				times = { speed = 1.25, health = 0.7 },
			},
			{
				name = "Hauler",
				gains = "40% lighter, 35% more health",
				pays = "20% slower",
				times = { weight = 0.6, health = 1.35, speed = 0.8 },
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
				gains = "40% lighter, 30% more health",
				pays = "15% slower",
				times = { weight = 0.6, health = 1.3, speed = 0.85 },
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
				pays = "20% less health",
				times = { jump = 1.4, health = 0.8 },
			},
			{
				name = "Strider",
				gains = "20% faster",
				pays = "15% less health",
				times = { speed = 1.2, health = 0.85 },
			},
			{
				name = "Packer",
				gains = "40% lighter, 25% more health",
				pays = "15% slower",
				times = { weight = 0.6, health = 1.25, speed = 0.85 },
			},
		},
	},
	QuadLeg = {
		order = "ABCDDABCDBCA",
		styles = {
			{ name = "Stander" },
			{
				name = "Hauler",
				gains = "40% lighter, 25% more health",
				pays = "15% slower",
				times = { weight = 0.6, health = 1.25, speed = 0.85 },
			},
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
			{
				name = "Hauler",
				gains = "40% lighter, 25% more health",
				pays = "15% slower",
				times = { weight = 0.6, health = 1.25, speed = 0.85 },
			},
			{
				name = "Carver",
				gains = "Drifts about half as much while skating",
				pays = "15% less health",
				times = { health = 0.85 },
				sets = { skateHold = 0.75 },
			},
		},
	},
	Wheel = {
		order = "ADBCACBDCBAD",
		styles = {
			{ name = "Roller" },
			{ name = "Racer", gains = "20% faster", pays = "25% less health", times = { speed = 1.2, health = 0.75 } },
			{
				name = "Hauler",
				gains = "40% lighter, 40% more health",
				pays = "20% slower",
				times = { weight = 0.6, health = 1.4, speed = 0.8 },
			},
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
			{ name = "Runner", gains = "30% faster", pays = "30% less health", times = { speed = 1.3, health = 0.7 } },
			{
				name = "Fortress",
				gains = "30% more health",
				pays = "20% slower",
				times = { health = 1.3, speed = 0.8 },
			},
			{ name = "Crusher", pays = "15% less health", passive = "Crush", times = { health = 0.85 } },
		},
	},
	Rotor = {
		order = "ABDCDCABBADC",
		styles = {
			{ name = "Rotor" },
			{ name = "Racer", gains = "20% faster", pays = "30% less health", times = { speed = 1.2, health = 0.7 } },
			{
				name = "Lifter",
				gains = "50% lighter, 20% more health",
				pays = "20% slower",
				times = { weight = 0.5, health = 1.2, speed = 0.8 },
			},
			{ name = "Armored", gains = "30% more health", pays = "20% slower", times = { health = 1.3, speed = 0.8 } },
		},
	},
	Wing = {
		order = "ADCBBCDACABD",
		styles = {
			{ name = "Wing" },
			{ name = "Swift", gains = "20% faster", pays = "30% less health", times = { speed = 1.2, health = 0.7 } },
			{
				name = "Lifter",
				gains = "50% lighter, 30% more health",
				pays = "20% slower",
				times = { weight = 0.5, health = 1.3, speed = 0.8 },
			},
			{ name = "Sturdy", gains = "50% more health", pays = "20% slower", times = { health = 1.5, speed = 0.8 } },
		},
	},
	Cannon = {
		order = "ACDBBDCAABCD",
		styles = {
			{ name = "Cannon" },
			{
				name = "Longshot",
				gains = "40% more range",
				pays = "25% less health",
				passive = "Overpressure",
				times = { range = 1.4, health = 0.75 },
			},
			{
				name = "Quickloader",
				gains = "Reloads 40% faster, 20% more health",
				pays = "Each hit is 40% weaker",
				times = { cooldown = 0.6, damage = 0.6, health = 1.2 },
			},
			{
				name = "Charger",
				gains = "30% more range, 30% more health",
				pays = "Charges for 0.9 seconds before each shot, where everyone sees it. It fires as often as a plain cannon",
				times = { range = 1.3, health = 1.3 },
				sets = { charge = 0.9 },
			},
		},
	},
	Railgun = {
		order = "ABCDCDABDBCA",
		styles = {
			{ name = "Railgun" },
			{
				name = "Heavy rail",
				gains = "40% more damage",
				pays = "Reloads 40% slower",
				times = { damage = 1.4, cooldown = 1.4 },
			},
			{
				name = "Repeater",
				gains = "Reloads 40% faster, 20% more health",
				pays = "Each hit is 40% weaker",
				times = { cooldown = 0.6, damage = 0.6, health = 1.2 },
			},
			{
				name = "Long rail",
				gains = "30% more range",
				pays = "25% less health",
				times = { range = 1.3, health = 0.75 },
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
				pays = "30% less health",
				times = { range = 1.3, health = 0.7 },
				sets = { spread = 1.5 },
			},
			{
				name = "Auto",
				gains = "Reloads 40% faster, 20% more health",
				pays = "Each hit is 40% weaker",
				times = { cooldown = 0.6, damage = 0.6, health = 1.2 },
			},
			{
				name = "Blunderbuss",
				gains = "40% more damage, 30% more health",
				pays = "Reloads 40% slower, 30% less range",
				times = { damage = 1.4, cooldown = 1.4, health = 1.3, range = 0.7 },
			},
		},
	},
	Launcher = {
		order = "ACBDDBACBDCA",
		styles = {
			{ name = "Launcher" },
			{
				name = "Wide burst",
				gains = "The burst reaches 66 studs instead of 44",
				pays = "25% less range, 20% less health",
				times = { range = 0.75, health = 0.8 },
				sets = { splash = 66 },
			},
			{
				name = "Rapid",
				gains = "Reloads 40% faster, 20% more health",
				pays = "Each hit is 40% weaker",
				times = { cooldown = 0.6, damage = 0.6, health = 1.2 },
			},
			{
				name = "Long tube",
				gains = "40% more range",
				pays = "25% less health",
				times = { range = 1.4, health = 0.75 },
			},
		},
	},
	Mortar = {
		order = "ADCBBCDACABD",
		styles = {
			{ name = "Mortar" },
			{
				name = "Siege mortar",
				gains = "40% more damage",
				pays = "Reloads 40% slower",
				times = { damage = 1.4, cooldown = 1.4 },
			},
			{
				name = "Quick fuse",
				gains = "Lands after 1.2 seconds instead of 2",
				pays = "25% less range",
				times = { range = 0.75 },
				sets = { lob = 1.2 },
			},
			{
				name = "Carpet",
				gains = "The burst reaches 120 studs instead of 80",
				pays = "25% less range, 20% less health",
				times = { range = 0.75, health = 0.8 },
				sets = { splash = 120 },
			},
		},
	},
	Flak = {
		order = "ABDCDCBACDAB",
		styles = {
			{ name = "Flak" },
			{
				name = "Airburst",
				gains = "The burst reaches 128 studs instead of 85",
				pays = "25% less range, 20% less health",
				times = { range = 0.75, health = 0.8 },
				sets = { flak = 128 },
			},
			{
				name = "Pom-pom",
				gains = "Reloads 35% faster, 20% more health",
				pays = "Each hit is 35% weaker",
				times = { cooldown = 0.65, damage = 0.65, health = 1.2 },
			},
			{
				name = "High angle",
				gains = "30% more range",
				pays = "25% less health",
				times = { range = 1.3, health = 0.75 },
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
				pays = "20% less range",
				times = { range = 0.8 },
				sets = { seek = 20 },
			},
			{
				name = "Fast lock",
				gains = "Locks in 1.3 seconds instead of 2.5",
				pays = "25% less health",
				times = { health = 0.75 },
				sets = { charge = 1.3 },
			},
			{
				name = "Warhead",
				gains = "30% more damage",
				pays = "Reloads 30% slower",
				times = { damage = 1.3, cooldown = 1.3 },
			},
		},
	},
	Drone = {
		order = "ABCDDCABCDBA",
		styles = {
			{ name = "Drone" },
			{
				name = "Gunship",
				gains = "35% more damage, 30% more health",
				pays = "Reloads 35% slower, 20% less range",
				times = { damage = 1.35, cooldown = 1.35, health = 1.3, range = 0.8 },
			},
			{
				name = "Lookout",
				gains = "40% more range",
				pays = "30% less health",
				times = { range = 1.4, health = 0.7 },
			},
			{
				name = "Buzzer",
				gains = "Fires twice as often, 20% more health",
				pays = "Each hit is 50% weaker",
				times = { cooldown = 0.5, damage = 0.5, health = 1.2 },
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
				pays = "20% less range",
				times = { range = 0.8 },
				sets = { seek = 14 },
			},
			{
				name = "Swarm",
				gains = "Fires twice as often, 20% more health",
				pays = "Each hit is 50% weaker",
				times = { cooldown = 0.5, damage = 0.5, health = 1.2 },
			},
			{
				name = "Long leash",
				gains = "40% more range",
				pays = "25% less health",
				times = { range = 1.4, health = 0.75 },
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
				pays = "30% less health",
				times = { range = 1.5, health = 0.7 },
			},
			{
				name = "Surge",
				gains = "50% more health",
				pays = "30% less range",
				times = { health = 1.5, range = 0.7 },
			},
			{
				name = "Pulse",
				gains = "20% more range",
				pays = "In one pulse a second, so it misses a squadmate who moves out of the aim",
				times = { range = 1.2, damage = 1 / 0.147, cooldown = 1 / 0.147 },
			},
		},
	},
	Blink = {
		order = "ABCDCDABBADC",
		styles = {
			{ name = "Blink" },
			{
				name = "Sturdy",
				gains = "50% more health",
				pays = "40% heavier",
				times = { health = 1.5, weight = 1.4 },
			},
			{
				name = "Quick charge",
				gains = "Works again 30% sooner",
				pays = "30% less health",
				times = { wait = 0.7, health = 0.7 },
			},
			{ name = "Cloaked", pays = "50% heavier", passive = "Cloak", times = { weight = 1.5 } },
		},
	},
	Emp = {
		order = "ACBDBDCADBAC",
		styles = {
			{ name = "EMP" },
			{ name = "Light", gains = "40% lighter", pays = "20% less health", times = { weight = 0.6, health = 0.8 } },
			{
				name = "Long jam",
				gains = "Jams for 40% longer",
				pays = "Takes 30% longer to work again",
				times = { lasts = 1.4, wait = 1.3 },
			},
			{
				name = "Fast cycle",
				gains = "Works again 20% sooner",
				pays = "25% less health",
				times = { wait = 0.8, health = 0.75 },
			},
		},
	},
	Cloak = {
		order = "ABCDDACBCBDA",
		styles = {
			{ name = "Cloak" },
			{
				name = "Sturdy",
				gains = "50% more health",
				pays = "40% heavier",
				times = { health = 1.5, weight = 1.4 },
			},
			{
				name = "Quick cloak",
				gains = "Works again 40% sooner",
				pays = "35% less health",
				times = { wait = 0.6, health = 0.65 },
			},
			{
				name = "Deep cloak",
				gains = "Shimmers only within half the distance",
				pays = "50% heavier",
				times = { far = 0.5, weight = 1.5 },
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
				pays = "25% less health",
				times = { range = 1.4, health = 0.75 },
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
				gains = "40% more health",
				pays = "60% heavier",
				times = { health = 1.4, weight = 1.6 },
			},
			{ name = "Razor", gains = "40% lighter", pays = "20% less health", times = { weight = 0.6, health = 0.8 } },
			{ name = "Shredder", pays = "20% less health", passive = "Shred", times = { health = 0.8 } },
		},
	},
	Fist = {
		order = "ABCDDBCABDCA",
		styles = {
			{ name = "Fist" },
			{
				name = "Hammer",
				gains = "80% more damage",
				pays = "Punches every 1.8 seconds instead of every second",
				times = { damage = 1.8, cooldown = 1.8 },
			},
			{
				name = "Jab",
				gains = "Punches every 0.6 seconds, 20% more health",
				pays = "Each hit is 40% weaker",
				times = { cooldown = 0.6, damage = 0.6, health = 1.2 },
			},
			{
				name = "Long reach",
				gains = "Reaches 100 studs instead of 70",
				pays = "30% less health",
				times = { range = 100 / 70, health = 0.7 },
			},
		},
	},
	RamPlate = {
		order = "ADCBDCBACBAD",
		styles = {
			{ name = "Plow" },
			{
				name = "Spiked",
				gains = "40% lighter",
				pays = "25% less health",
				times = { weight = 0.6, health = 0.75 },
			},
			{ name = "Crumple", pays = "40% heavier", passive = "Crumple zone", times = { weight = 1.4 } },
			{ name = "Braced", pays = "15% less health", passive = "Brace", times = { health = 0.85 } },
		},
	},
	Thruster = {
		order = "ACBDBDACBDCA",
		styles = {
			{ name = "Thruster" },
			{
				name = "Burner",
				gains = "40% lighter",
				pays = "30% less health",
				times = { weight = 0.6, health = 0.7 },
			},
			{ name = "Rocket fist", pays = "20% less health", passive = "Follow-through", times = { health = 0.8 } },
			{ name = "Ramjet", pays = "20% less health", passive = "Ramjet", times = { health = 0.8 } },
		},
	},
	HoverStabilizer = {
		order = "ADBCBACDDBAC",
		styles = {
			{ name = "Stabilizer" },
			{
				name = "Sturdy",
				gains = "50% more health",
				pays = "60% heavier",
				times = { health = 1.5, weight = 1.6 },
			},
			{ name = "Overclocked", pays = "20% less health", passive = "Overclock", times = { health = 0.8 } },
			{ name = "Balanced", pays = "15% less health", passive = "Balance", times = { health = 0.85 } },
		},
	},
	-- What a shield soaks up only grows with its grade, so a style never changes it (Justin, 2027-01-01).
	Shield = {
		order = "ACDBCBDABDAC",
		styles = {
			{ name = "Shield" },
			{ name = "Big", gains = "30% more health", pays = "60% heavier", times = { health = 1.3, weight = 1.6 } },
			{ name = "Light", gains = "40% lighter", pays = "20% less health", times = { weight = 0.6, health = 0.8 } },
			{ name = "Second wind", pays = "15% less health", passive = "Second wind", times = { health = 0.85 } },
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
