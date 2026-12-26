-- Other light to try in the window: what differs from the Clear sky in Skies.luau. The first is the one in the code.
return {
	{},
	-- A stronger sun.
	{ sun = 5.7 },
	-- A stronger sun and a deeper shade.
	{
		sun = 5.7,
		ambient = Color3.fromRGB(148, 146, 148),
		outdoors = Color3.fromRGB(168, 166, 168),
	},
}
