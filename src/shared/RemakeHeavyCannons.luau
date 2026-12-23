--!strict
-- The effects of the Colossus and Cataclysm cannons that were remade from the parts guide, in the format of `RemakeScenes`. The numbers are Claude's choices,
-- taken from the approved previews. Everything is in studs from the middle of the part, and the front is -Z.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave, turns = SceneTools.scene, SceneTools.wave, SceneTools.turns
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs

-- Groundbreaker: a pocket of lava turns slowly between the basalt columns, black ash leaves the two vents at the back and a few
-- sparks leave the window. The muzzle stays dark.
local LAVA = 7.1
local ground = scene(
	"ColossusCannon",
	{ hot = { 255, 206, 120 }, warm = { 255, 140, 40 }, core = { 255, 90, 30 }, ash = { 150, 130, 122 } },
	function(_, now)
		return 0, 0, 0, 0, 0, turns(now, 2)
	end,
	function(now)
		return 0.95 + 0.14 * wave(now, 22)
	end
)
ground.bones = { Lava = { at = { 0, 0, LAVA } } }
ground.meshes = { ["Body_Glow.HaloA"] = "Lava" }
ground.air = {
	halo({ 4.6, 0, LAVA }, "core", 9.5, 0.5),
	halo({ 4.8, 0, LAVA }, "warm", 5, 0.55),
	motes({ 4.6, 0, LAVA }, "hot", 3, { 1, 2 }, 50, "Right", { 0, 0.8, 0 }),
	puffs("Ash", { 3.8, 4.9, 14 }, "ash", 2.2, { 1.4, 4.2 }, 0.25, { 0.9, 1.5 }, 14, "Back", { 0, 0.7, 0 }),
	puffs("Ash", { 3.8, -4.9, 14 }, "ash", 2.2, { 1.4, 4.2 }, 0.25, { 0.9, 1.5 }, 14, "Back", { 0, -0.5, 0 }),
}
ground.lamps = { { at = { 7.5, 0, LAVA }, color = "core", reach = 14, bright = 3, beats = true, to = "Right" } }

-- Cataclysm Cannon: green light stands behind the fuel rods, motes rise from them, and the loose blocks of lead around the reactor
-- drift along the gun and rock a little.
local CORE = 5.5
local doom = scene(
	"CataclysmCannon",
	{ hot = { 244, 255, 190 }, warm = { 206, 240, 80 }, core = { 160, 215, 40 } },
	function(_, now)
		return 0, 0, 0.45 * wave(now, 7), 0, 0, 0.03 * wave(now, 11)
	end,
	function(now)
		return 0.86 + 0.14 * wave(now, 23)
	end
)
doom.bones = { Blocks = { at = { 0, 0, 0 } } }
doom.meshes = { ["Body_Detail.HaloA"] = "Blocks", ["Body_Glow.HaloA"] = "Blocks" }
doom.air = {
	halo({ 4.6, 0, CORE }, "core", 10, 0.52),
	halo({ 4.4, 0, CORE }, "warm", 5.5, 0.6),
	motes({ 4.6, 0, CORE - 2 }, "hot", 5, { 1.4, 2.4 }, 45, "Right", { 0, 0.6, 0 }),
	motes({ 4.6, 0, CORE + 2 }, "warm", 5, { 1.4, 2.4 }, 45, "Right", { 0, -0.6, 0 }),
}
doom.lamps = { { at = { 7, 0, CORE }, color = "core", reach = 14, bright = 2.5, beats = true, to = "Right" } }

local scenes: { ShowpieceKit.Scene } = { ground, doom }

return scenes
