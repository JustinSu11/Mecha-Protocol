-- Other light to try in the window: what differs from the Clear sky in Skies.luau. The first is the one in the code.
return {
	{},
	-- Brighter shade, and more air in the distance.
	{
		ambient = Color3.fromRGB(168, 164, 163),
		outdoors = Color3.fromRGB(188, 184, 183),
		["air.density"] = 0.1,
		["air.haze"] = 0.9,
	},
	-- The shade of 1, and warm dust far away.
	{
		["air.density"] = 0.12,
		["air.haze"] = 1.6,
		["air.color"] = Color3.fromRGB(236, 214, 186),
	},
	-- Both.
	{
		ambient = Color3.fromRGB(168, 164, 163),
		outdoors = Color3.fromRGB(188, 184, 183),
		sun = 4.5,
		["air.density"] = 0.14,
		["air.haze"] = 1.3,
		["air.color"] = Color3.fromRGB(228, 218, 206),
	},
}
