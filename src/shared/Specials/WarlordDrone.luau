--!strict
-- War Hawk: its nine exhaust stubs spit green fire backwards in the firing order of a radial engine, with sparks and dark green
-- smoke. Walk turns the propeller, with a streak of light behind each blade, and its wing tips carry a gold and a red lamp.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave = SceneTools.wave

local scene = SceneTools.scene(
	"WarlordDrone",
	{
		hot = { 222, 255, 180 },
		warm = { 132, 236, 66 },
		core = { 56, 200, 30 },
		smoke = { 36, 58, 30 },
		gold = { 255, 190, 40 },
		red = { 255, 50, 36 },
	},
	SceneTools.still,
	function(now)
		return 0.88 + 0.12 * wave(now, 50) + 0.04 * wave(now, 180)
	end
)
-- Where each stub ends, seen from behind, going around.
local STUBS = {
	{ -0.6, 3.73 },
	{ -2.86, 2.47 },
	{ -3.78, 0.06 },
	{ -2.93, -2.38 },
	{ -0.71, -3.71 },
	{ 1.84, -3.3 },
	{ 3.53, -1.35 },
	{ 3.57, 1.24 },
	{ 1.94, 3.24 },
}
local air: { ShowpieceKit.Air } = {}
local lines: { ShowpieceKit.Line } = {}
for i, stub in STUBS do
	local at = { stub[1] * 0.72, stub[2] * 0.72, 4.35 }
	-- A radial engine fires every other cylinder, so the burst goes around twice for each turn.
	local turn = (i - 1) * 5 % 9
	table.insert(air, {
		name = "Fire",
		picture = "Puff",
		color = "warm",
		clear = 0.15,
		at = at,
		rate = 5,
		lasts = { 0.3, 0.45 },
		size = { 1.3, 0.35 },
		speed = { 6, 8 },
		spread = 5,
		to = "Back",
		shines = true,
		covers = true,
		isOut = function(now: number): boolean
			return wave(now, 80, turn * 2 * math.pi / 9) > -0.5
		end,
		light = i % 3 == 1,
	})
	local jet = SceneTools.ray(at, { stub[1] * 0.74, stub[2] * 0.74, 7.2 }, "core", 1.1, 0.3)
	jet.light = i % 3 == 1
	table.insert(lines, jet)
end
table.insert(air, SceneTools.halo({ 0, 0, 4.9 }, "core", 6, 0.72))
table.insert(air, SceneTools.motes({ 0, 0, 4.6 }, "hot", 2.5, { 3, 6 }, 40, "Back"))
table.insert(air, SceneTools.puffs("Smoke", { 0, 0.5, 6 }, "smoke", 2, { 2, 4.6 }, 0.75, { 2, 3 }, 30, "Back"))
table.insert(air, SceneTools.halo({ 5.78, 4.15, 1.1 }, "gold", 1.4, 0.25))
table.insert(air, SceneTools.halo({ -5.78, 4.15, 1.1 }, "red", 1.4, 0.25))
scene.air = air
scene.lines = lines
scene.rings = {
	{
		at = { 0, 0, -3.75 },
		lean = { math.pi / 2, 0 },
		color = "gold",
		radius = 5.6,
		wide = 0.3,
		streaks = 3,
		-- As fast as Walk turns the propeller of a mech that rests.
		turns = 1.9,
		bright = 1,
		clear = 0.8,
		light = true,
	},
}
scene.lamps = {
	{ at = { 0, 0, 6 }, color = "core", reach = 15, bright = 4, beats = true },
	{ at = { 0, 0, -3 }, color = "warm", reach = 7, bright = 1.5, beats = true },
}
return scene
