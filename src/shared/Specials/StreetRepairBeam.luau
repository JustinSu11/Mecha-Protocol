--!strict
-- Body Shop: magenta and blue paint glows in the two cups, a mist of it leaves the air cap, the curing lamps glow and the rack of
-- sanding discs turns.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave, turns = SceneTools.wave, SceneTools.turns
local halo, motes, puffs, ray = SceneTools.halo, SceneTools.motes, SceneTools.puffs, SceneTools.ray
local function at(x: number, y: number, z: number): { number }
	return { x * 0.974, z * 0.974, -y * 0.998 }
end
local TIP = at(0, 9.8, 0)

local sparks = motes(TIP, "hot", 6, { 3, 5 }, 18, "Front", { 0, -1.5, 0 })
sparks.lasts, sparks.size = { 0.4, 0.8 }, { 0.3, 0.15 }

local scene = SceneTools.scene(
	"StreetRepairBeam",
	{ hot = { 255, 214, 244 }, warm = { 255, 150, 50 }, core = { 255, 36, 150 }, blue = { 80, 60, 255 } },
	function(_, now)
		return 0, 0, 0, 0, 0, -turns(now, 3)
	end,
	function(now)
		return 0.86 + 0.08 * wave(now, 25) + 0.04 * wave(now, 119, 1)
	end
)
scene.bones = { Discs = { at = at(0, -8.2, 0) } }
scene.meshes = { ["Body_Primary.HaloA"] = "Discs" }
scene.air = {
	puffs("Mist", TIP, "core", 5, { 0.5, 2.2 }, 0.45, { 3, 4.5 }, 16, "Front"),
	puffs("Haze", at(0, 10.6, 0), "blue", 2, { 1, 2.8 }, 0.6, { 2, 3 }, 22, "Front"),
	sparks,
	halo(TIP, "core", 1.6, 0.3),
	halo(at(2.4, 0.35, 2.5), "core", 4, 0.82),
	halo(at(2.4, 0.35, -2.5), "blue", 4, 0.8),
}
-- The lamps glow one after the other around the hoop.
for i, spot in { { 2.66, 1.1 }, { 1.1, 2.66 }, { 2.66, -1.1 }, { 1.1, -2.66 } } do
	local made = halo(at(spot[1], 7.15, spot[2]), "warm", 1.9, 0.55)
	made.isOut = function(now: number): boolean
		return wave(now, 30, i * 1.57) > -0.5
	end
	table.insert(scene.air, made)
end
local jet: { ShowpieceKit.Line } =
	{ ray(TIP, at(0, 12.6, 0), "hot", 1.1, 0.45), ray(TIP, at(0, 13.4, 0), "core", 2.4, 0.6) }
scene.lines = jet
scene.lamps = { { at = at(3.6, 0.4, 0), color = "core", reach = 13, bright = 2.5, beats = true } }
return scene
