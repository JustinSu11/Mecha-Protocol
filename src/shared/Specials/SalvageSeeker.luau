--!strict
-- Stray Dog: the old headlight sweeps to and fro on its gooseneck with a warm, soft cone, like a guard dog that looks around.
local SceneTools = require("../SceneTools")

local wave = SceneTools.wave
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs
local function at(x: number, y: number, z: number): { number }
	return { x * 0.995, z, -y * 0.961 }
end
local LENS = at(2.22, 7.55, -1.52)
local AHEAD = at(1.55, 13.4, -2.3)

local scene = SceneTools.scene(
	"SalvageSeeker",
	{ hot = { 255, 244, 214 }, warm = { 255, 198, 110 }, core = { 255, 150, 60 }, smoke = { 124, 116, 108 } },
	function(_, now)
		return 0, 0, 0, 0.05 * wave(now, 21), -0.3 * wave(now, 10), 0
	end,
	function(now)
		return 0.86 + 0.06 * wave(now, 83) + 0.04 * wave(now, 191, 1)
	end
)
scene.bones = { Head = { at = at(2.5, 4.9, -1.25) } }
scene.meshes = { ["Body_Primary.LampA"] = "Head", ["Body_Glow.LampA"] = "Head" }
scene.air = {
	halo(LENS, "core", 4.6, 0.62, "Head"),
	halo(LENS, "warm", 1.7, 0.45, "Head"),
	{
		name = "Dust",
		picture = "Dot",
		color = "warm",
		clear = 0.2,
		at = LENS,
		on = "Head",
		rate = 3,
		lasts = { 1.6, 2.6 },
		size = { 0.25, 0.12 },
		speed = { 1.6, 2.6 },
		spread = 18,
		shines = true,
	},
	puffs("Smoke", at(1, -10.2, 0.35), "smoke", 3, { 0.5, 2.6 }, 0.6, { 0.8, 1.4 }, 14, "Back", { 0, -0.3, 0 }),
	motes(at(0, 2.9, -1.75), "warm", 1, { 0.6, 1.6 }, 70, "Front"),
}
-- The cone: a row of soft lights that grow and get fainter, so that it has no edge and fades to nothing at its end.
for i = 1, 7 do
	local far = (i - 1) / 6
	local spot = {}
	for axis = 1, 3 do
		spot[axis] = LENS[axis] + (AHEAD[axis] - LENS[axis]) * (0.14 + 1.06 * far)
	end
	table.insert(
		scene.air,
		SceneTools.halo(spot, if i < 3 then "hot" else "warm", 1.7 + 2.9 * far, 0.62 + 0.33 * far, "Head")
	)
end
scene.lamps = { { at = at(2.1, 9, -1.7), color = "warm", reach = 14, bright = 3, beats = true } }
return scene
