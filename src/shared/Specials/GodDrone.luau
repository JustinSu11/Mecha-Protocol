--!strict
-- Guardian Angel: two of the wheels turn on axes of their own around one great soft flame, sparks rise out of it, and gold light
-- runs out along the four armor feathers.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave, turns = SceneTools.wave, SceneTools.turns
local FLAME = { 0, -0.3, 0 }

local scene = SceneTools.scene(
	"GodDrone",
	{ hot = { 255, 244, 200 }, warm = { 255, 190, 70 }, core = { 255, 150, 30 } },
	function(name, now)
		if name == "HaloA" then
			return 0, 0, 0, 0, turns(now, 4), 0
		end
		return 0, 0, 0, 0, 0, -turns(now, 4)
	end,
	function(now)
		return 0.9 + 0.08 * wave(now, 23) + 0.05 * wave(now, 97, 1)
	end
)
scene.bones = { HaloA = { at = { 0, 0, 0 } }, HaloB = { at = { 0, 0, 0 } } }
scene.meshes = { ["Body_Primary.HaloA"] = "HaloA", ["Body_Primary.HaloB"] = "HaloB" }

local sparks = SceneTools.motes({ 0, 0.6, 0 }, "warm", 5, { 1, 2.2 }, 22, "Top")
sparks.size = { 0.32, 0.08 }
sparks.lasts = { 1.6, 2.2 }
-- Feathers of light that sink slowly around the wheels.
local drift = SceneTools.motes({ 0, 2, 0 }, "hot", 3, { 1.4, 2.4 }, 180, "Front", { 0, -0.5, 0 })
drift.size = { 0.9, 0.3 }
drift.light = false
scene.air = {
	-- The flame: a wide warm glow, a gold body that narrows upwards, and a hot heart.
	SceneTools.halo(FLAME, "warm", 13, 0.82),
	SceneTools.halo(FLAME, "warm", 5.5, 0.5),
	SceneTools.halo({ 0, 0.9, 0 }, "warm", 3, 0.5),
	SceneTools.halo({ 0, -0.7, 0 }, "hot", 2.6, 0.3),
	sparks,
	drift,
	SceneTools.halo({ 0, -5.42, -5.95 }, "hot", 1.1, 0.2),
	SceneTools.halo({ 0, 5.6, 0 }, "warm", 3.2, 0.7),
}
local bands: { ShowpieceKit.Band } = {}
scene.bands = bands
for i, side in { { 1, 1 }, { -1, 1 }, { -1, -1 }, { 1, -1 } } do
	local x, y = side[1] * 0.707, side[2] * 0.707
	local long = if side[2] > 0 then 3.3 else 2.9
	local from = { x * 4.75, y * 4.75, 0 }
	local to = { x * (4.75 + long), y * (4.75 + long), 0.9 }
	table.insert(bands, {
		name = "Vein",
		color = "hot",
		from = from,
		to = to,
		out = { x, y, 0 },
		into = { x, y, 0.6 },
		wide = { 0.55, 0.1 },
		clear = { 0.35, 1 },
		dots = 2,
		runs = 0.7,
		bright = 1.8,
		shines = 1,
		light = i < 3,
	})
end
scene.rings = {
	{
		at = { 0, 0.4, 0 },
		lean = { 0.35, 0 },
		color = "hot",
		radius = 6,
		wide = 0.7,
		streaks = 4,
		turns = 0.1,
		bright = 2,
		clear = 0.3,
		light = true,
	},
	{
		at = { 0, 5.62, 0 },
		lean = { 0, 0 },
		color = "warm",
		radius = 1.4,
		wide = 0.4,
		streaks = 3,
		turns = 0.25,
		bright = 2,
		clear = 0.25,
		flat = true,
		light = true,
	},
}
scene.lamps = {
	{ at = { 0, -0.2, 0 }, color = "warm", reach = 14, bright = 3, beats = true },
	{ at = { 0, -5.4, -6.5 }, color = "hot", reach = 6, bright = 1.4 },
}
return scene
