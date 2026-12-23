--!strict
-- Wingman: blue thrust stands under its two ducted fans, which tilt a little each on their own as it holds its place. A small
-- flame burns at its tail, its eye glints, and its lamps blink. Streaks turn inside the ducts.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave = SceneTools.wave
local POD = 4.09

local scene = SceneTools.scene("MilitaryDrone", {
	hot = { 214, 238, 255 },
	warm = { 120, 190, 255 },
	core = { 40, 108, 255 },
	green = { 60, 255, 130 },
	red = { 255, 50, 40 },
}, function(name, now)
	local late = if name == "HaloA" then 0 else 2.4
	return 0, 0, 0, 0.08 * wave(now, 15, late), 0, 0
end, function(now)
	return 0.92 + 0.08 * wave(now, 91)
end)
scene.bones = { HaloA = { at = { POD, -0.15, 0.34 } }, HaloB = { at = { -POD, -0.15, 0.34 } } }
scene.meshes = { ["Body_Primary.HaloA"] = "HaloA", ["Body_Primary.HaloB"] = "HaloB" }
local air: { ShowpieceKit.Air } = {}
local lines: { ShowpieceKit.Line } = {}
local rings: { ShowpieceKit.Ring } = {}
for i, side in { 1, -1 } do
	local bone = if i == 1 then "HaloA" else "HaloB"
	local mouth = { side * POD, -1.1, 0.34 }
	local glow = SceneTools.halo(mouth, "core", 3.6, 0.45)
	glow.on = bone
	glow.light = true
	table.insert(air, glow)
	table.insert(air, {
		name = "Thrust",
		picture = "Puff",
		color = "core",
		clear = 0.35,
		at = mouth,
		on = bone,
		rate = 11,
		lasts = { 0.45, 0.6 },
		size = { 2.9, 1.1 },
		speed = { 8, 10 },
		spread = 3,
		to = "Bottom",
		shines = true,
		covers = true,
		light = true,
	})
	local jet = SceneTools.ray(mouth, { side * POD, -6.4, 0.34 }, "core", 2.3, 0.35)
	jet.light = i == 1
	table.insert(lines, jet)
	table.insert(lines, SceneTools.ray(mouth, { side * POD, -4.4, 0.34 }, "hot", 1.8, 0.2))
	table.insert(rings, {
		at = { side * POD, 0.5, 0.34 },
		lean = { 0, 0 },
		color = "warm",
		radius = 1.05,
		wide = 0.28,
		streaks = 3,
		turns = side * 1.2,
		bright = 1,
		clear = 0.5,
		flat = true,
	})
	local nav = SceneTools.halo({ side * 5.95, -0.15, 0.34 }, if i == 1 then "green" else "red", 1.3, 0.2)
	nav.on = bone
	nav.isOut = function(now: number): boolean
		return wave(now, 75, i * 3) > -0.2
	end
	table.insert(air, nav)
end
table.insert(air, SceneTools.halo({ 0, -0.92, -5.35 }, "warm", 1.6, 0.35))
table.insert(air, SceneTools.halo({ 0, 0.15, 5.6 }, "core", 2.6, 0.45))
table.insert(air, {
	name = "Tail",
	picture = "Puff",
	color = "warm",
	clear = 0.3,
	at = { 0, 0.15, 5.4 },
	rate = 11,
	lasts = { 0.3, 0.45 },
	size = { 1.3, 0.3 },
	speed = { 5, 7 },
	spread = 4,
	to = "Back",
	shines = true,
	covers = true,
})
local beacon = SceneTools.halo({ 0, 2.5, -0.55 }, "red", 1.2, 0.3)
beacon.isOut = function(now: number): boolean
	return wave(now, 92) > 0.5
end
table.insert(air, beacon)
table.insert(lines, SceneTools.ray({ 0, 0.15, 5.3 }, { 0, 0.15, 9 }, "warm", 1.4, 0.45))
scene.air = air
scene.lines = lines
scene.rings = rings
scene.lamps = {
	{ at = { POD, -2.2, 0.34 }, color = "core", reach = 10, bright = 3, beats = true },
	{ at = { -POD, -2.2, 0.34 }, color = "core", reach = 10, bright = 3, beats = true },
}
return scene
