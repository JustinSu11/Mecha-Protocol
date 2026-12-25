-- Made by map_kit.py: the cameras, and the wreck on each site with its quarter turns.
return {
	views = {
		hero = { from = Vector3.new(305, 120, 3418), at = Vector3.new(200, 208, 2423), wide = 66 },
		air = { from = Vector3.new(0, 6625, 11375), at = Vector3.new(0, 0, 1250), wide = 75 },
		low = { from = Vector3.new(2814, 126, -1577), at = Vector3.new(1948, 159, -1076), wide = 70 },
		back = { from = Vector3.new(-2970, 125, -1270), at = Vector3.new(-2056, 206, -864), wide = 70 },
		far = { from = Vector3.new(5254, 125, 2385), at = Vector3.new(4341, 256, 1979), wide = 70 },
		edge = { from = Vector3.new(6125, 150, -0), at = Vector3.new(7031, 306, -423), wide = 76 },
	},
	roll = {
		{ "RobotWreck", 2 },
		{ "Town", 2 },
		{ "ContainerYard", 2 },
		{ "Antennas", 3 },
		{ "TrainWreck", 1 },
		{ "Harbor", 0 },
		{ "BuildingSite", 2 },
		{ "Quarry", 2 },
		{ "CrushedCars", 2 },
		{ "TankFarm", 0 },
	},
}
