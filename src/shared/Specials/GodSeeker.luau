--!strict
-- Fathom: mint light stands in the glass bell and rises to its crown, the prayer ribbons drift behind it, the glass floats hang
-- and bob, and plankton hovers around them.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave = SceneTools.wave
local halo, motes = SceneTools.halo, SceneTools.motes
local function at(x: number, y: number, z: number): { number }
	return { x, z, -y * 0.997 }
end

local scene = SceneTools.scene(
	"GodSeeker",
	{ hot = { 222, 255, 232 }, warm = { 255, 228, 186 }, core = { 46, 232, 152 } },
	function(name, now)
		if name == "HaloA" then
			return 0, 0, 0, 0, 0, 0.12 * wave(now, 12)
		end
		return 0, 0.2 * wave(now, 13), 0, 0, 0, 0.2 * wave(now, 7, 1.6)
	end,
	function(now)
		return 0.86 + 0.14 * wave(now, 24)
	end
)
local CX = 0.25
scene.bones = { HaloA = { at = at(CX, 0, 0) }, HaloB = { at = at(CX, 0, 0) } }
scene.meshes = { ["Body_Secondary.HaloA"] = "HaloA", ["Body_Secondary.HaloB"] = "HaloB" }

local rise = motes(at(CX, 0.2, 0), "core", 4.6, { 1, 1.8 }, 45, "Front")
rise.size, rise.light = { 0.45, 0.15 }, true
local plankton = motes(at(CX, -5, 0), "core", 2.6, { 0.6, 1.6 }, 180, "Back")
plankton.size = { 0.34, 0.2 }
scene.air = {
	halo(at(CX, 1.9, 0), "core", 6.4, 0.66),
	halo(at(CX, 1.9, 0), "hot", 2.4, 0.55),
	rise,
	plankton,
	halo(at(CX, 9.7, 0), "core", 1.7, 0.4),
	halo(at(2.4, 5.6, 2.2), "core", 0.9, 0.7),
	halo(at(CX, -7.3, 1.7), "core", 1.8, 0.6),
	halo(at(CX, -7.3, -1.7), "core", 1.8, 0.6),
}
-- The sense lantern on its stalk throws a faint light ahead.
local eye, far = at(2.45, 6.3, 2.2), at(3, 9, 2.4)
local way = { (far[1] - eye[1]) / 3, (far[2] - eye[2]) / 3, (far[3] - eye[3]) / 3 }
scene.bands = {
	{
		name = "Look",
		color = "core",
		from = eye,
		to = far,
		out = way,
		into = way,
		wide = { 0.25, 1.1 },
		clear = { 0.7, 1 },
		dots = 1,
		runs = 0,
		bright = 1.4,
		shines = 0.8,
		light = true,
	},
} :: { ShowpieceKit.Band }
scene.glass = { at = at(CX, 2.3, 0), radius = 2.9, color = "core", clear = 0.86 }
scene.lamps = {
	{ at = at(3.4, 1.9, 0), color = "core", reach = 12, bright = 2, beats = true },
	{ at = at(CX, -4, -3), color = "core", reach = 9, bright = 1.4, beats = true },
}
return scene
