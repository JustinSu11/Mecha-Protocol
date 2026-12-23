--!strict
-- Falconer: the coals breathe under the rail and throw embers, the spyglass searches, and the two bunches of bells sway.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave = SceneTools.wave
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs
local function at(x: number, y: number, z: number): { number }
	return { x * 0.995, z, -y }
end

local scene = SceneTools.scene(
	"SiegeSeeker",
	{ hot = { 255, 232, 180 }, warm = { 255, 140, 36 }, core = { 255, 82, 16 }, smoke = { 96, 80, 74 } },
	function(name, now)
		if name == "LampA" then
			return 0, 0, 0, 0, 0, 0.1 * wave(now, 28)
		end
		return 0, 0, 0, 0, -0.22 + 0.28 * wave(now, 11) + 0.04 * wave(now, 23, 1), 0
	end,
	function(now)
		return 0.86 + 0.1 * wave(now, 37) + 0.05 * wave(now, 131, 1)
	end
)
-- The bells hang from two brackets in one line along the rail, and the spyglass turns on its swivel.
scene.bones = { LampA = { at = at(1.3, 0, -0.7) }, LampB = { at = at(2.45, 0.9, -0.35) } }
scene.meshes = { ["Body_Accent.LampA"] = "LampA", ["Body_Accent.LampB"] = "LampB" }

local coals = at(0.35, 0.15, -2.55)
local flame = puffs("Flame", coals, "warm", 10, { 2.1, 0.5 }, 0.2, { 1.8, 3 }, 22, "Top")
flame.lasts, flame.shines, flame.covers, flame.light = { 0.5, 0.8 }, true, true, true
local embers = motes(coals, "warm", 3.4, { 1.2, 2.4 }, 45, "Top", { 0.5, -0.2, 0 })
embers.size, embers.clear, embers.light = { 0.34, 0.1 }, 0, true
scene.air = {
	flame,
	embers,
	halo(coals, "core", 5.4, 0.45),
	halo(at(2.2, 0.15, -2.7), "warm", 3, 0.6),
	puffs("Smoke", at(0.3, 0.2, 1.4), "smoke", 1.3, { 0.9, 3 }, 0.82, { 0.8, 1.3 }, 16, "Top"),
	halo(at(2.45, 3.3, 0.13), "warm", 2.2, 0.35, "LampB"),
	halo(at(2.45, 3.3, 0.13), "hot", 0.6, 0.15, "LampB"),
	halo(at(0, 9.7, 0.95), "hot", 0.8, 0.4),
}
-- The light that falls out of the spyglass goes where it looks.
local lens, far = at(2.45, 3.3, 0.13), at(2.45, 7, 0.13)
local way = { 0, 0, far[3] - lens[3] }
scene.bands = {
	{
		name = "Look",
		color = "warm",
		from = lens,
		to = far,
		out = way,
		into = way,
		wide = { 0.35, 1.3 },
		clear = { 0.55, 1 },
		dots = 1,
		runs = 0,
		bright = 1.6,
		shines = 0.8,
		on = "LampB",
	},
} :: { ShowpieceKit.Band }
scene.lamps = { { at = at(2.8, 0.15, -2.75), color = "warm", reach = 13, bright = 3, beats = true } }
return scene
