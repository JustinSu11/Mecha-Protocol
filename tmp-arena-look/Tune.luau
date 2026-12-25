--!nocheck
-- For the test copy only: tries other colors of the ground and other light, on the server in Play.
-- require(game.ServerStorage.NewArena.Tune)("B", "C") sets ground B and light C. "A" is what the game has.
local Lighting = game:GetService("Lighting")
local rgb = Color3.fromRGB

local GROUND = {
	A = {
		Sand = rgb(174, 139, 93),
		Ground = rgb(146, 117, 82),
		Mud = rgb(112, 90, 70),
		Salt = rgb(142, 117, 89),
		Sandstone = rgb(166, 136, 99),
		Cobblestone = rgb(133, 99, 70),
		Asphalt = rgb(87, 70, 55),
	},
	-- One hue, in small steps from the sand to the road, so a border doesn't look cut out.
	B = {
		Sand = rgb(174, 139, 93),
		Ground = rgb(162, 129, 88),
		Mud = rgb(128, 102, 76),
		Salt = rgb(136, 109, 81),
		Sandstone = rgb(171, 137, 93),
		Cobblestone = rgb(150, 118, 80),
		Asphalt = rgb(108, 86, 65),
	},
	-- The same, with darker roads.
	C = {
		Sand = rgb(174, 139, 93),
		Ground = rgb(152, 121, 84),
		Mud = rgb(117, 93, 70),
		Salt = rgb(122, 97, 73),
		Sandstone = rgb(170, 136, 92),
		Cobblestone = rgb(144, 112, 76),
		Asphalt = rgb(98, 78, 59),
	},
}
-- The shade gets darker from A to C, and the haze thinner.
local LIGHT = {
	A = {
		ambient = rgb(200, 194, 188),
		outdoors = rgb(222, 216, 210),
		sun = 3.6,
		exposure = 0.5,
		density = 0.12,
		haze = 0.5,
		contrast = -0.05,
		saturation = 0.16,
	},
	B = {
		ambient = rgb(146, 143, 144),
		outdoors = rgb(164, 161, 162),
		sun = 4.2,
		exposure = 0.55,
		density = 0.08,
		haze = 0.3,
		contrast = 0.05,
		saturation = 0.18,
	},
	C = {
		ambient = rgb(108, 108, 114),
		outdoors = rgb(126, 126, 132),
		sun = 4.8,
		exposure = 0.6,
		density = 0.05,
		haze = 0.2,
		contrast = 0.1,
		saturation = 0.2,
	},
}

return function(ground, light)
	for name, color in GROUND[ground] do
		workspace.Terrain:SetMaterialColor(Enum.Material[name], color)
	end
	local set = LIGHT[light]
	Lighting.Ambient, Lighting.OutdoorAmbient = set.ambient, set.outdoors
	Lighting.Brightness, Lighting.ExposureCompensation = set.sun, set.exposure
	for _, item in Lighting:GetChildren() do
		if item:IsA("Atmosphere") then
			item.Density, item.Haze = set.density, set.haze
		elseif item:IsA("ColorCorrectionEffect") and item.Enabled then
			item.Contrast, item.Saturation = set.contrast, set.saturation
			print("ARENATEST the grade is", item.Name)
		end
	end
	print(`ARENATEST ground {ground}, light {light}`)
end
