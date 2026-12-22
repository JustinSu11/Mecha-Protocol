--!strict
-- How the lightning dragon on the second Forbidden EMP moves, and the colors of its lightning. Justin approved the film in
-- docs/references/lightning-dragon on 2026-12-22, and the numbers in the lists below were taken from it.
-- `src/client/LightningDragon.luau` plays this, and models/parts/ForbiddenEmp2.py builds the model. Everything is in studs from
-- the middle of the part, and in seconds.
local EffectColor = require("./EffectColor")

local LightningDragon = {}

LightningDragon.ID = "ForbiddenEmp2"

-- Every color of the effect. The dragon and the boulders have theirs in the model, where players can paint them.
LightningDragon.COLORS = {
	-- The hot middle of a spark, and the light around it.
	spark = { 225, 238, 255 },
	halo = { 74, 125, 255 },
	-- The cracks in the scales and the boulders, the eyes, and the charge that runs through them.
	cracks = { 88, 156, 255 },
	-- The core that holds the boulders up, and the dust it pulls in.
	core = { 138, 92, 255 },
	dust = { 160, 130, 255 },
	-- The disk around the core: white-hot where the gas is about to fall in, then pink, then the purple of the core.
	hot = { 255, 236, 250 },
	warm = { 255, 96, 214 },
}

local painted: { [number]: { [string]: { number } } } = {}

-- The colors of the effect on a part whose owner picked this palette number for its effects, or the usual ones.
function LightningDragon.colors(paint: unknown): { [string]: { number } }
	local picked = EffectColor.of(paint)
	if not picked or type(paint) ~= "number" then
		return LightningDragon.COLORS
	end
	local made = painted[paint]
	if not made then
		made = {}
		for name, color in LightningDragon.COLORS :: { [string]: { number } } do
			made[name] = EffectColor.tint(color, picked)
		end
		painted[paint] = made
	end
	return made
end

export type Ring = {
	color: string,
	-- How far it is from the middle of the core, and how wide its light is, in studs.
	radius: number,
	wide: number,
	-- How many streaks of light it has, and how often each goes around in a second.
	streaks: number,
	turns: number,
	bright: number,
	clear: number,
	-- Phones and mechs further away leave this one out.
	extra: boolean,
}

-- How far the disk leans, around x and z.
LightningDragon.LEAN = { 0.34, 0.3 }
-- The black hole has no picture of its own. Its disk is made of thin rings of gas, which are faster and hotter toward the middle.
-- Seen in Studio: below zero, they turn the way the dust flies.
LightningDragon.DISK = {
	{ color = "hot", radius = 1.5, wide = 0.32, streaks = 4, turns = -1, bright = 1.5, clear = 0, extra = false },
	{ color = "hot", radius = 1.85, wide = 0.36, streaks = 4, turns = -0.72, bright = 1.3, clear = 0.05, extra = true },
	{
		color = "warm",
		radius = 2.25,
		wide = 0.45,
		streaks = 4,
		turns = -0.54,
		bright = 1.4,
		clear = 0.2,
		extra = false,
	},
	{ color = "warm", radius = 2.75, wide = 0.5, streaks = 6, turns = -0.4, bright = 1.1, clear = 0.25, extra = true },
	{ color = "core", radius = 3.3, wide = 0.9, streaks = 6, turns = -0.3, bright = 2, clear = 0.1, extra = false },
	{ color = "core", radius = 3.95, wide = 0.9, streaks = 6, turns = -0.23, bright = 1.4, clear = 0.25, extra = true },
	{ color = "core", radius = 4.7, wide = 1, streaks = 8, turns = -0.18, bright = 0.9, clear = 0.4, extra = true },
} :: { Ring }
-- The hole bends the light of the disk's far side over its top and under its bottom: a thin bright edge, a gap, and one band
-- that fades outward. They always face the camera.
LightningDragon.LENS = {
	{ color = "hot", radius = 1.29, wide = 0.05, streaks = 0, turns = 0, bright = 1.3, clear = 0, extra = false },
} :: { Ring }
-- The band is made of many thin rings, each a little fainter than the one inside it, so that nobody sees single rings.
local BANDS, BAND_FROM, BAND_TO = 12, 1.42, 2.7
for i = 0, BANDS - 1 do
	local share, step = i / (BANDS - 1), (BAND_TO - BAND_FROM) / (BANDS - 1)
	table.insert(LightningDragon.LENS, {
		color = if share < 0.6 then "warm" else "core",
		radius = BAND_FROM + step * i,
		wide = step * 1.1,
		streaks = 0,
		turns = 0,
		bright = 1.25,
		clear = 1 - 0.8 * (1 - share) ^ 1.7,
		extra = share > 0.7,
	})
