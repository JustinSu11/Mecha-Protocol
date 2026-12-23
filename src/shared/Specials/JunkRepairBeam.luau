--!strict
-- Duct Tape: amber melt glows in the glass chamber, a drop of glue falls from the nozzle now and then, and the two big gears of the
-- feed turn against each other.
local SceneTools = require("../SceneTools")

local wave, turns = SceneTools.wave, SceneTools.turns
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs
local function at(x: number, y: number, z: number): { number }
	return { x * 0.995, z * 0.994, -y * 0.994 }
end
local TIP = at(0, 9.8, -0.6)

local sparks = motes(TIP, "warm", 4, { 0.6, 1.2 }, 40, "Front", { 0, -1, 0 })
sparks.lasts, sparks.size = { 0.8, 1.3 }, { 0.45, 0.2 }

local scene = SceneTools.scene(
	"JunkRepairBeam",
	{ hot = { 255, 236, 170 }, warm = { 255, 170, 40 }, core = { 255, 120, 10 }, smoke = { 204, 194, 180 } },
	function(name, now)
		if name == "Upper" then
			return 0, 0, 0, turns(now, 3), 0, 0
		end
		return 0, 0, 0, -turns(now, 3), 0, 0
	end,
	function(now)
		return 0.86 + 0.1 * wave(now, 37) + 0.05 * wave(now, 101, 1)
	end
)
scene.bones = { Upper = { at = at(1, -2.1, 0.98) }, Lower = { at = at(1, -2.1, -0.98) } }
scene.meshes = { ["Body_Detail.HaloA"] = "Upper", ["Body_Accent.HaloB"] = "Lower" }
scene.air = {
	halo(at(1.9, 3, 0), "core", 5.6, 0.72),
	halo(TIP, "warm", 2.4, 0.35),
	halo(TIP, "hot", 0.9, 0.25),
	-- The drop that falls, one every few seconds.
	{
		name = "Drop",
		picture = "Dot",
		color = "warm",
		clear = 0,
		at = at(0, 9.7, -1),
		rate = 0.4,
		lasts = { 0.9, 0.9 },
		size = { 0.75, 0.55 },
		speed = { 0.3, 0.3 },
		spread = 0,
		pull = { 0, -14, 0 },
		to = "Bottom",
		shines = true,
		covers = true,
		light = true,
	},
	sparks,
	puffs("Smoke", at(0, 7.1, 1.1), "smoke", 3, { 0.5, 2 }, 0.7, { 0.8, 1.3 }, 14, "Top"),
}
scene.lamps = { { at = at(3.6, 3, 0), color = "core", reach = 13, bright = 3, beats = true } }
return scene
