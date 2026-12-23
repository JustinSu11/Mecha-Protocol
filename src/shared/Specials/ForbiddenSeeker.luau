--!strict
-- Fate: a great slit eye that looks for its target from side to side, feather armor that breathes around it, small eyes among the
-- feathers, and a soft cone of light in front of the eye.
local SceneTools = require("../SceneTools")

local wave = SceneTools.wave
local halo = SceneTools.halo
local function at(x: number, y: number, z: number): { number }
	return { x, z * 0.966, -y * 0.964 }
end

local EYE = at(0, 5.6, 0)
local SEAT = at(0, -2, 0)

local scene = SceneTools.scene(
	"ForbiddenSeeker",
	{ hot = { 208, 255, 178 }, warm = { 140, 240, 90 }, core = { 62, 205, 58 }, dusk = { 16, 30, 20 } },
	function(name, now)
		if name == "Look" then
			-- The slit turns about the middle of the eye.
			return 0, 0, 0, 0, 0.2 * wave(now, 7) + 0.05 * wave(now, 19, 1), 0
		end
		-- The feathers breathe out toward the eye and back.
		return 0, 0, 0.45 * wave(now, 11), 0, 0, 0
	end,
	function(now)
		return 0.88 + 0.09 * wave(now, 13) + 0.03 * wave(now, 67, 1)
	end
)
scene.bones = { Look = { at = EYE }, Breath = { at = SEAT } }
scene.meshes = { ["Body_Hardware.HaloA"] = "Look", ["Body_Primary.HaloB"] = "Breath" }

local motes = SceneTools.motes(at(0, -1, 0), "warm", 4, { 2.2, 3.6 }, 14, "Front")
motes.size, motes.lasts = { 0.34, 0.12 }, { 2.4, 3.4 }
local haze = SceneTools.puffs("Haze", at(0, -7, 0), "dusk", 1.4, { 1.6, 3.8 }, 0.7, { 0.3, 0.6 }, 50, "Back")
scene.air = {
	halo(EYE, "core", 7, 0.9),
	halo(at(0, -0.5, 0), "core", 8, 0.86),
	halo(at(0, -5.5, 0), "core", 5.5, 0.86),
	motes,
	haze,
}
-- The cone of its look: halos that grow and fade, so it has no hard end.
for i = 1, 5 do
	local glow = halo(at(0, 8.2 + 1.25 * i, 0), "warm", 0.9 + 0.75 * i, 0.72 + 0.05 * i)
	glow.light = i == 2
	table.insert(scene.air, glow)
end

scene.lamps = {
	{ at = at(0, 9.6, 0), color = "core", reach = 8, bright = 1, beats = true },
	{ at = at(0, -3, 4.5), color = "warm", reach = 8, bright = 1.4, beats = true },
}
return scene
