--!strict
-- Kettle: the water behind the porthole boils in blue light, the whistle blows a jet of steam, and wisps leave the valves and the
-- mouth of the tube.
local SceneTools = require("../SceneTools")

local wave = SceneTools.wave
local WHISTLE = { 5.3, 4.5, 10 }

local scene = SceneTools.scene(
	"RiotMissile",
	{ hot = { 222, 244, 255 }, warm = { 150, 214, 255 }, core = { 50, 140, 255 }, steam = { 214, 226, 240 } },
	SceneTools.still,
	function(now)
		return 0.92 + 0.08 * wave(now, 47) + 0.05 * wave(now, 131, 1)
	end
)
local bubbles = SceneTools.motes({ 7.6, -1.4, 7 }, "hot", 7, { 1.2, 2 }, 22, "Top")
bubbles.size = { 0.25, 0.4 }
bubbles.lasts = { 0.8, 1.2 }
bubbles.light = true
local jet = SceneTools.puffs("Whistle", WHISTLE, "steam", 3.6, { 0.5, 3 }, 0.35, { 4, 5.5 }, 5, "Top", { 0, 0, 1 })
jet.light = true
jet.lasts = { 1, 1.6 }
scene.air = {
	SceneTools.halo({ 8.1, -0.35, 7 }, "core", 4.6, 0.72),
	bubbles,
	jet,
	SceneTools.puffs("Valve", { 2, 6.9, 7.2 }, "steam", 1.4, { 0.4, 1.8 }, 0.6, { 1.2, 2 }, 14, "Top"),
	SceneTools.puffs("Drain", { 2, -6.9, 7.2 }, "steam", 1.2, { 0.4, 1.6 }, 0.65, { 1.2, 2 }, 14, "Bottom"),
	SceneTools.puffs("Mouth", { 2.4, 2.4, -6.4 }, "steam", 1.5, { 0.6, 2.2 }, 0.75, { 1, 1.6 }, 40, "Front"),
}
scene.lines = { SceneTools.ray(WHISTLE, { 6.3, 6.9, 11 }, "hot", 0.7, 0.2) }
scene.glass = { at = { 6.6, -0.35, 7 }, radius = 2, color = "warm", clear = 0.85 }
scene.lamps = { { at = { 9.5, -0.35, 7 }, color = "core", reach = 14, bright = 3.5, beats = true } }
return scene
