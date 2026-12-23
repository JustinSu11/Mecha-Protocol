--!strict
-- The effects of the Extinction cannon and the Military machine gun that were remade from the parts guide, in the format of `RemakeScenes`. The numbers are Claude's choices,
-- taken from the approved previews.
local SceneTools = require("./SceneTools")

local scene, still, wave, turns = SceneTools.scene, SceneTools.still, SceneTools.wave, SceneTools.turns
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs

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

-- Field Gun: the water boils behind its jacket, both condenser cans steam, and a few drops of light creep up.
local field = scene(
	"MilitaryMachineGun",
	{ hot = { 214, 250, 255 }, warm = { 110, 225, 245 }, core = { 34, 207, 232 }, steam = { 210, 222, 228 } },
	still,
	function(now)
		return 0.9 + 0.1 * wave(now, 26)
	end
)
field.air = {
	halo({ 2.7, 0, -0.3 }, "core", 6, 0.72),
	halo({ 2.4, 0, 0.9 }, "warm", 2.4, 0.74),
	halo({ 2.4, 0, -1.6 }, "warm", 2.4, 0.74),
	motes({ 2.2, -1, -0.3 }, "hot", 3, { 0.5, 1 }, 40, "Top", { 0, 0.4, 0 }),
	motes({ 2, -1.4, 1.4 }, "warm", 2, { 0.4, 0.9 }, 30, "Top", { 0, 0.4, 0 }),
	puffs("SteamUp", { 0, 3.7, -2.8 }, "steam", 2.6, { 0.4, 2 }, 0.62, { 0.7, 1.2 }, 14, "Top", { 0, 0, 0.6 }),
	puffs("SteamDown", { 0, -3.7, -2.8 }, "steam", 2.6, { 0.4, 2 }, 0.62, { 0.7, 1.2 }, 14, "Bottom", { 0, 0, 0.6 }),
}
field.lamps = { { at = { 4, 0, -0.3 }, color = "core", reach = 9, bright = 2, beats = true } }

return { killer, field }