end
-- The soft glows: behind all of it, in the disk, and on the foot below it. This is how wide each is.
LightningDragon.GLOWS = { behind = 8, disk = 11, foot = 6 }
-- How far the top of the foot is below the core.
LightningDragon.FOOT = -2.15
-- The boulders that lose dust to the core, in long bent streams.
LightningDragon.STREAMS = { "Rock3", "Rock4", "Rock6", "Rock11", "Rock12" }

-- Everything starts over after this long.
LightningDragon.SECONDS = 8
-- The middle of the core.
LightningDragon.CORE = { 0, -2.2, 0 }

export type Bone = { at: { number }, sway: { { number } } }
export type Gap = { rock: string, at: { number }, other: string, to: { number } }

-- stylua: ignore
-- Where each bone is, and how it moves: along x, y and z, and then how far it turns around each of them. The five numbers are
-- a steady part, and how much of the cosine and the sine of one and of two turns a loop it has.
LightningDragon.bones = {
	Spine1 = { at = { -1.84, 4.713, -4.36 }, sway = { { 0, 0, -0.72, 0, 0 }, { -0.113, 0.113, 0.165, 0, 0.096 }, { 0.2, -0.2, 0, 0, 0 }, { -0.022, 0.025, 0.045, -0.001, -0.069 }, { 0.007, -0.012, 0.495, 0.004, -0.004 }, { 0.006, 0.003, 0.03, -0.001, 0.017 } } },
	Spine2 = { at = { -1.524, 4.518, -3.022 }, sway = { { 0.022, -0.03, -0.501, 0.009, -0.003 }, { -0.095, 0.098, 0.131, -0.003, 0.095 }, { 0.183, -0.19, -0.055, 0.006, 0.002 }, { 0.017, -0.021, -0.024, 0.004, 0.004 }, { 0.043, -0.051, 0.124, 0.008, 0.001 }, { -0.01, 0.012, 0.014, -0.002, -0.002 } } },
	Spine3 = { at = { -0.311, 3.552, -1.656 }, sway = { { 0.103, -0.12, -0.411, 0.017, 0.007 }, { -0.07, 0.075, 0.132, -0.005, 0.099 }, { 0.109, -0.109, -0.118, 0, -0.003 }, { -0.013, 0.012, -0.023, 0.002, -0.003 }, { 0.067, -0.074, 0.011, 0.007, 0 }, { 0.03, -0.032, -0.043, 0.001, 0.001 } } },
	Spine4 = { at = { 1.49, 3.012, -0.749 }, sway = { { 0.134, -0.149, -0.383, 0.015, 0.004 }, { -0.005, 0.013, 0.041, -0.007, 0.102 }, { 0.074, -0.079, -0.224, 0.005, 0.004 }, { -0.015, 0.022, 0.006, -0.008, 0.004 }, { 0.003, 0.002, 0.025, -0.005, -0.004 }, { -0.001, -0.012, -0.06, 0.012, -0.01 } } },
	Spine5 = { at = { 3.667, 2.419, 0.818 }, sway = { { 0.088, -0.102, -0.273, 0.015, -0.005 }, { -0.081, 0.087, 0.221, -0.003, 0.078 }, { 0.095, -0.102, -0.275, 0.008, -0.001 }, { 0, -0.006, -0.038, 0.005, 0.008 }, { -0.018, 0.015, 0.057, 0.004, -0.003 }, { -0.023, 0.026, 0.044, -0.002, -0.012 } } },
	Spine6 = { at = { 4.383, 0.859, 2.851 }, sway = { { -0.055, 0.047, 0.126, 0.006, -0.004 }, { -0.079, 0.091, 0.241, -0.011, 0.06 }, { 0.118, -0.133, -0.353, 0.015, -0.02 }, { -0.009, 0.008, 0.026, 0.002, 0.001 }, { -0.035, 0.042, 0.123, -0.006, 0.012 }, { -0.015, 0.018, 0.03, -0.002, -0.004 } } },
	Spine7 = { at = { 2.644, -0.079, 4.603 }, sway = { { -0.148, 0.16, 0.425, -0.013, 0.018 }, { 0.009, -0.001, -0.004, -0.006, 0.053 }, { 0.037, -0.051, -0.135, 0.012, -0.013 }, { -0.015, 0.02, 0.064, -0.004, 0.009 }, { -0.022, 0.032, 0.085, -0.009, 0.009 }, { -0.012, 0.019, 0.046, -0.006, 0.005 } } },
	Spine8 = { at = { -0.086, 0.233, 4.941 }, sway = { { -0.145, 0.162, 0.429, -0.017, 0.022 }, { 0.044, -0.043, -0.113, 0, 0.047 }, { -0.02, 0.015, 0.041, 0.004, -0.003 }, { -0.009, 0.01, 0.033, -0.001, 0.004 }, { -0.017, 0.021, 0.052, -0.003, 0.003 }, { -0.01, 0.02, 0.052, -0.008, 0.008 } } },
	Spine9 = { at = { -2.659, 0.917, 4.197 }, sway = { { -0.123, 0.142, 0.375, -0.018, 0.022 }, { -0.007, -0.006, -0.014, 0.01, 0.039 }, { -0.091, 0.09, 0.239, 0, 0.004 }, { -0.016, 0.025, 0.068, -0.008, 0.009 }, { -0.034, 0.038, 0.1, -0.005, 0.006 }, { 0.016, -0.028, -0.071, 0.01, -0.009 } } },
	Spine10 = { at = { -4.563, 0.537, 2.246 }, sway = { { -0.058, 0.075, 0.199, -0.016, 0.017 }, { -0.05, 0.05, 0.132, 0, 0.05 }, { -0.132, 0.142, 0.376, -0.01, 0.015 }, { -0.014, 0.014, 0.038, 0.001, 0.001 }, { -0.039, 0.037, 0.1, 0.001, 0.001 }, { 0.015, -0.015, -0.037, 0, 0 } } },
	Spine11 = { at = { -5.042, -0.639, -0.188 }, sway = { { 0.024, -0.018, -0.047, -0.005, 0.004 }, { -0.074, 0.082, 0.218, -0.008, 0.059 }, { -0.131, 0.146, 0.386, -0.014, 0.019 }, { 0.004, -0.002, -0.004, -0.002, 0.002 }, { -0.025, 0.027, 0.073, -0.002, 0.003 }, { 0.006, -0.007, -0.018, 0.001, 0 } } },
	Spine12 = { at = { -4.14, -1.855, -2.497 }, sway = { { 0.095, -0.095, -0.255, 0, -0.005 }, { -0.045, 0.061, 0.159, -0.017, 0.063 }, { -0.112, 0.125, 0.331, -0.013, 0.017 }, { 0.011, -0.005, -0.014, -0.005, 0.003 }, { -0.026, 0.027, 0.073, -0.001, 0.002 }, { 0.007, -0.004, -0.011, -0.002, 0.002 } } },
	Spine13 = { at = { -2.077, -2.653, -4.107 }, sway = { { 0.141, -0.158, -0.417, 0.021, -0.021 }, { -0.06, 0.034, 0.107, 0.038, 0.036 }, { -0.03, 0.046, 0.12, -0.014, 0.012 }, { -0.015, -0.007, -0.015, 0.024, -0.011 }, { -0.025, 0.036, 0.1, -0.01, 0.012 }, { -0.043, -0.01, -0.022, 0.057, -0.024 } } },
	Spine14 = { at = { -0.01, -2.761, -4.335 }, sway = { { 0.131, -0.166, -0.442, 0.038, -0.031 }, { -0.149, 0.015, 0.013, 0.153, -0.041 }, { 0.018, -0.011, -0.038, -0.009, 0.01 }, { -0.014, -0.006, -0.014, 0.021, -0.009 }, { -0.045, 0.042, 0.094, 0.007, -0.013 }, { -0.015, -0.012, -0.069, 0.034, -0.058 } } },
	FrontLeftArm = { at = { 1.457, 2.824, -0.316 }, sway = { { 0.13, -0.15, -0.383, 0.021, -0.005 }, { -0.003, 0.003, 0.041, 0, 0.096 }, { 0.085, -0.083, -0.225, -0.003, 0.011 }, { 0.058, -0.061, -0.204, 0.002, 0.018 }, { -0.049, 0.06, 0.182, -0.013, -0.004 }, { -0.111, 0.108, 0.27, -0.001, -0.014 } } },
	FrontLeftPaw = { at = { 1.589, 1.997, 0.39 }, sway = { { 0.001, -0.018, -0.031, 0.011, -0.02 }, { -0.012, 0.039, 0.171, -0.028, 0.108 }, { 0.014, -0.028, -0.054, 0.017, -0.019 }, { -0.002, -0.011, -0.06, 0.015, -0.029 }, { 0.009, -0.009, -0.025, -0.004, -0.001 }, { -0.022, 0.044, 0.082, -0.02, 0.027 } } },
	FrontRightArm = { at = { 1.874, 2.959, -1.023 }, sway = { { 0.138, -0.15, -0.393, 0.012, 0.01 }, { -0.01, 0.014, 0.019, -0.003, 0.098 }, { 0.064, -0.081, -0.234, 0.017, -0.004 }, { 0.038, -0.044, -0.111, 0.01, -0.01 }, { 0.103, -0.116, -0.231, 0.015, -0.007 }, { -0.105, 0.113, 0.248, -0.005, -0.031 } } },
	FrontRightPaw = { at = { 2.521, 2.293, -1.602 }, sway = { { -0.017, 0.004, -0.072, 0.01, -0.02 }, { -0.016, 0.038, 0.073, -0.019, 0.098 }, { -0.001, 0.007, -0.041, -0.011, 0.024 }, { -0.008, 0.006, -0.016, -0.001, -0.006 }, { 0.02, -0.026, -0.039, 0.009, -0.022 }, { -0.033, 0.051, 0.057, -0.017, 0.028 } } },
	BackLeftArm = { at = { 1.867, 0.034, 4.39 }, sway = { { -0.142, 0.155, 0.41, -0.013, 0.018 }, { 0.012, -0.009, -0.018, -0.002, 0.051 }, { 0.021, -0.029, -0.077, 0.008, -0.008 }, { -0.017, -0.027, -0.037, 0.043, -0.064 }, { -0.037, 0.072, 0.181, -0.035, 0.044 }, { 0.01, -0.046, -0.106, 0.039, -0.059 } } },
	BackLeftPaw = { at = { 2.352, -0.331, 3.668 }, sway = { { -0.12, 0.085, 0.241, 0.03, -0.038 }, { 0.011, -0.049, -0.095, 0.045, -0.02 }, { 0.058, -0.052, -0.148, 0.003, 0.001 }, { 0.011, -0.004, -0.003, -0.002, 0.004 }, { -0.06, 0.054, 0.149, 0.002, -0.004 }, { 0.084, -0.051, -0.16, -0.027, 0.037 } } },
	BackRightArm = { at = { 2, -0.314, 5.117 }, sway = { { -0.158, 0.174, 0.461, -0.017, 0.021 }, { 0.021, -0.019, -0.053, -0.001, 0.047 }, { 0.026, -0.037, -0.101, 0.01, -0.011 }, { -0.044, 0.055, 0.14, -0.036, 0.051 }, { -0.055, 0.061, 0.145, -0.035, 0.044 }, { -0.049, -0.077, -0.163, 0.102, -0.125 } } },
	BackRightPaw = { at = { 2.891, -0.474, 5.382 }, sway = { { -0.205, 0.17, 0.457, 0.002, 0.001 }, { -0.001, -0.101, -0.234, 0.095, -0.074 }, { 0.072, -0.102, -0.254, 0.049, -0.06 }, { 0.019, -0.01, 0.001, 0.008, -0.016 }, { -0.131, 0.138, 0.315, -0.028, 0.036 }, { 0.17, -0.18, -0.418, 0.023, -0.021 } } },
	Rock1 = { at = { 0.4, 0.72, -1.868 }, sway = { { 0, 0, -0.028, 0, 0 }, { 0, 0, 0, 0, 0.062 }, { 0.028, -0.028, 0, 0, 0 }, { 0, 0, -0.034, 0, 0 }, { 0, 0, 0.05, 0, 0 }, { 0.028, -0.028, 0, 0, 0 } } },
	Rock2 = { at = { -3.868, 2.915, 1.263 }, sway = { { 0.067, -0.067, -0.043, 0, 0 }, { -0.152, 0.152, -0.089, 0, 0 }, { -0.01, 0.01, 0.079, 0, 0 }, { 0.094, -0.096, -0.029, 0.002, 0.002 }, { -0.032, 0.034, -0.132, -0.002, 0.002 }, { 0.045, -0.043, 0.074, -0.002, 0.003 } } },
	Rock3 = { at = { 4.407, -2.353, 0.557 }, sway = { { 0.073, -0.073, 0.033, 0, 0 }, { 0.153, 0, 0, -0.153, -0.086 }, { -0.077, 0.077, -0.02, 0, 0 }, { 0.054, -0.051, 0.081, -0.003, 0 }, { 0.063, -0.065, 0.127, 0.002, 0 }, { -0.031, 0.033, 0.072, -0.002, -0.003 } } },
	Rock4 = { at = { -1.172, -1.869, 3.258 }, sway = { { 0.011, -0.011, 0.079, 0, 0 }, { -0.003, 0.003, 0.176, 0, 0 }, { 0.03, -0.03, -0.074, 0, 0 }, { -0.071, 0.069, 0.077, 0.002, -0.002 }, { -0.091, 0.093, -0.102, -0.001, -0.002 }, { -0.083, 0.079, 0.004, 0.003, 0 } } },
	Rock5 = { at = { -1.515, 2.749, 2.667 }, sway = { { -0.06, 0.06, 0.052, 0, 0 }, { -0.15, 0, 0, 0.15, -0.091 }, { 0.07, -0.07, 0.04, 0, 0 }, { -0.088, 0.088, -0.045, 0, 0.003 }, { 0.116, -0.115, 0.081, 0, 0.002 }, { -0.051, 0.052, -0.06, -0.002, 0.003 } } },
	Rock6 = { at = { -4.243, -3.155, 2.128 }, sway = { { -0.077, 0.077, -0.023, 0, 0 }, { 0.155, -0.155, -0.084, 0, 0 }, { -0.048, 0.048, 0.064, 0, 0 }, { 0.023, -0.021, -0.103, -0.002, -0.002 }, { -0.133, 0.131, -0.049, 0.002, -0.001 }, { 0.025, -0.023, -0.07, -0.002, -0.003 } } },
	Rock7 = { at = { -0.778, -3.354, -1.863 }, sway = { { -0.022, 0.022, -0.077, 0, 0 }, { -0.006, 0, 0, 0.006, 0.176 }, { -0.057, 0.057, -0.056, 0, 0 }, { 0.097, -0.099, -0.003, 0.003, 0 }, { 0.141, -0.139, 0.016, -0.002, -0.001 }, { 0.073, -0.077, -0.024, 0.004, 0 } } },
	Rock8 = { at = { -5.173, 1.629, -2.943 }, sway = { { 0.053, -0.053, -0.06, 0, 0 }, { -0.149, 0.149, -0.094, 0, 0 }, { 0.063, -0.063, -0.05, 0, 0 }, { 0.034, -0.032, 0.099, -0.002, 0.002 }, { -0.14, 0.139, 0.015, 0.001, 0.002 }, { 0.062, -0.06, 0.046, -0.001, 0.003 } } },
	Rock9 = { at = { 4.401, 3.564, -2.121 }, sway = { { 0.079, -0.079, 0.012, 0, 0 }, { 0.156, 0, 0, -0.156, -0.081 }, { 0.041, -0.041, 0.069, 0, 0 }, { -0.083, 0.082, 0.051, 0.001, -0.003 }, { 0.13, -0.131, -0.053, 0.001, -0.002 }, { -0.01, 0.012, 0.081, -0.002, -0.003 } } },
	Rock10 = { at = { 2.687, 1.969, 5.353 }, sway = { { 0.033, -0.033, 0.073, 0, 0 }, { -0.009, 0.009, 0.176, 0, 0 }, { -0.073, 0.073, 0.032, 0, 0 }, { -0.077, 0.076, -0.066, 0.002, 0.002 }, { -0.113, 0.115, 0.075, -0.002, 0.001 }, { -0.076, 0.073, 0.04, 0.003, -0.001 } } },
	Rock11 = { at = { 2.335, -1.908, 4.488 }, sway = { { -0.015, 0.015, 0.024, 0, 0 }, { -0.051, 0, 0, 0.051, -0.034 }, { -0.008, 0.008, -0.027, 0, 0 }, { 0.015, -0.015, -0.031, 0, 0 }, { 0.032, -0.033, -0.037, 0, 0 }, { -0.023, 0.024, -0.015, 0, 0 } } },
	Rock12 = { at = { 5.36, -2.998, -3.759 }, sway = { { -0.08, 0.08, 0, 0, 0 }, { 0.158, -0.158, -0.078, 0, 0 }, { 0.079, -0.079, -0.012, 0, 0 }, { 0.096, -0.099, 0.014, 0.003, -0.001 }, { -0.065, 0.065, 0.12, -0.001, -0.002 }, { 0.003, 0, -0.086, -0.002, -0.003 } } },
	Rock13 = { at = { -5.237, -1.068, -4.162 }, sway = { { -0.043, 0.043, -0.068, 0, 0 }, { -0.012, 0, 0, 0.012, 0.176 }, { 0.002, -0.002, 0.08, 0, 0 }, { 0.012, -0.011, 0.095, -0.001, 0.003 }, { 0.035, -0.034, -0.139, -0.001, 0.002 }, { 0.064, -0.068, -0.041, 0.004, 0 } } },
	Rock14 = { at = { 1.406, 5.306, 2.16 }, sway = { { 0.034, -0.034, -0.073, 0, 0 }, { -0.146, 0.146, -0.099, 0, 0 }, { -0.08, 0.08, -0.009, 0, 0 }, { -0.092, 0.093, 0.042, -0.001, -0.003 }, { -0.002, 0, 0.137, 0.002, 0 }, { 0.074, -0.073, 0.04, -0.001, 0.003 } } },
	Rock15 = { at = { -3.599, 5.001, -0.979 }, sway = { { 0.079, -0.079, -0.011, 0, 0 }, { 0.159, 0, 0, -0.159, -0.076 }, { 0.019, -0.019, -0.078, 0, 0 }, { -0.063, 0.06, -0.079, 0.003, 0.001 }, { -0.032, 0.033, -0.138, -0.001, -0.001 }, { 0.013, -0.011, 0.076, -0.002, -0.003 } } },
	Rock16 = { at = { 6.028, 0.055, 2.005 }, sway = { { 0.052, -0.052, 0.061, 0, 0 }, { -0.015, 0.015, 0.175, 0, 0 }, { 0.075, -0.075, 0.029, 0, 0 }, { 0.063, -0.06, -0.085, -0.003, 0.001 }, { 0.065, -0.065, 0.123, 0, 0.002 }, { -0.064, 0.061, 0.045, 0.003, -0.001 } } },
	Rock17 = { at = { -2.058, -3.576, 4.84 }, sway = { { -0.023, 0.023, 0.077, 0, 0 }, { -0.144, 0, 0, 0.144, -0.101 }, { -0.038, 0.038, 0.07, 0, 0 }, { 0.091, -0.092, 0.04, 0.001, -0.002 }, { -0.094, 0.093, -0.104, 0.002, -0.001 }, { -0.075, 0.077, -0.02, -0.001, 0.003 } } },
} :: { [string]: Bone }

