--!strict
-- The light of each shot of the Kingpin film. Only numbers and colors, so that new values can be pasted in.
-- `from` is where the sun comes from, in the shot's own axes. A lamp's `at` is seen from the crate or the gun.
-- `follows` is what a lamp rises and falls with: "fire" or "heat". Other names keep it steady.
local KingpinLooks = {}

export type Lamp = {
	at: Vector3,
	color: string, -- hex, or "fire"
	brightness: number,
	range: number,
	follows: string?,
}
export type Bloom = { intensity: number, size: number, threshold: number }
export type Look = {
	ambient: string,
	outdoor: string,
	sun: number,
	tint: string,
	from: Vector3,
	spec: number,
	diffuse: number,
	exposure: number,
	-- How bright the yard's own lamps are, 1 = as by day.
	glow: number,
	bloom: Bloom,
	lamps: { Lamp },
}
-- The day shot takes its light from the bright day and the eclipse.
export type Looks = { day: { bloom: Bloom }, fall: Look, yard: Look, void: Look, show: Look }

local LOOKS: Looks = {
	day = {
		bloom = { intensity = 0.3, size = 30, threshold = 1.6 },
	},
	fall = {
		ambient = "2A2A48",
		outdoor = "343A6A",
		sun = 3,
		tint = "8F7CFF",
		from = Vector3.new(0.16, 0.30, 0.94),
		spec = 1,
		diffuse = 0.8,
		exposure = 0.2,
		glow = 0.4,
		bloom = { intensity = 0.6, size = 32, threshold = 1 },
		lamps = {
			{ at = Vector3.new(-6, -26, -26), color = "fire", brightness = 14, range = 60, follows = "fire" },
			{ at = Vector3.new(34, 30, -34), color = "FFD9A0", brightness = 6, range = 60 },
			{ at = Vector3.new(-34, 20, -30), color = "9FA8FF", brightness = 5, range = 60 },
		},
	},
	yard = {
		ambient = "20294C",
		outdoor = "2C3A70",
		sun = 2,
		tint = "C8D6FF",
		from = Vector3.new(28, 24, 17),
		spec = 0.6,
		diffuse = 0.4,
		exposure = 0.2,
		glow = 0.4,
		bloom = { intensity = 0.8, size = 36, threshold = 1 },
		lamps = {
			{ at = Vector3.new(-26, 34, -30), color = "FFE2B8", brightness = 7, range = 60 },
			{ at = Vector3.new(34, 26, -26), color = "8F9CFF", brightness = 5, range = 60 },
			{ at = Vector3.new(0, 6, -28), color = "FF3B3B", brightness = 7, range = 60, follows = "heat" },
			{ at = Vector3.new(-30, 6, 6), color = "FF3B3B", brightness = 6, range = 60, follows = "heat" },
			{ at = Vector3.new(30, 6, 6), color = "FF3B3B", brightness = 6, range = 60, follows = "heat" },
		},
	},
	void = {
		ambient = "14101F",
		outdoor = "14101F",
		sun = 2.2,
		tint = "9FC4FF",
		from = Vector3.new(0.5, 0.75, 0.45),
		spec = 1,
		diffuse = 0.3,
		exposure = 0.25,
		glow = 0.4,
		bloom = { intensity = 0.8, size = 30, threshold = 0.95 },
		lamps = {
			{ at = Vector3.new(6, 9, 14), color = "7A3CFF", brightness = 8, range = 60 },
			{ at = Vector3.new(10, 6, -8), color = "FFE6D0", brightness = 3, range = 60 },
			{ at = Vector3.new(14, -8, -4), color = "9F7CFF", brightness = 4, range = 60 },
		},
	},
	show = {
		ambient = "20294C",
		outdoor = "2C3A70",
		sun = 1.6,
		tint = "C8D6FF",
		from = Vector3.new(0.55, 0.7, 0.45),
		spec = 0.7,
		diffuse = 0.4,
		exposure = 0.2,
		glow = 0.4,
		bloom = { intensity = 0.8, size = 36, threshold = 1 },
		lamps = {},
	},
}

-- Which look each shot has.
local LOOK_OF: { [string]: string } = {
	day = "day",
	fall = "fall",
	punch = "fall",
	wide = "yard",
	land = "yard",
	lock = "yard",
	open = "yard",
	rise = "yard",
	build = "void",
	m1 = "void",
	m2 = "void",
	show = "show",
}

KingpinLooks.LOOKS = LOOKS
KingpinLooks.LOOK_OF = LOOK_OF

return KingpinLooks
