--!strict
-- Doomsayer: a piece of a missile field. Sick green light stands in the seven silos and swells from one to the next, fumes crawl out
-- of them, and the lids that came off float in front and breathe.
local SceneTools = require("../SceneTools")

local wave = SceneTools.wave
-- How far the six outer silos are from the middle, and the depth where the light in them shows.
local CELL = 4.15
local DEEP = -7.2

local scene = SceneTools.scene(
	"CataclysmMissile",
	{ hot = { 226, 255, 120 }, warm = { 168, 235, 40 }, core = { 110, 200, 20 }, smoke = { 92, 104, 62 } },
	function(_, now)
		return 0, 0, 0.36 * wave(now, 12), 0, 0, 0.05 * wave(now, 9, 1)
	end,
	function(now)
		return 0.9 + 0.14 * wave(now, 17) + 0.05 * wave(now, 89, 1)
	end
)
scene.bones = { HaloA = { at = { 0, 0, -10.35 } } }
scene.meshes = { ["Body_Primary.HaloA"] = "HaloA" }

-- The six outer silos in turn: a soft glow in each, and fumes out of every second one.
for i = 0, 5 do
	local a = math.pi * i / 3
	local at = { CELL * math.cos(a), CELL * math.sin(a), DEEP }
	table.insert(scene.air, SceneTools.halo(at, "core", 3.6, 0.42))
	if i % 2 == 0 then
		local out = { at[1] * 1.12, at[2] * 1.12, DEEP - 0.6 }
		local drift = { 0.35 * math.cos(a), 0.35 * math.sin(a) + 0.25, 0 }
		table.insert(
			scene.air,
			SceneTools.puffs("Fumes", out, "core", 1.2, { 1.4, 4.2 }, 0.8, { 0.5, 1.1 }, 30, "Front", drift)
		)
	end
end
local ash = SceneTools.motes({ 0, 0, DEEP - 1 }, "hot", 3, { 0.8, 1.8 }, 70, "Front")
ash.size = { 0.36, 0.12 }
for _, air in
	{
		SceneTools.halo({ 0, 0, DEEP - 0.9 }, "warm", 5.2, 0.5),
		SceneTools.puffs(
			"Smoke",
			{ 0, 0, DEEP - 1 },
			"smoke",
			1.2,
			{ 2, 5 },
			0.8,
			{ 0.6, 1.2 },
			45,
			"Front",
			{ 0, 0.5, 0 }
		),
		ash,
	}
do
	table.insert(scene.air, air)
end

-- The clock: one light runs round the twelve strokes on the front edge, once in twelve seconds.
scene.rings = {
	{
		at = { 0, 0, -5.6 },
		lean = { math.pi / 2, 0 },
		color = "hot",
		radius = 6.7,
		wide = 0.7,
		streaks = 1,
		turns = 0.083,
		bright = 1.8,
		clear = 0.15,
		light = true,
	},
}
scene.lamps = {
	{ at = { 0, 0, -8.6 }, color = "warm", reach = 15, bright = 3.4, beats = true },
	-- Falls on the inside of the lids.
	{ at = { 3.2, 0, -8.2 }, color = "core", reach = 9, bright = 1.8, beats = true },
}
return scene