-- stylua: ignore
-- Where static jumps between two boulders that are close.
LightningDragon.gaps = {
	{ rock = "Rock1", at = { -0.97, 1.37, -0.71 }, other = "Rock2", to = { -3.29, 2.59, 0.73 } },
	{ rock = "Rock1", at = { 2.26, 0.22, -0.79 }, other = "Rock3", to = { 3.7, -0.37, -0.92 } },
	{ rock = "Rock1", at = { -0.28, 0.56, -0.29 }, other = "Rock4", to = { -0.71, -2.16, 1.62 } },
	{ rock = "Rock1", at = { -0.35, 1.05, 0.02 }, other = "Rock5", to = { -1.75, 2.31, 2.08 } },
	{ rock = "Rock1", at = { 0.42, -0.68, -2.12 }, other = "Rock7", to = { -0.08, -2.06, -1.7 } },
	{ rock = "Rock1", at = { 2.72, 1.26, -2.47 }, other = "Rock9", to = { 3.35, 2.74, -1.82 } },
	{ rock = "Rock2", at = { -3.15, 2.87, 2.12 }, other = "Rock5", to = { -2.74, 2.73, 1.7 } },
	{ rock = "Rock2", at = { -3.6, 4.58, -0.17 }, other = "Rock15", to = { -3.45, 4.76, -0.67 } },
	{ rock = "Rock3", at = { 3.91, -2.67, 1.83 }, other = "Rock11", to = { 4.21, -1.41, 3.67 } },
	{ rock = "Rock3", at = { 4.49, -2.61, -1.01 }, other = "Rock12", to = { 5.48, -3.73, -2.78 } },
	{ rock = "Rock3", at = { 4.59, -1.24, 0.76 }, other = "Rock16", to = { 5.74, -0.24, 1.57 } },
	{ rock = "Rock4", at = { -0.82, -0.25, 3.93 }, other = "Rock5", to = { -0.99, 2.15, 2.79 } },
	{ rock = "Rock4", at = { -2.08, -2.5, 2.64 }, other = "Rock6", to = { -3.4, -2.72, 3.22 } },
	{ rock = "Rock4", at = { 0.47, -2.07, 3.85 }, other = "Rock11", to = { 1.02, -2.12, 3.58 } },
	{ rock = "Rock4", at = { -2.03, -2.59, 4.26 }, other = "Rock17", to = { -1.96, -3.14, 4.47 } },
	{ rock = "Rock6", at = { -3.96, -2.86, 4.2 }, other = "Rock17", to = { -2.26, -3.42, 4.47 } },
	{ rock = "Rock8", at = { -5.36, 0.79, -3.41 }, other = "Rock13", to = { -5.29, -0.64, -4.06 } },
	{ rock = "Rock10", at = { 2.78, 0.73, 5.92 }, other = "Rock11", to = { 2.52, -0.95, 4.85 } },
} :: { Gap }

