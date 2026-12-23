--!strict
-- Bloodhound: the seeker dish in the lit glass nose looks slowly around, and a ring of light leaves it now and then. The ramjets
-- shimmer at the back, and the lamps of the generator go green, amber, red.
local SceneTools = require("../SceneTools")

local wave = SceneTools.wave
local DISH = { 0, 3.9, -9 }

local scene = SceneTools.scene("MilitaryMissile", {
	hot = { 255, 236, 200 },
	warm = { 255, 186, 80 },
	core = { 255, 140, 30 },
	green = { 60, 255, 120 },
	red = { 255, 60, 40 },
	haze = { 176, 184, 208 },
}, function(_, now)
	return 0.12 * wave(now, 10, 1), 0.25 * wave(now, 8), 0, 0, 0, 0
end, function(now)
	return 0.92 + 0.08 * wave(now, 57)
end)
scene.bones = { HaloA = { at = DISH } }
scene.meshes = { ["Body_Secondary.HaloA"] = "HaloA" }
local motes = SceneTools.motes({ 0, 3.9, -9.6 }, "hot", 3, { 0.3, 0.8 }, 180, "Top")
motes.lasts = { 1, 1.6 }
motes.size = { 0.25, 0.15 }
scene.air = {
	SceneTools.halo(DISH, "core", 5, 0.72),
	SceneTools.halo({ 0, 3.9, -10.6 }, "hot", 0.9, 0.2),
	motes,
}
for _, side in { 1, -1 } do
	local jet = SceneTools.puffs(
		"Jet",
		{ 0, 0.7 + side * 3, 6 },
		"haze",
		2.6,
		{ 1.2, 2.8 },
		0.72,
		{ 3, 4 },
		5,
		"Back",
		{ 0, 0.3, 0 }
	)
	jet.lasts = { 1, 1.4 }
	table.insert(scene.air, jet)
	table.insert(scene.air, SceneTools.halo({ 0, 0.7 + side * 3, 5.7 }, "core", 2, 0.5))
	for i, color in { "green", "warm", "red" } do
		local lamp = SceneTools.halo({ side * 2.8, -5.75, -(5.75 + (i - 1) * 0.55) * 0.98 }, color, 1, 0.2)
		lamp.isOut = function(now: number): boolean
			return math.floor(now * 1.5) % 3 == i - 1
		end
		table.insert(scene.air, lamp)
	end
end
scene.glass = { at = { 0, 3.85, -9.4 }, radius = 2.05, color = "warm", clear = 0.72 }
scene.rings = {
	{
		at = { 0, 3.9, -10.5 },
		lean = { math.pi / 2, 0 },
		color = "warm",
		radius = 0.9,
		wide = 0.18,
		streaks = 3,
		turns = 0.3,
		bright = 1.6,
		clear = 0.3,
		light = true,
	},
}
scene.lamps = { { at = { 0, 3.9, -10 }, color = "core", reach = 10, bright = 2, beats = true } }
return scene
