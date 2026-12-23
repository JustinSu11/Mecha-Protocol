--!strict
-- The effect of the Extinction cannon that was remade from the parts guide, in the format of `RemakeScenes`. The numbers are Claude's choices,
-- taken from the approved previews.
local SceneTools = require("./SceneTools")

local scene, wave, turns = SceneTools.scene, SceneTools.wave, SceneTools.turns
local halo, motes = SceneTools.halo, SceneTools.motes

-- Dinosaur Killer: the meteorite rolls slowly in its tongs, and the heat in its cracks swells and sinks. Sparks leave it and
-- drift forward. The bore stays dark.
local ROCK = 8.2
local killer = scene(
	"ExtinctionCannon",
	{ hot = { 255, 216, 150 }, warm = { 255, 128, 44 }, core = { 255, 96, 24 } },
	function(_, now)
		return 0, 0.12 * wave(now, 22), 0, 0.1 * wave(now, 4), 0, turns(now, 3)
	end,
	function(now)
		return 0.95 + 0.2 * wave(now, 22)
	end
)
killer.bones = { HaloA = { at = { 0, 0, ROCK } } }
killer.meshes = { ["Body_Glow.HaloA"] = "HaloA", ["Body_Detail.HaloA"] = "HaloA" }
killer.air = {
	-- Only a faint light off the rock. A stronger one looks like a red ball in front of the dark crust.
	halo({ 5.4, 0.4, ROCK - 0.6 }, "hot", 6, 0.89),
	motes({ 4.4, 1.6, ROCK + 1 }, "warm", 3, { 1.2, 2.2 }, 35, "Front", { 0, 0.3, 0 }),
	motes({ 0, 4.8, ROCK + 1 }, "warm", 2.5, { 1.2, 2.2 }, 35, "Front", { 0, 0.3, 0 }),
	motes({ 0, -4.6, ROCK }, "hot", 2, { 1, 2 }, 40, "Front"),
}
killer.lamps = { { at = { 6.5, 0, ROCK - 1 }, color = "core", reach = 10, bright = 2.5, beats = true } }

return { killer }