-- stylua: ignore
-- The middle of the body from the head to the tail, and how thick it is there.
LightningDragon.body = {
	{ -1.84, 4.71, -4.36, 0.53 },
	{ -1.35, 4.35, -2.7, 0.56 },
	{ -0.22, 3.51, -1.6, 0.62 },
	{ 1.33, 3.04, -0.84, 0.68 },
	{ 2.85, 2.86, 0.1, 0.73 },
	{ 4.04, 2.1, 1.21, 0.75 },
	{ 4.46, 1.06, 2.56, 0.74 },
	{ 3.77, 0.16, 3.93, 0.71 },
	{ 2.22, -0.07, 4.73, 0.67 },
	{ 0.45, 0.12, 4.96, 0.62 },
	{ -1.27, 0.59, 4.75, 0.55 },
	{ -2.88, 0.92, 4.06, 0.47 },
	{ -4.17, 0.72, 2.83, 0.39 },
	{ -4.94, 0.17, 1.32, 0.31 },
	{ -5.03, -0.68, -0.26, 0.22 },
	{ -4.58, -1.5, -1.79, 0.13 },
	{ -3.61, -2.17, -3.14, 0.08 },
	{ -2.17, -2.64, -4.08, 0.08 },
} :: { { number } }

-- The jaw hangs on the first bone of the spine and opens around this line.
LightningDragon.jaw = { at = { -1.905, 4.641, -4.651 }, axis = { -0.976, 0, 0.218 } }

