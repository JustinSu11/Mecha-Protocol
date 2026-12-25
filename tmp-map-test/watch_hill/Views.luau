-- Made by map_kit.py: the cameras, and the wreck on each site with its quarter turns.
return {
	views = {
		hero = { from = Vector3.new(1552, 120, 3068), at = Vector3.new(1145, 89, 2154), wide = 76 },
		air = { from = Vector3.new(0, 6625, 11375), at = Vector3.new(0, 0, 1250), wide = 75 },
		low = { from = Vector3.new(1909, 125, -2630), at = Vector3.new(1322, 32, -1821), wide = 70 },
		back = { from = Vector3.new(-3232, 125, -338), at = Vector3.new(-2238, -32, -234), wide = 70 },
		far = { from = Vector3.new(5625, 125, 1193), at = Vector3.new(4647, 189, 986), wide = 70 },
		edge = { from = Vector3.new(3937, 150, -4692), at = Vector3.new(4196, 288, -5658), wide = 76 },
	},
	roll = {
		{ "Town", 2 },
		{ "PowerPlant", 1 },
		{ "Antennas", 1 },
		{ "Refinery", 3 },
		{ "Harbor", 2 },
		{ "BuildingSite", 1 },
		{ "ContainerYard", 1 },
		{ "TankFarm", 1 },
		{ "Quarry", 0 },
		{ "TrainWreck", 2 },
	},
}
