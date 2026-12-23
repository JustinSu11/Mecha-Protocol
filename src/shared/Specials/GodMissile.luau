--!strict
-- Seraph's Arrow: gold light runs forward through the crystal shaft into the head, two rings of light turn around the heart, the
-- great feathers of light behind the six wings breathe, and light drifts down from their tips.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave = SceneTools.wave
-- The shaft runs along the front, this far to the side.
local AX = 3.6
local HEART = { AX, 0, 0 }
local HEAD = { AX, 0, -8.6 }
local POINT = { AX, 0, -11.8 }

local scene = SceneTools.scene(
	"GodMissile",
	{ hot = { 255, 240, 190 }, warm = { 255, 186, 60 }, core = { 255, 160, 30 }, sky = { 90, 140, 255 } },
	function(name, now)
		local side = if name == "HaloA" then 1 else -1
		return 0, 0, 0, side * 0.04 * wave(now, 16), 0, 0
	end,
	function(now)
		return 0.9 + 0.1 * wave(now, 18) + 0.04 * wave(now, 61, 1)
	end
)
scene.bones = { HaloA = { at = { -1.35, 0, 0.5 } }, HaloB = { at = { -1.35, 0, 0.5 } } }
scene.meshes = { ["Body_Glow.HaloA"] = "HaloA", ["Body_Glow.HaloB"] = "HaloB" }

local motes = SceneTools.motes(HEART, "warm", 3, { 0.6, 1.8 }, 90, "Front")
motes.size = { 0.5, 0.12 }
scene.air = {
	SceneTools.halo(HEART, "core", 5.5, 0.74),
	SceneTools.halo(HEART, "hot", 1.2, 0.4),
	SceneTools.halo(HEAD, "core", 3.4, 0.68),
	SceneTools.halo(POINT, "hot", 1.6, 0.15),
	SceneTools.halo({ AX, 0, -3.2 }, "core", 2.4, 0.66),
	SceneTools.halo({ AX, 0, 3.4 }, "core", 2.4, 0.66),
	SceneTools.halo({ AX, 0, 6.8 }, "core", 2.4, 0.66),
	motes,
}
-- Light that drifts down from the tips of the wings, gold and here and there blue.
local tips = { { 1, 5.6, -0.6 }, { 1, 5.2, 4.8 }, { 1, -5.6, -0.6 }, { 1, -5.2, 4.8 } }
for i, at in tips do
	local flake = SceneTools.motes(
		at,
		if i % 2 == 0 then "sky" else "hot",
		1.1,
		{ 0.2, 0.7 },
		60,
		"Back",
		{ 0, -0.5, 0 }
	)
	flake.size = { 0.55, 0.15 }
	flake.lasts = { 2.8, 3.8 }
	flake.light = i < 3
	table.insert(scene.air, flake)
end

-- The light that runs forward through the shaft, and the rays that close in on the point.
local lines: { ShowpieceKit.Line } = {}
scene.lines = lines
table.insert(lines, {
	from = { AX, 0, 9.2 },
	to = { AX, 0, -5.2 },
	color = "warm",
	wide = 1.3,
	spreads = 1.7,
	bright = 1.3,
	clear = { 0.82, 0.45 },
	streaks = 5,
	speed = 6,
	light = true,
})
local bands: { ShowpieceKit.Band } = {}
scene.bands = bands
for _, side in { 1, -1 } do
	table.insert(bands, {
		name = "Ray",
		color = "warm",
		from = { AX + 0.55, side * 0.4, -5.6 },
		to = { AX + 0.2, 0, -12 },
		out = { 0, side * 2.6, -1.6 },
		into = { 0, -side * 1.6, -1.6 },
		wide = { 0.25, 0.08 },
		clear = { 0.7, 0.1 },
		dots = 2,
		runs = 1.1,
		bright = 1.8,
		shines = 1,
		light = true,
	})
end
scene.rings = {
	{
		at = HEART,
		lean = { 0.8, 0.4 },
		color = "warm",
		radius = 2.3,
		wide = 0.2,
		streaks = 2,
		turns = 0.18,
		bright = 2,
		clear = 0.15,
		flat = true,
		light = true,
	},
	{
		at = HEART,
		lean = { -0.7, -0.5 },
		color = "hot",
		radius = 2.0,
		wide = 0.14,
		streaks = 2,
		turns = -0.22,
		bright = 1.8,
		clear = 0.2,
		flat = true,
	},
}
scene.lamps = {
	{ at = { AX + 2.6, 1.4, 0 }, color = "warm", reach = 12, bright = 2.6, beats = true },
	{ at = { AX + 1.6, 0, -8.6 }, color = "core", reach = 7, bright = 1.8, beats = true },
}
return scene
