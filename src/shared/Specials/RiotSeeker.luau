--!strict
-- Hornet Nest: amber light stands in the launch cells and comes through the paper of the small nest under the back of the pod. One
-- hornet crawls on the paper and one hovers beside the head.
local SceneTools = require("../SceneTools")

local wave = SceneTools.wave
local halo, motes = SceneTools.halo, SceneTools.motes
local function at(x: number, y: number, z: number): { number }
	return { x * 0.995, z * 0.974, -y }
end
local MOUTH = at(2.1, -3.9, -1.95)

local scene = SceneTools.scene(
	"RiotSeeker",
	{ hot = { 255, 232, 170 }, warm = { 255, 180, 60 }, core = { 255, 140, 20 } },
	function(name, now)
		if name == "Crawl" then
			return 0, 0.08 * wave(now, 35), 0.3 * wave(now, 17), 0.08 * wave(now, 23), 0, 0
		end
		return 0.15 * wave(now, 29, 1), 0.4 * wave(now, 21), 0.2 * wave(now, 37), 0, 0.15 * wave(now, 13), 0
	end,
	function(now)
		return 0.9 + 0.12 * wave(now, 33) + 0.05 * wave(now, 131, 1)
	end
)
scene.bones = { Crawl = { at = at(1.5, -3.4, -0.55) }, Hover = { at = at(2.7, 0.9, -2.2) } }
scene.meshes = { ["Body_Accent.LampA"] = "Crawl", ["Body_Accent.Slide"] = "Hover" }
local mouth = halo(MOUTH, "core", 3.2, 0.25)
local heart = halo(at(2.15, -3.9, -1.95), "hot", 1.3, 0.1)
scene.air = {
	mouth,
	heart,
	-- Light that comes through the paper, above and below.
	halo(at(1, -3.6, -1), "core", 3.2, 0.72),
	halo(at(0.9, -4.2, -3), "core", 2.8, 0.75),
	halo(at(-0.45, 6.9, 0.7), "core", 3.2, 0.7),
	halo(at(-0.45, 6.8, 0.7), "warm", 1.3, 0.55),
	motes(MOUTH, "warm", 8, { 0.8, 1.8 }, 60, "Top", { 0, 0.3, 0 }),
}
scene.lamps = { { at = at(3.3, -3.9, -1.7), color = "core", reach = 12, bright = 3, beats = true } }
return scene
