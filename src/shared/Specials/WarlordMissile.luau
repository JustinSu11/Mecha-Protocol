--!strict
-- Ultimatum: the great wax seal never cools. It glows like a slow breath, drips fall from the wax, and embers rise past the stamp.
local SceneTools = require("../SceneTools")

local wave = SceneTools.wave

local scene = SceneTools.scene(
	"WarlordMissile",
	{ hot = { 255, 150, 110 }, warm = { 255, 70, 40 }, core = { 224, 16, 40 }, mist = { 150, 14, 30 } },
	SceneTools.still,
	function(now)
		return 0.88 + 0.16 * wave(now, 22)
	end
)
-- A drop that lets go of the wax and falls.
local function drip(at: { number }, rate: number)
	local made = SceneTools.motes(at, "warm", rate, { 0, 0.2 }, 0, "Bottom", { 0, -7, 0 })
	made.size = { 0.5, 0.35 }
	made.lasts = { 0.7, 0.9 }
	made.clear = 0
	made.light = true
	return made
end
local embers = SceneTools.motes({ 5.4, -1, -4.9 }, "warm", 4, { 1, 2 }, 60, "Top", { 0, 0.3, 0 })
embers.size = { 0.35, 0.1 }
embers.clear = 0
scene.air = {
	SceneTools.halo({ 3.4, 0, -4.9 }, "core", 6.5, 0.75),
	SceneTools.halo({ 3.6, -3.6, -4.9 }, "warm", 2.4, 0.75),
	embers,
	drip({ 3.2, -4.6, -4.4 }, 1.1),
	drip({ 3.3, -3.7, -6 }, 0.9),
	drip({ 1.4, -4.2, -3.9 }, 0.8),
	drip({ 0.4, -3.6, 2 }, 0.6),
	SceneTools.puffs("Mist", { 1.4, -4, -2 }, "mist", 1.6, { 2, 4.4 }, 0.8, { 0.4, 0.8 }, 60, "Bottom"),
}
scene.lamps = {
	{ at = { 7, -0.5, -4.9 }, color = "core", reach = 12, bright = 3, beats = true },
	{ at = { 3, -5, 1 }, color = "core", reach = 9, bright = 1.6, beats = true },
}
return scene
