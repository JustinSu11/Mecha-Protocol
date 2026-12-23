--!strict
-- Plague of Locusts: three big locusts circle the gun, the compound eye looks from side to side, grain runs out of the eaten
-- holes, a sick green light breathes in the egg mass and the muzzle breathes a little of it out.
local SceneTools = require("../SceneTools")

local wave, turns = SceneTools.wave, SceneTools.turns
local halo = SceneTools.halo
local function at(x: number, y: number, z: number): { number }
	return { x * 0.952, z * 0.952, -y }
end

-- The joint under the head, the eye, the egg mass, the mouth of the barrel and the tips of the feelers.
local NECK = at(0.35, 6.5, 2.4)
local EYE = at(0.35, 9.0, 2.45)
local CORE = at(0.35, -3.86, 0)
local MOUTH = at(0.35, 8.6, 0)
local TIPS = { at(2.7, 9.75, 3.65), at(-2, 9.75, 3.65) }

local scene = SceneTools.scene(
	"CataclysmSeeker",
	{ hot = { 232, 255, 176 }, warm = { 255, 188, 40 }, core = { 160, 236, 30 }, bug = { 34, 44, 12 } },
	function(name, now)
		if name == "Swarm" then
			return 0, 0, 0, 0, 0, turns(now, 4)
		end
		return 0, 0, 0, 0, -0.08 + 0.32 * wave(now, 11), 0
	end,
	function(now)
		return 0.86 + 0.09 * wave(now, 38) + 0.05 * wave(now, 97, 1)
	end
)
scene.bones = { Swarm = { at = CORE }, Head = { at = NECK } }
scene.meshes = { ["Body_Accent.HaloA"] = "Swarm", ["Body_Secondary.HaloB"] = "Head" }

local eye = halo(EYE, "core", 2.2, 0.55, "Head")
local heart = halo(at(1.7, -3.86, 0), "core", 3, 0.75)
scene.air = {
	heart,
	halo(at(1.2, -2.6, 0.2), "hot", 0.9, 0.45),
	eye,
	halo(MOUTH, "core", 1.6, 0.45),
	halo(TIPS[1], "core", 0.8, 0.3, "Head"),
	halo(TIPS[2], "core", 0.8, 0.3, "Head"),
}
for _, from in { at(1.2, -5.6, -1.3), at(1.9, -4.1, -0.1) } do
	local grain = SceneTools.motes(from, "warm", 4, { 0.2, 0.6 }, 30, "Bottom", { 0, -3.4, 0 })
	grain.name, grain.size, grain.lasts, grain.shines = "Grain", { 0.28, 0.22 }, { 0.7, 0.9 }, false
	grain.clear = 0
	table.insert(scene.air, grain)
end
local bugs = SceneTools.motes(at(1.8, -3.6, 0.3), "bug", 2.5, { 0.5, 1.2 }, 90, "Top", { 0.2, 0, 0 })
bugs.name, bugs.size, bugs.lasts, bugs.shines, bugs.clear = "Bugs", { 0.3, 0.2 }, { 1.6, 2.2 }, false, 0
local breath = SceneTools.motes(MOUTH, "core", 4, { 0.8, 1.6 }, 35, "Front")
breath.size, breath.lasts, breath.shines = { 0.35, 0.1 }, { 0.9, 1.3 }, true
table.insert(scene.air, bugs)
table.insert(scene.air, breath)

-- Green sparks circle the egg mass inside the silo, and a few turn around the mouth.
scene.rings = {
	{
		at = CORE,
		lean = { math.pi / 2, 0 },
		color = "core",
		radius = 1.2,
		wide = 0.35,
		streaks = 5,
		turns = 0.3,
		bright = 2,
		clear = 0.3,
		flat = true,
		light = true,
	},
	{
		at = MOUTH,
		lean = { math.pi / 2, 0 },
		color = "core",
		radius = 0.8,
		wide = 0.25,
		streaks = 3,
		turns = -0.4,
		bright = 2,
		clear = 0.35,
		flat = true,
	},
}
scene.lamps = {
	{ at = { 3.2, 0, CORE[3] }, color = "core", reach = 9, bright = 1.6, beats = true },
	{ at = { MOUTH[1], 0, MOUTH[3] - 1 }, color = "core", reach = 7, bright = 1.4 },
}
return scene
