--!strict
-- Ceiling Fan: three tulip lamps throw soft cones of warm light down, the taped cable spits sparks, plaster dust trickles off the
-- torn ceiling rose, and one pull chain swings. The blades are a mesh marked Fan, which the game spins.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave = SceneTools.wave

local scene = SceneTools.scene(
	"SalvageDrone",
	{ hot = { 255, 238, 204 }, warm = { 255, 198, 108 }, core = { 255, 150, 62 }, dust = { 196, 182, 160 } },
	function(_, now)
		return 0.07 * wave(now, 21, 1), 0, 0, 0.09 * wave(now, 33), 0, 0.1 * wave(now, 27)
	end,
	function(now)
		return 0.94 + 0.05 * wave(now, 89) + 0.04 * wave(now, 203, 1)
	end
)
local CHAIN = { 1.62, -1.55, 0.95 }
scene.bones = { HaloA = { at = CHAIN } }
scene.meshes = { ["Body_Accent.HaloA"] = "HaloA" }
local spark = { 1.3, 2.94, 0.33 }
local air: { ShowpieceKit.Air } = {
	{
		name = "Sparks",
		picture = "Dot",
		color = "hot",
		clear = 0,
		at = spark,
		rate = 14,
		lasts = { 0.4, 0.7 },
		size = { 0.3, 0.05 },
		speed = { 2, 5 },
		spread = 70,
		pull = { 0, -9, 0 },
		to = "Top",
		shines = true,
	},
	SceneTools.puffs("Dust", { -0.9, 3.7, -0.85 }, "dust", 2.2, { 0.4, 1.6 }, 0.78, { 0.8, 1.3 }, 16, "Bottom"),
	SceneTools.motes({ 0, -3.6, 0 }, "warm", 2.5, { 0.3, 0.8 }, 180, "Bottom"),
}
air[1].isOut = function(now: number): boolean
	return wave(now, 63) > 0.72
end
local lines = {}
-- Where each bulb is, and the way its shade looks.
for i, lamp in
	{
		{ 3.24, -3.08, -1.31, 0.508, -0.837, -0.205 },
		{ -3.24, -3.08, -1.31, -0.508, -0.837, -0.205 },
		{ 0, -3.08, 3.49, 0, -0.837, 0.548 },
	}
do
	local at = { lamp[1], lamp[2], lamp[3] }
	local glow = SceneTools.halo(at, "warm", 2.6, 0.7)
	glow.light = i < 3
	table.insert(air, glow)
	table.insert(air, SceneTools.halo(at, "warm", 0.9, 0.35))
	local cone =
		SceneTools.ray(at, { at[1] + lamp[4] * 6, at[2] + lamp[5] * 6, at[3] + lamp[6] * 6 }, "warm", 4.4, 0.55)
	cone.light = i == 1
	table.insert(lines, cone)
end
scene.air = air
scene.lines = lines
scene.rings = {
	{
		at = { 0, -0.3, 0 },
		lean = { 0, 0 },
		color = "warm",
		radius = 5.8,
		wide = 0.2,
		streaks = 5,
		turns = 0.4,
		bright = 1,
		clear = 0.72,
		flat = true,
	},
}
scene.lamps = {
	{ at = { 0, -4.4, 0 }, color = "warm", reach = 14, bright = 3, beats = true },
	{ at = { 1.9, 3.3, 0.5 }, color = "hot", reach = 4, bright = 1 },
}
return scene
