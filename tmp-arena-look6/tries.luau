-- Other light to try in the window: what differs from the Clear sky in Skies.luau. The first is the one in the code.
return {
	{},
	-- The light of round 16.
	{
		sun = 5.4,
		ambient = Color3.fromRGB(150, 147, 148),
		outdoors = Color3.fromRGB(170, 167, 168),
		["air.density"] = 0.1,
		["air.haze"] = 1.2,
		["air.color"] = Color3.fromRGB(228, 218, 206),
		["air.decay"] = Color3.fromRGB(200, 184, 170),
		["grade.saturation"] = 0.18,
	},
	-- As dark in the shade as now, with a stronger sun.
	{
		sun = 6.6,
	},
}
