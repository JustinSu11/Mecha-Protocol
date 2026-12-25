--!strict
-- The light of each shot of the Kingpin film, by the shot's name. Every lamp was measured alone in Studio, and mixed so that
-- the shot comes closest to the approved film. Only numbers and colors, so that new values can be pasted in.
local KingpinLooks = {}

export type Lamp = {
	-- Seen from the crate or the gun, or from the middle of the letters if it `stays`.
	at: Vector3,
	color: string,
	brightness: number,
	range: number,
	-- What it rises and falls with: "fire" or a name of KingpinLamps. Without it, it is steady.
	follows: string?,
	stays: boolean?,
}
export type Look = {
	ambient: string,
	sun: number,
	tint: string,
	-- Where the sun comes from, in the shot's own axes.
	from: Vector3,
	-- How much metal reflects. It can't go over 1, so a higher exposure makes room for bright gold.
	specular: number,
	exposure: number,
	-- How bright the yard's own lamps are, 1 = as by day.
	yard: number,
	lamps: { Lamp },
}

-- "day" is how the day shot ends.
local LOOKS: { [string]: Look } = {
	day = {
		ambient = "4C3A38",
		sun = 0,
		tint = "FFFFFF",
		from = Vector3.new(0.5, 0.66, -0.56),
		specular = 0.079,
		exposure = 1,
		yard = 0.25,
		lamps = {},
	},
	fall = {
		ambient = "463C46",
		sun = 1.35,
		tint = "4E00FF",
		from = Vector3.new(0.16, 0.3, 0.94),
		specular = 1,
		exposure = 1,
		yard = 0,
		lamps = {
			{ at = Vector3.new(34, 30, -34), color = "FFCF95", brightness = 0.6, range = 60 },
			{ at = Vector3.new(-6, -26, -26), color = "FF7C6F", brightness = 0.75, range = 60, follows = "fire" },
		},
	},
	wide = {
		ambient = "2B1F1D",
		sun = 0.833,
		tint = "C7C7FF",
		from = Vector3.new(0.1, 0.602, 0.792),
		specular = 0.912,
		exposure = 2,
		yard = 0.125,
		lamps = {
			{ at = Vector3.new(18, 66, -80), color = "FFC8E3", brightness = 0.26, range = 120 },
			{ at = Vector3.new(70, 56, 37), color = "EBB4FF", brightness = 0.6, range = 120 },
			{ at = Vector3.new(-42, 16, -17), color = "FF8686", brightness = 0.25, range = 60, follows = "red" },
			{ at = Vector3.new(0, 5, -20), color = "FF616F", brightness = 0.125, range = 60, follows = "red" },
			{ at = Vector3.new(-20, 5, 10), color = "FF616F", brightness = 0.125, range = 60, follows = "red" },
			{ at = Vector3.new(20, 5, 10), color = "FF616F", brightness = 0.125, range = 60, follows = "red" },
		},
	},
	land = {
		ambient = "2B1F1D",
		sun = 0.833,
		tint = "C7C7FF",
		from = Vector3.new(0.1, 0.602, 0.792),
		specular = 0.912,
		exposure = 2,
		yard = 0.125,
		lamps = {
			{ at = Vector3.new(18, 66, -80), color = "FFC8E3", brightness = 0.26, range = 120 },
			{ at = Vector3.new(70, 56, 37), color = "EBB4FF", brightness = 0.6, range = 120 },
			{ at = Vector3.new(-42, 16, -17), color = "FF8686", brightness = 0.25, range = 60, follows = "red" },
			{ at = Vector3.new(0, 5, -20), color = "FF616F", brightness = 0.125, range = 60, follows = "red" },
			{ at = Vector3.new(-20, 5, 10), color = "FF616F", brightness = 0.125, range = 60, follows = "red" },
			{ at = Vector3.new(20, 5, 10), color = "FF616F", brightness = 0.125, range = 60, follows = "red" },
		},
	},
	lock = {
		ambient = "222024",
		sun = 0.625,
		tint = "C1CCFF",
		from = Vector3.new(0.1, 0.602, 0.792),
		specular = 1,
		exposure = 2,
		yard = 0.125,
		lamps = {
			{ at = Vector3.new(7, 34, -38), color = "FFD5C5", brightness = 0.135, range = 60 },
			{ at = Vector3.new(70, 56, 37), color = "DCC7FF", brightness = 0.7, range = 120 },
			{ at = Vector3.new(-80, 31, -42), color = "FFAA7C", brightness = 0.2, range = 120 },
			{ at = Vector3.new(0, 5, -20), color = "FF5966", brightness = 0.075, range = 60 },
			{ at = Vector3.new(-20, 5, 10), color = "FF5966", brightness = 0.075, range = 60 },
			{ at = Vector3.new(20, 5, 10), color = "FF5966", brightness = 0.075, range = 60 },
			{ at = Vector3.new(0, 20, -24), color = "FF3F3F", brightness = 0.9, range = 40, follows = "gems" },
		},
	},
	open = {
		ambient = "241F21",
		sun = 0.883,
		tint = "B0C0FF",
		from = Vector3.new(0.1, 0.602, 0.792),
		specular = 0.912,
		exposure = 2,
		yard = 0.125,
		lamps = {
			{ at = Vector3.new(70, 56, 37), color = "FFADEB", brightness = 0.6, range = 120 },
			{ at = Vector3.new(0, 40, 0), color = "FF6371", brightness = 0.9, range = 60, follows = "red" },
			{ at = Vector3.new(0, 20, -1), color = "FF5E66", brightness = 0.675, range = 60, follows = "inside" },
			{ at = Vector3.new(0, 5, -20), color = "FF5260", brightness = 0.15, range = 60 },
			{ at = Vector3.new(-20, 5, 10), color = "FF5260", brightness = 0.15, range = 60 },
			{ at = Vector3.new(20, 5, 10), color = "FF5260", brightness = 0.15, range = 60 },
		},
	},
	rise = {
		ambient = "261E1D",
		sun = 0.667,
		tint = "B1BCFF",
		from = Vector3.new(0.1, 0.602, 0.792),
		specular = 0.82,
		exposure = 2,
		yard = 0.125,
		lamps = {
			{ at = Vector3.new(70, 56, 37), color = "868BFF", brightness = 1.25, range = 120, follows = "hole" },
			{ at = Vector3.new(-80, 31, -42), color = "9082FF", brightness = 0.36, range = 120 },
			{ at = Vector3.new(18, 66, -80), color = "CFC6FF", brightness = 0.5, range = 120, follows = "floods" },
			{ at = Vector3.new(0, 40, 0), color = "FF6371", brightness = 0.9, range = 60, follows = "red" },
			{ at = Vector3.new(0, 20, -1), color = "AA45FF", brightness = 0.375, range = 60, follows = "hole" },
			{ at = Vector3.new(0, 5, -20), color = "FF5966", brightness = 0.075, range = 60 },
			{ at = Vector3.new(-20, 5, 10), color = "FF5966", brightness = 0.075, range = 60 },
			{ at = Vector3.new(20, 5, 10), color = "FF5966", brightness = 0.075, range = 60 },
		},
	},
	build = {
		ambient = "35313C",
		sun = 0.667,
		tint = "C9D3FF",
		from = Vector3.new(-0.331, 0.331, -0.883),
		specular = 0.894,
		exposure = 1,
		yard = 0,
		lamps = {
			{ at = Vector3.new(10, -60, 40), color = "893FFF", brightness = 0.8, range = 120 },
			{ at = Vector3.new(-30, 30, -80), color = "ADBCFF", brightness = 0.48, range = 120 },
			{ at = Vector3.new(60, 70, 20), color = "D5D5FF", brightness = 0.48, range = 120 },
		},
	},
	m1 = {
		ambient = "35313C",
		sun = 0.667,
		tint = "C9D3FF",
		from = Vector3.new(-0.331, 0.331, -0.883),
		specular = 0.894,
		exposure = 1.4,
		yard = 0,
		lamps = {
			{ at = Vector3.new(10, -60, 40), color = "893FFF", brightness = 0.8, range = 120 },
			{ at = Vector3.new(-30, 30, -80), color = "ADBCFF", brightness = 0.48, range = 120 },
			{ at = Vector3.new(60, 70, 20), color = "D5D5FF", brightness = 0.48, range = 120 },
		},
	},
	m2 = {
		ambient = "2F2522",
		sun = 0.243,
		tint = "FFB3F1",
		from = Vector3.new(0.137, -0.824, 0.549),
		specular = 0.82,
		exposure = 1.4,
		yard = 0,
		lamps = {
			{ at = Vector3.new(30, 36, 10), color = "D3E1FF", brightness = 0.9, range = 60 },
			{ at = Vector3.new(0, 0, 9), color = "96A4FF", brightness = 0.788, range = 60 },
			{ at = Vector3.new(-30, 30, -80), color = "AAAAFF", brightness = 1, range = 120 },
		},
	},
	show = {
		ambient = "2B1047",
		sun = 1.012,
		tint = "E2E0FF",
		from = Vector3.new(0.1, 0.602, 0.792),
		specular = 1,
		exposure = 1,
		yard = 0.25,
		lamps = {
			-- In front of the gun, and on the ground in front of the letters.
			{ at = Vector3.new(12.2, 12.3, -35.4), color = "E8D6DC", brightness = 4.5, range = 100 },
			{ at = Vector3.new(-75, 50, -80), color = "A9BCFF", brightness = 1.2, range = 120, stays = true },
			{ at = Vector3.new(75, 50, -80), color = "A9BCFF", brightness = 1.2, range = 120, stays = true },
			{
				at = Vector3.new(64.3, 10, -28.3),
				color = "8E76FF",
				brightness = 7.189,
				range = 120,
				follows = "violet",
			},
			{
				at = Vector3.new(164.3, 25, -72.3),
				color = "8E76FF",
				brightness = 7.189,
				range = 120,
				follows = "violet",
			},
			{ at = Vector3.new(-19.7, -9, -7.3), color = "9F96FF", brightness = 3.509, range = 120, follows = "blast" },
			{
				at = Vector3.new(-125, 26, -34),
				color = "C5A5FF",
				brightness = 1.966,
				range = 120,
				follows = "blast",
				stays = true,
			},
			{
				at = Vector3.new(0, 26, -34),
				color = "C5A5FF",
				brightness = 1.966,
				range = 120,
				follows = "blast",
				stays = true,
			},
			{
				at = Vector3.new(125, 26, -34),
				color = "C5A5FF",
				brightness = 1.966,
				range = 120,
				follows = "blast",
				stays = true,
			},
		},
	},
}

-- The yard while the crate still burns its way down.
LOOKS.punch = LOOKS.wide

KingpinLooks.LOOKS = LOOKS
-- The glow around bright things. The film's pictures have theirs in them.
KingpinLooks.BLOOM = { intensity = 0.3, size = 24, threshold = 2 }

return KingpinLooks
