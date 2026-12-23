--!strict
-- Toy Chopper: the vacuum tube that pilots it glows warm with arcs between its posts, sparks fly from the clockwork in its side,
-- and faint streaks turn around the rotors. The main rotor is a mesh marked Fan, which the game spins.
local SceneTools = require("../SceneTools")

local wave = SceneTools.wave
local TUBE = { 0, 0.6, -3.6 }

local scene = SceneTools.scene(
	"JunkDrone",
	{ hot = { 255, 232, 190 }, warm = { 255, 184, 70 }, core = { 255, 130, 36 } },
	SceneTools.still,
	function(now)
		return 0.9 + 0.08 * wave(now, 73) + 0.06 * wave(now, 151, 1)
	end
)
local tube = SceneTools.halo(TUBE, "core", 4.6, 0.6)
local heart = SceneTools.halo(TUBE, "warm", 1.8, 0.45)
heart.light = true
scene.glass = { at = { 0, 0.55, -3.6 }, radius = 1.05, color = "hot", clear = 0.85 }
scene.air = {
	tube,
	heart,
	SceneTools.motes({ 0, 1.2, -3.6 }, "warm", 4, { 0.8, 1.6 }, 25, "Top"),
	SceneTools.motes({ 2.7, -0.3, -0.5 }, "hot", 4, { 2, 3.6 }, 45, "Top", { 0, -5, 0 }),
	SceneTools.halo({ 1.15, -1.75, -5.1 }, "warm", 1.7, 0.45),
	SceneTools.halo({ -1.15, -1.75, -5.1 }, "warm", 1.7, 0.45),
}
-- Three arcs that walk between the posts of the tube, never all at once.
local bands = {}
for i, way in { { 0.55, 0.25, 0.1 }, { -0.3, 0.75, 0.48 }, { -0.35, 1.2, -0.4 } } do
	local x, high, z = way[1], way[2], way[3]
	table.insert(bands, {
		name = "Arc",
		color = "hot",
		from = { x, high - 0.3, -3.6 + z },
		to = { -x, high, -3.6 - z },
		out = { 0, 0.8, -z },
		into = { -x, -0.6, 0 },
		wide = { 0.14, 0.1 },
		clear = { 0.1, 0.1 },
		dots = 2,
		runs = 1.5,
		bright = 3,
		shines = 1,
		isOut = function(now: number): boolean
			return wave(now, 47, i * 2.1) > -0.2
		end,
		light = i == 1,
	})
end
scene.bands = bands
scene.rings = {
	{
		at = { 0, 4.45, -0.35 },
		lean = { 0, 0 },
		color = "warm",
		radius = 5.2,
		wide = 0.22,
		streaks = 3,
		turns = 0.9,
		bright = 1,
		clear = 0.7,
		flat = true,
	},
	{
		at = { 0.7, -0.5, 4.85 },
		lean = { 0, math.pi / 2 },
		color = "hot",
		radius = 1.05,
		wide = 0.16,
		streaks = 2,
		turns = 1.3,
		bright = 1,
		clear = 0.6,
	},
}
scene.lamps = { { at = { 0, 1.6, -4 }, color = "warm", reach = 11, bright = 3, beats = true } }
return scene
