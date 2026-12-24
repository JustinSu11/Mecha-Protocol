--!nocheck
-- Bright skies to compare, for the local copy only. Needs the Shots module from bright/shots.luau.
--   local sky = Sweep.sky("Clear", 2)   the sky at brightness level 1, 2 or 3
--   Shots.shot(sky, "B")
local Sweep = {}

local function rgb(r, g, b)
	return Color3.fromRGB(r, g, b)
end

-- What gets brighter from level to level: exposure, sun, how much of the shade light counts, and the light from the sky.
local LEVELS = {
	{ exposure = 0.35, sun = 1, shade = 0.85, diffuse = 0.35, specular = 0.6 },
	{ exposure = 0.6, sun = 1.1, shade = 1, diffuse = 0.6, specular = 0.8 },
	{ exposure = 0.85, sun = 1.25, shade = 1.12, diffuse = 1, specular = 1 },
}

local SKIES = {
	Clear = {
		base = "Clear", clock = 13.6, sun = 3.6,
		ambient = rgb(140, 146, 160), outdoors = rgb(160, 170, 192),
		cover = 0.45, density = 0.35, cloud = rgb(255, 255, 255),
		air = { Density = 0.2, Offset = 0.15, Haze = 0.5, Glare = 0, Color = rgb(200, 220, 242), Decay = rgb(150, 184, 224) },
		grade = { Brightness = 0, Contrast = 0.06, Saturation = 0.12, TintColor = rgb(255, 253, 248) },
	},
	Cloudy = {
		base = "Cloudy", clock = 11, sun = 3.3,
		ambient = rgb(148, 152, 160), outdoors = rgb(172, 178, 192),
		cover = 0.62, density = 0.5, cloud = rgb(255, 255, 255),
		air = { Density = 0.21, Offset = 0.15, Haze = 0.6, Glare = 0, Color = rgb(214, 224, 236), Decay = rgb(176, 194, 218) },
		grade = { Brightness = 0, Contrast = 0.06, Saturation = 0.1, TintColor = rgb(255, 255, 255) },
	},
	GoldenMorning = {
		base = "RustSunset", clock = 8.8, sun = 3.8,
		ambient = rgb(156, 146, 140), outdoors = rgb(184, 172, 164),
		cover = 0.5, density = 0.4, cloud = rgb(255, 238, 214),
		air = { Density = 0.21, Offset = 0.15, Haze = 0.9, Glare = 0.2, Color = rgb(255, 224, 182), Decay = rgb(236, 192, 146) },
		grade = { Brightness = 0, Contrast = 0.06, Saturation = 0.12, TintColor = rgb(255, 249, 238) },
	},
}

local function scale(color, by)
	return Color3.new(math.min(color.R * by, 1), math.min(color.G * by, 1), math.min(color.B * by, 1))
end

function Sweep.sky(name, level)
	local sky, step = SKIES[name], LEVELS[level]
	return {
		base = sky.base,
		attributes = {
			ClockTime = sky.clock,
			Brightness = sky.sun * step.sun,
			Ambient = scale(sky.ambient, step.shade),
			OutdoorAmbient = scale(sky.outdoors, step.shade),
			CloudCover = sky.cover,
			CloudDensity = sky.density,
			CloudColor = sky.cloud,
		},
		YardSky = { SunAngularSize = 11 },
		YardAir = sky.air,
		YardGrade = sky.grade,
		Lighting = {
			ExposureCompensation = step.exposure,
			EnvironmentDiffuseScale = step.diffuse,
			EnvironmentSpecularScale = step.specular,
		},
	}
end

return Sweep
