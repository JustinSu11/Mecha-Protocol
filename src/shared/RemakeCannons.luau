-- The effect of the Warlord cannon that was remade from the parts guide, in the format of `RemakeScenes`. The numbers are Claude's choices,
-- taken from the approved preview.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave = SceneTools.scene, SceneTools.wave
local halo, motes, puffs, ray = SceneTools.halo, SceneTools.motes, SceneTools.puffs, SceneTools.ray

-- Warcry: the throat of the beast is full of red light, it breathes out red, and red drips from its jaws.
local beast = scene("WarlordCannon", {
	hot = { 255, 150, 110 },
	warm = { 255, 66, 36 },
	core = { 255, 20, 22 },
	blood = { 185, 0, 10 },
	smoke = { 46, 26, 30 },
}, function(_, now)
	return -0.012 - 0.018 * wave(now, 22), 0, 0, 0, 0, 0
end, function(now)
	return 0.95 + 0.25 * wave(now, 22)
end)
beast.bones = { HaloA = { at = { 0, 0, -8.4 } } }
beast.meshes = { ["Body_Primary.HaloA"] = "HaloA" }
beast.air = {
	puffs("Breath", { 0, -0.2, -13 }, "core", 2.2, { 1.2, 3.6 }, 0.6, { 1.6, 2.6 }, 18, "Front", { 0, 0.3, 0 }),
	motes({ 0, -0.4, -13 }, "warm", 2, { 2, 3.4 }, 16, "Front", { 0, 0.5, 0 }),
}
-- Both flanks of the mouth are open between the teeth, so light stands on both.
for _, side in { -1, 1 } do
	table.insert(beast.air, halo({ side * 2.5, -0.1, -9.6 }, "core", 4.6, 0.42))
	table.insert(beast.air, halo({ side * 2.4, 0, -12 }, "core", 4, 0.45))
	table.insert(beast.air, halo({ side * 2.2, 0, -14.2 }, "warm", 2.8, 0.45))
	table.insert(beast.air, halo({ side * 4.3, 3.8, -9.8 }, "warm", 1.5, 0.2))
	table.insert(
		beast.air,
		puffs("Smoke", { side * 1.6, 4.3, -16.7 }, "smoke", 0.8, { 0.5, 2 }, 0.55, { 0.7, 1.1 }, 20, "Top")
	)
	-- A drop swells under a fang and falls.
	table.insert(beast.air, {
		name = "Drip",
		picture = "Dot",
		color = "blood",
		clear = 0,
		at = { side * 1.7, -4.3, -15 },
		rate = 1.4,
		lasts = { 1, 1.2 },
		size = { 0.9, 0.65 },
		speed = { 0.1, 0.3 },
		spread = 0,
		pull = { 0, -7, 0 },
		to = "Bottom",
		covers = true,
	})
end
table.insert(beast.air, halo({ 5.9, 0, 12.4 }, "core", 3.8, 0.45))
local throat: { ShowpieceKit.Line } = {}
beast.lines = throat
for _, side in { -1, 1 } do
	-- A broad red glow along the whole gullet, and shafts of it that stand between the teeth.
	table.insert(throat, ray({ side * 2.3, 0, -8 }, { side * 2.2, 0, -16 }, "core", 3.2, 0.45, 1.2))
	for _, z in { -10.3, -13 } do
		table.insert(throat, ray({ side * 2.3, -2.3, z }, { side * 2.6, 2.3, z - 0.3 }, "warm", 1.3, 0.35, 1.2))
	end
end
beast.lamps = {
	{ at = { 4.2, 0, -11.5 }, color = "core", reach = 9, bright = 4, beats = true },
	{ at = { -4.2, 0, -11.5 }, color = "core", reach = 9, bright = 4, beats = true },
}

return { beast }
