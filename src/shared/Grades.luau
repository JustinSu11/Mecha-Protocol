--!strict
-- The part grades above Junk: their names, and the name of each grade's version of every part.
-- Grades 7 and up join the lists once they are designed.
local Grades = {}

-- Grade 1 is Junk. A part's ID is its grade's name and then its job, such as MilitaryCannon.
Grades.names = { "Junk", "Salvage", "Street", "Riot", "Military", "Siege" }

-- How much Power and strength each grade adds, as a share of the Junk value.
Grades.STEP = 0.05

-- By job, from grade 2 up.
local parts: { [string]: { string } } = {
	Cpu = { "Secondhand Brain", "Backseat Driver", "Ringleader", "War Room", "Mastermind" },
	Frame = { "Patched Frame", "Roll Cage", "Barricade Frame", "Steel Core", "Bunker Block" },
	Plate = { "Car Door", "Garage Door", "Crowd Shield", "Field Plate", "Blast Door" },
	RamPlate = { "Bull Bar", "Road Grader", "Crowd Breaker", "Mine Plow", "Gate Crusher" },
	Beam = { "Mended Axle", "Truck Axle", "Barrier Beam", "Gun Carriage", "Bridge Girder" },
	Leg = { "Jack Stand", "Lift Leg", "Stomper", "Marching Leg", "Pile Driver" },
	SpiderLeg = { "Rake Crawler", "Alley Crawler", "Picket Crawler", "Recon Crawler", "Trench Crawler" },
	Wheel = { "Patched Tire", "Racing Slick", "Armored Wheel", "Convoy Wheel", "Juggernaut Wheel" },
	Track = { "Tractor Tread", "Paver Tread", "Crowd Roller", "Tank Tread", "Fortress Tread" },
	HoverPad = { "Shop Fan", "Turbo Fan", "Downwash", "Lift Fan", "Storm Fan" },
	Hinge = { "Gate Hinge", "Trunk Hinge", "Vault Hinge", "Turret Ring", "Drawbridge" },
	BallJoint = { "Trailer Ball", "Steering Knuckle", "Swivel Guard", "Gimbal Mount", "Titan Socket" },
	Arm = { "Engine Hoist", "Tow Arm", "Barricade Arm", "Loader Arm", "Wrecking Arm" },
	Tail = { "Cable Tail", "Bike Chain", "Lockdown Tail", "Tether Tail", "Anchor Chain" },
	Cannon = { "Second Shot", "Block Party", "Riot Act", "Longbow", "Wallbreaker" },
	Blade = { "Table Saw", "Chop Shop", "Crowd Cutter", "Bayonet", "Gate Cutter" },
	Fist = { "Cinder Block", "Knuckle Duster", "Hard Hat", "Battering Fist", "Demolition Ball" },
	MachineGun = { "Nail Gun", "Rush Hour", "Crowd Control", "Field Gun", "Hailstorm" },
	Thruster = { "Welding Tank", "Nitro Bottle", "Sprint Burner", "Afterburner", "Siege Rocket" },
	HoverStabilizer = { "Flywheel", "Disc Brake", "Steady Hand", "Gyroscope", "Counterweight" },
}

Grades.parts = parts

return Grades