-- From 0 to 1 between the two times, slow at both ends.
local function ease(from: number, to: number, now: number): number
	local share = math.clamp((now - from) / (to - from), 0, 1)
	return share * share * (3 - 2 * share)
end

-- How far a bone is from where it rests: three studs and three angles.
function LightningDragon.sway(bone: Bone, now: number): (number, number, number, number, number, number)
	local turn = now / LightningDragon.SECONDS * 2 * math.pi
	local c1, s1, c2, s2 = math.cos(turn), math.sin(turn), math.cos(2 * turn), math.sin(2 * turn)
	local sway = bone.sway
	local function of(row: number): number
		local n = sway[row]
		return n[1] + n[2] * c1 + n[3] * s1 + n[4] * c2 + n[5] * s2
	end
	return of(1), of(2), of(3), of(4), of(5), of(6)
end

-- How much of a charge has gone by, from 0 to 1. There are two in each loop.
local function chargeAt(now: number): number
	local each = LightningDragon.SECONDS / 2
	return now % each / each
end

-- Where the charge is on the body, from 1 at the tail to 0 at the head, or nothing between two charges.
function LightningDragon.charge(now: number): number?
	local c = chargeAt(now)
	return if c > 0.34 and c < 0.58 then 1 - (c - 0.34) / 0.24 else nil
end

-- How strong the burst of static is that follows each charge, from 1 down to 0.
function LightningDragon.burst(now: number): number
	local c = chargeAt(now)
	return if c >= 0.58 and c < 0.76 then 1 - (c - 0.58) / 0.18 else 0
end

-- How much further than at rest the jaw is open, as an angle.
function LightningDragon.bite(now: number): number
	local c = chargeAt(now)
	local breath = 0.05 * math.sin(now / LightningDragon.SECONDS * 4 * math.pi)
	return breath + 0.38 * ease(0.5, 0.6, c) * (1 - ease(0.72, 0.86, c))
end

return LightningDragon
