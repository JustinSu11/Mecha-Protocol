--!strict
-- Kestrel: its burner throws a tongue of flame up into the envelope, whose seams glow with it, with a blue ring at the nozzle and
-- embers that rise. Streaks turn at the tail propeller, and two warm pennants trail from the rim.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave = SceneTools.wave
local BURNER = { 0, -2.6, 0 }

local scene = SceneTools.scene(
	"SiegeDrone",
	{ hot = { 255, 228, 170 }, warm = { 255, 150, 44 }, core = { 255, 92, 20 }, blue = { 60, 120, 255 } },
	SceneTools.still,
	function(now)
		return 0.86 + 0.1 * wave(now, 41) + 0.07 * wave(now, 113, 1)
	end
)
local function flame(
	name: string,
	color: string,
	size: { number },
	clear: number,
	speed: number,
	rate: number
): ShowpieceKit.Air
	return {
		name = name,
		picture = "Puff",
		color = color,
		clear = clear,
		at = BURNER,
		rate = rate,
		lasts = { 0.4, 0.6 },
		size = size,
		speed = { speed * 0.8, speed },
		spread = 5,
		to = "Top",
		shines = true,
		covers = true,
		light = true,
	}
end
local heart = SceneTools.halo({ 0, -1.9, 0 }, "hot", 1.6, 0.3)
scene.air = {
	flame("Flame", "core", { 2.4, 0.8 }, 0.25, 6, 14),
	flame("Tongue", "warm", { 1.5, 0.4 }, 0.2, 5, 12),
	SceneTools.halo({ 0, -1.8, 0 }, "core", 5, 0.62),
	heart,
	SceneTools.halo(BURNER, "blue", 2.2, 0.45),
	SceneTools.motes({ 0, -1.6, 0 }, "warm", 6, { 1.6, 2.8 }, 22, "Top"),
}
scene.rings = {
	{
		at = { 0, -2.55, 0 },
		lean = { 0, 0 },
		color = "blue",
		radius = 1.3,
		wide = 0.34,
		streaks = 8,
		turns = 0.6,
		bright = 3,
		clear = 0.2,
		flat = true,
		light = true,
	},
	{
		at = { 0, -4.15, 5.7 },
		lean = { math.pi / 2, 0 },
		color = "hot",
		radius = 1.35,
		wide = 0.24,
		streaks = 3,
		turns = 1.2,
		bright = 1,
		clear = 0.6,
	},
}
local bands = {}
for i, side in { 1, -1 } do
	table.insert(bands, {
		name = "Pennant",
		color = "core",
		from = { side * 5.8, 2.3, 0.2 },
		to = { side * 5.9, 1.8, 3.6 },
		out = { side * 0.4, 0.5, 1.2 },
		into = { -side * 0.3, -0.6, 1.2 },
		wide = { 0.45, 0.06 },
		clear = { 0.1, 0.4 },
		dots = 2,
		runs = 0.4,
		bright = 1.4,
		shines = 0.4,
		light = i == 1,
	})
end
scene.bands = bands
scene.lamps = {
	{ at = { 0, -2, 0 }, color = "warm", reach = 13, bright = 4, beats = true },
	{ at = { 0, -5.5, 0 }, color = "core", reach = 8, bright = 1.5, beats = true },
}
return scene
