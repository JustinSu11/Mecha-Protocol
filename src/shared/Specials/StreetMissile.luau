--!strict
-- Wrong Turn: the three lamps of the traffic light go red, amber, green, and light runs along the neon arrow under the missile.
local SceneTools = require("../SceneTools")

local wave = SceneTools.wave
-- The lamps go round once in this many seconds.
local ROUND = 8

local scene = SceneTools.scene(
	"StreetMissile",
	{ hot = { 224, 255, 240 }, warm = { 255, 170, 30 }, core = { 40, 240, 160 }, red = { 255, 40, 24 } },
	SceneTools.still,
	function(now)
		return 0.9 + 0.1 * wave(now, 108)
	end
)
scene.air = {
	SceneTools.motes({ 4.2, -1.2, 1 }, "core", 3, { 1, 2 }, 50, "Top"),
	SceneTools.motes({ 2.6, 1.15, 10.5 }, "core", 2, { 2, 3 }, 20, "Back"),
	SceneTools.halo({ 2.6, 1.15, 10.3 }, "core", 1.6, 0.4),
	SceneTools.halo({ 4.1, -3.3, -9.3 }, "core", 3, 0.6),
}
for i, stand in { { "red", 3.8 }, { "warm", -0.6 }, { "core", -5 } } do
	local at = { 4.4, -5.1, stand[2] :: number }
	local function isOn(now: number): boolean
		return math.floor(now % ROUND / ROUND * 3) == i - 1
	end
	for _, look in { { 4.2, 0.3 }, { 1.7, 0.2 } } do
		local halo = SceneTools.halo(at, stand[1] :: string, look[1], look[2])
		halo.isOut = isOn
		table.insert(scene.air, halo)
	end
end
scene.lines = {
	{
		from = { 4.3, -1.73, 7 },
		to = { 4.3, -1.73, -4.8 },
		color = "core",
		wide = 1.1,
		bright = 1.6,
		clear = { 0.35, 0.35 },
		streaks = 3,
		speed = 5,
		light = true,
	},
	{
		from = { -1.43, 6.45, 1.2 },
		to = { -1.43, 6.45, -4.4 },
		color = "core",
		wide = 0.7,
		bright = 1.4,
		clear = { 0.4, 0.4 },
		streaks = 2,
		speed = 3,
	},
}
scene.lamps = { { at = { 7, -4.4, -0.6 }, color = "warm", reach = 13, bright = 3 } }
return scene
