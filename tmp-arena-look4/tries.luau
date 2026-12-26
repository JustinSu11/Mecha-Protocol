-- Other light to try in the window: what differs from the Clear sky in Skies.luau. The first is the one in the code.
return {
	{},
	-- As much light in the shade and as much haze as before.
	{
		sun = 4.9,
		ambient = Color3.fromRGB(168, 164, 163),
		outdoors = Color3.fromRGB(188, 184, 183),
		["air.density"] = 0.12,
		["air.haze"] = 1.6,
	},
	-- Even less than now.
	{
		sun = 5.9,
		ambient = Color3.fromRGB(132, 130, 132),
		outdoors = Color3.fromRGB(150, 148, 150),
		["air.density"] = 0.09,
		["air.haze"] = 0.9,
	},
}
