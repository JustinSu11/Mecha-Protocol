--!strict
-- Long Shadow: the lit ice drum turns slowly, so that the wolves cut into its wall run around it, the ring of ice needles turns,
-- cold mist sinks off the ice and a little snow drifts.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave, turns = SceneTools.wave, SceneTools.turns
local halo, motes, puffs, ray = SceneTools.halo, SceneTools.motes, SceneTools.puffs, SceneTools.ray
local function at(x: number, y: number, z: number): { number }
	return { x * 0.995, z, -y * 0.995 }
end

local scene = SceneTools.scene(
	"ColossusSeeker",
	{ hot = { 214, 236, 255 }, warm = { 130, 186, 255 }, core = { 56, 122, 255 }, mist = { 168, 200, 236 } },
	function(name, now)
		if name == "HaloA" then
			return 0, 0, 0, 0, turns(now, 4), 0
		end
		return 0, 0, 0, 0, 0, turns(now, 3)
	end,
	function(now)
		return 0.86 + 0.07 * wave(now, 25) + 0.04 * wave(now, 143, 1)
	end
)
local CX, CY = 0.72, -1.3
scene.bones = { HaloA = { at = at(CX, CY, 0) }, HaloB = { at = at(0, 3.1, 0) } }
scene.meshes = { ["Body_Hardware.HaloA"] = "HaloA", ["Body_Secondary.HaloB"] = "HaloB" }

local function mist(spot: { number }, rate: number): ShowpieceKit.Air
	return puffs("Mist", spot, "mist", rate, { 1.3, 3.6 }, 0.68, { 0.5, 0.9 }, 40, "Bottom", { 0, -0.3, 0 })
end
local snow = motes(at(CX, CY, 1), "hot", 1.6, { 1, 2.2 }, 180, "Top", { 0, -0.6, 0 })
snow.size = { 0.3, 0.14 }
scene.air = {
	mist(at(CX + 1.6, CY, -2.4), 2.6),
	mist(at(CX, CY + 2.2, -2), 2),
	mist(at(0, -6.4, -1.4), 1.7),
	mist(at(0, 6.4, -1), 1.4),
	snow,
	halo(at(CX, CY, -2.6), "core", 5, 0.66),
	halo(at(CX, CY, 2.7), "warm", 2.6, 0.72),
	halo(at(0, 10, 0), "warm", 1.8, 0.35),
	halo(at(0, 10, 0), "hot", 0.7, 0.2),
	halo(at(0, 9.6, 1.3), "warm", 1.2, 0.45),
}
-- Cold light falls out of the slits of the drum.
local rays: { ShowpieceKit.Line } = {}
scene.lines = rays
for i = 1, 7 do
	local a = -math.pi / 2 + math.pi * (i - 1) / 6
	local x, y = math.cos(a), math.sin(a)
	local ray_ = ray(at(CX + x * 2.8, CY + y * 2.8, 1.35), at(CX + x * 4.8, CY + y * 4.8, 0.3), "warm", 0.6, 0.72)
	ray_.light = i == 3 or i == 5
	table.insert(rays, ray_)
end
scene.lamps = {
	{ at = at(4.8, CY, 0), color = "core", reach = 15, bright = 2.2, beats = true },
	{ at = at(2.4, CY, -3.8), color = "core", reach = 9, bright = 2, beats = true },
}
return scene
