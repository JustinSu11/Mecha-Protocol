-- Made by map_kit.py: the cameras, and the wreck on each site with its quarter turns.
return {
	views = {
		hero = { from = Vector3.new(-378, 120, 3160), at = Vector3.new(-169, 336, 2182), wide = 66 },
		air = { from = Vector3.new(0, 6625, 11375), at = Vector3.new(0, 0, 1250), wide = 75 },
		low = { from = Vector3.new(4005, 125, -536), at = Vector3.new(3010, 590, -432), wide = 70 },
		back = { from = Vector3.new(-2480, 125, -1062), at = Vector3.new(-1529, 599, -753), wide = 70 },
		far = { from = Vector3.new(2480, 125, 4692), at = Vector3.new(2073, 226, 3779), wide = 70 },
		edge = { from = Vector3.new(-5756, 150, 2095), at = Vector3.new(-6463, 300, 2802), wide = 76 },
	},
	roll = {
		{ "Harbor", 3 },
		{ "Refinery", 3 },
		{ "ContainerYard", 3 },
		{ "PowerPlant", 0 },
		{ "Town", 1 },
		{ "TrainWreck", 0 },
		{ "RobotWreck", 3 },
		{ "CrushedCars", 2 },
		{ "BuildingSite", 0 },
		{ "TankFarm", 3 },
	},
}
