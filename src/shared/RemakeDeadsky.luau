--!strict
-- The effect of the Extinction hover pad "Dead Sky", in the format of `RemakeScenes`. The numbers are Claude's choices, taken
-- from its preview. The turbine is a mesh marked Fan, which `src/client/Walk.luau` spins.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave = SceneTools.scene, SceneTools.wave
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs

-- Dead Sky: the seven plates of the burnt-out sun's shell (HaloA) sway and bob around the sun, which stands up out of the middle
-- with its bright cracks. The turbine under it blows a wide dull red downdraft and dark ash, grey flakes fall and a few embers
-- sink with them.
local dead = scene("ExtinctionHoverPad", {
	hot = { 255, 122, 38 },
	core = { 196, 42, 8 },
	ash = { 74, 56, 54 },
	flake = { 150, 138, 134 },
}, function(_, now)
	return 0, 0.18 * wave(now, 17), 0, 0, 0.09 * wave(now, 9), 0
end, function(now)
	return 0.88 + 0.12 * wave(now, 19) + 0.05 * wave(now, 47, 1)
end)
dead.bones = { HaloA = { at = { 0, 0, 0 } } }
dead.meshes = { ["Body_Primary.HaloA"] = "HaloA", ["Body_Secondary.HaloA"] = "HaloA", ["Body_Glow.HaloA"] = "HaloA" }
dead.air = {
	halo({ 0, 0.8, 0 }, "core", 13, 0.7),
	halo({ 0, -4.8, 0 }, "core", 11, 0.66),
	puffs("Ash", { 0, -4.6, 0 }, "ash", 3.5, { 8, 17 }, 0.4, { 3, 4.5 }, 38, "Bottom"),
	motes({ 0, -3.8, 0 }, "flake", 2.2, { 2.5, 4 }, 75, "Bottom"),
	motes({ 0, -3.8, 0 }, "hot", 2.6, { 2, 3.5 }, 75, "Bottom"),
}
-- A dull red downdraft, as wide as the turbine and wider further down, that fades before it reaches the ground.
dead.lines = { SceneTools.ray({ 0, -3.8, 0 }, { 0, -16, 0 }, "core", 22, 0.7, 1) }
dead.lamps = {
	{ at = { 0, 3.2, 0 }, color = "hot", reach = 9, bright = 1.8, beats = true, to = "Bottom" },
	{ at = { 0, -5.5, 0 }, color = "core", reach = 10, bright = 1.9, beats = true, to = "Bottom" },
}

return { dead } :: { ShowpieceKit.Scene }
