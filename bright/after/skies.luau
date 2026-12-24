--!nocheck
-- Test tool for the pictures, not game code. Puts a sky from src/shared/Skies.luau in place with the same steps as
-- applySky in src/server/ArenaRotation.luau at 30e292f. Works in Edit, or on the server in Play.
local Lighting = game:GetService("Lighting")

return function(name)
	local Skies = require(game.ReplicatedStorage.Shared.Skies)
	local sky = Skies.list[name]
	local function swap(effect, called)
		local old = Lighting:FindFirstChild(called)
		if old then
			old:Destroy()
		end
		effect.Name = called
		effect.Parent = Lighting
	end
	local clouds = workspace.Terrain:FindFirstChild("YardClouds") or Instance.new("Clouds")
	clouds.Name = "YardClouds"
	clouds.Cover, clouds.Density, clouds.Color = sky.clouds.cover, sky.clouds.density, sky.clouds.color
	clouds.Enabled = sky.clouds.cover > 0
	clouds.Parent = workspace.Terrain
	local dome = Instance.new("Sky")
	dome.SkyboxBk, dome.SkyboxDn, dome.SkyboxFt = "", "", ""
	dome.SkyboxLf, dome.SkyboxRt, dome.SkyboxUp = "", "", ""
	swap(dome, "YardSky")
	local air = Instance.new("Atmosphere")
	air.Density, air.Haze, air.Glare = sky.air.density, sky.air.haze, sky.air.glare
	air.Color, air.Decay = sky.air.color, sky.air.decay
	swap(air, "YardAir")
	local grade = Instance.new("ColorCorrectionEffect")
	grade.Contrast, grade.Saturation, grade.TintColor = sky.grade.contrast, sky.grade.saturation, sky.grade.tint
	swap(grade, "YardGrade")
	Lighting.ClockTime, Lighting.Brightness = sky.clock, sky.sun
	Lighting.Ambient, Lighting.OutdoorAmbient = sky.ambient, sky.outdoors
	Lighting.ExposureCompensation = Skies.EXPOSURE
	Lighting.EnvironmentDiffuseScale = Skies.DIFFUSE
	Lighting.EnvironmentSpecularScale = Skies.SPECULAR
	workspace.GlobalWind = sky.wind
	workspace.SoloYard.Arena.Layout:SetAttribute("Sky", name)
	return name
end
