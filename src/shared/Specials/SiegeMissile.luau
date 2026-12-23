--!strict
-- Ballista: the two rope springs creep a few degrees and settle again. The brake shoes glow hot and drop embers.
local SceneTools = require("../SceneTools")

local wave = SceneTools.wave
-- The middles of the two rope drums.
local RIGHT = { 4.51, 0, -3.7 }
local LEFT = { -4.51, 0, -3.7 }
-- The brake shoes: two on the winch and two on the outer drum, above and below.
local SHOES = {
	{ 2.23, -6.15, 7.9 },
	{ -2.23, -6.15, 7.9 },
	{ 6.5, 5.85, -3.2 },
	{ 6.5, -5.85, -3.2 },
}

local scene = SceneTools.scene(
	"SiegeMissile",
	{ hot = { 255, 214, 130 }, warm = { 255, 140, 40 }, core = { 255, 96, 16 }, smoke = { 130, 104, 96 } },
	function(name, now)
		local turn = 0.04 * wave(now, 17)
		return 0, if name == "HaloA" then -turn else turn, 0, 0, 0, 0
	end,
	function(now)
		return 0.86 + 0.14 * wave(now, 25) + 0.05 * wave(now, 101, 1)
	end
)
scene.bones = { HaloA = { at = RIGHT }, HaloB = { at = LEFT } }
scene.meshes = { ["Body_Secondary.HaloA"] = "HaloA", ["Body_Secondary.HaloB"] = "HaloB" }
for i, at in SHOES do
	table.insert(scene.air, SceneTools.halo(at, "core", if i < 3 then 3 else 2.4, 0.55))
	local embers = SceneTools.motes(at, "warm", 2.4, { 1, 2.4 }, 40, "Bottom", { 0, -5, 0 })
	embers.size = { 0.35, 0.15 }
	embers.lasts = { 1.2, 2 }
	embers.clear = 0
	embers.light = i < 3
	table.insert(scene.air, embers)
end
table.insert(
	scene.air,
	SceneTools.puffs("Smoke", { 0, -4.6, 7.9 }, "smoke", 1.5, { 0.8, 2.8 }, 0.75, { 1, 1.6 }, 14, "Top")
)
local lines = {}
scene.lines = lines
for _, side in { 1, -1 } do
	local glow = SceneTools.ray({ side * 4.51, -3.8, -3.7 }, { side * 4.51, 3.8, -3.7 }, "core", 2, 0.72)
	table.insert(lines, glow)
end
scene.lamps = {
	{ at = { 4, -3, 8 }, color = "core", reach = 12, bright = 3.5, beats = true },
	{ at = { 7.5, 2, -3.7 }, color = "warm", reach = 7, bright = 1.6, beats = true },
}
return scene
