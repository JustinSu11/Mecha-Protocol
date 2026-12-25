-- Made by map_kit.py: the cameras, and the wreck on each site with its quarter turns.
return {
	views = {
		hero = { from = Vector3.new(1620, 120, 248), at = Vector3.new(635, 267, 74), wide = 66 },
		air = { from = Vector3.new(0, 6625, 11375), at = Vector3.new(0, 0, 1250), wide = 75 },
		low = { from = Vector3.new(-1993, 125, -2729), at = Vector3.new(-1463, 213, -1881), wide = 70 },
		back = { from = Vector3.new(-2168, 125, 2594), at = Vector3.new(-1608, 281, 1765), wide = 70 },
		far = { from = Vector3.new(4181, 125, -3640), at = Vector3.new(3393, 1338, -3024), wide = 70 },
		edge = { from = Vector3.new(-1064, 150, -6032), at = Vector3.new(-1637, 293, -6851), wide = 76 },
	},
	roll = {
		{ "RobotWreck", 2 },
		{ "Refinery", 2 },
		{ "TankFarm", 3 },
		{ "Antennas", 0 },
		{ "PowerPlant", 0 },
		{ "ContainerYard", 0 },
		{ "TrainWreck", 0 },
		{ "CrushedCars", 1 },
		{ "BuildingSite", 0 },
		{ "Town", 1 },
	},
}
