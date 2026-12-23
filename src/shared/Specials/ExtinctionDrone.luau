--!strict
-- Last Witness: an owl of night sky. Its armor feathers float around it and breathe, a blue-violet glow sits in its body, its eyes
-- shine, a few stars drift out of it, and it hangs over a disc of light.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave = SceneTools.wave
local BODY = { 0, 0.4, 0.2 }

local scene = SceneTools.scene(
	"ExtinctionDrone",
	{ hot = { 196, 200, 255 }, warm = { 90, 98, 255 }, core = { 56, 40, 235 } },
	function(name, now)
		if name == "HaloA" then
			return 0, 0.22 * wave(now, 12), 0, 0, 0, 0
		end
		return 0, 0.36 * wave(now, 16, 1.2), 0, 0, 0, 0
	end,
	function(now)
		return 0.92 + 0.08 * wave(now, 19) + 0.04 * wave(now, 71, 1)
	end
)
scene.bones = { HaloA = { at = { 0, 0, 0 } }, HaloB = { at = { 0, 0, 0 } } }
scene.meshes = { ["Body_Secondary.HaloA"] = "HaloA", ["Body_Secondary.HaloB"] = "HaloB" }

local stars = SceneTools.motes(BODY, "hot", 2.5, { 0.5, 1.2 }, 180, "Top")
stars.size = { 0.42, 0.1 }
local dust = SceneTools.motes({ 0, -4.4, 0 }, "warm", 3, { 0.7, 1.3 }, 25, "Top")
dust.size = { 0.45, 0.15 }
dust.lasts = { 1.8, 2.6 }
scene.air = {
	-- The night inside: a wide soft blue and a small violet heart.
	SceneTools.halo(BODY, "core", 7.5, 0.72),
	SceneTools.halo({ 0, -0.6, -0.4 }, "warm", 2.8, 0.55),
	-- The eyes.
	SceneTools.halo({ 0.83, 3.35, -2.15 }, "warm", 1.1, 0.3),
	SceneTools.halo({ -0.83, 3.35, -2.15 }, "warm", 1.1, 0.3),
	-- The perch.
	SceneTools.halo({ 0, -4.4, 0 }, "warm", 4, 0.62),
	stars,
	dust,
}
scene.rings = {
	{
		at = { 0, -4.3, 0 },
		lean = { 0, 0 },
		color = "warm",
		radius = 2,
		wide = 0.4,
		streaks = 3,
		turns = 0.12,
		bright = 1.8,
		clear = 0.3,
		flat = true,
		light = true,
	},
}
scene.lamps = {
	{ at = { 0, 0, -2.6 }, color = "core", reach = 11, bright = 1.8, beats = true },
	{ at = { 0, -3.8, 0 }, color = "warm", reach = 7, bright = 1.4 },
}
return scene
