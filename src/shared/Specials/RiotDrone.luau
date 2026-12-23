--!strict
-- News Chopper: a white searchlight cone reaches forward and down, the blue and red light bars take turns, the tally lamp blinks,
-- and the dish sweeps slowly while its rings leave it. The two rotors are one mesh marked Fan, which the game spins.
local SceneTools = require("../SceneTools")

local wave = SceneTools.wave
local FACE = { -4.05, -1.15, -1.35 }
local DISH = { 0, -0.15, 4.15 }

local scene = SceneTools.scene(
	"RiotDrone",
	{ hot = { 236, 244, 255 }, warm = { 170, 205, 255 }, core = { 40, 90, 255 }, red = { 255, 40, 44 } },
	function(_, now)
		return 0, 0, 0, 0, 0.45 * wave(now, 7), 0
	end,
	function(now)
		return 0.92 + 0.08 * wave(now, 66)
	end
)
scene.bones = { HaloA = { at = DISH } }
local function blue(now: number): boolean
	return wave(now, 66) > -0.1
end
local function red(now: number): boolean
	return wave(now, 66) < 0.1
end
local b = SceneTools.halo({ 5.4, 4, 0 }, "core", 4.4, 0.35)
b.isOut = blue
local r = SceneTools.halo({ -5.4, 4, 0 }, "red", 4.4, 0.35)
r.isOut = red
local lowB = SceneTools.halo({ 1.75, 0.15, -1.75 }, "core", 1.8, 0.35)
lowB.isOut = blue
local lowR = SceneTools.halo({ -1.75, 0.15, -1.75 }, "red", 1.8, 0.35)
lowR.isOut = red
local tally = SceneTools.halo({ 0, 4.45, 0 }, "red", 1.6, 0.3)
tally.isOut = function(now: number): boolean
	return wave(now, 50) > 0.3
end
scene.air = {
	b,
	r,
	lowB,
	lowR,
	tally,
	SceneTools.halo(FACE, "hot", 2.2, 0.35),
	SceneTools.halo({ -4.2, -1.4, -1.9 }, "warm", 4, 0.66),
	SceneTools.motes({ 0, -2.5, 0 }, "warm", 3, { 0.6, 1.2 }, 180, "Bottom"),
}
local beam = SceneTools.ray(FACE, { -6.4, -6, -9.5 }, "hot", 5.4, 0.5)
beam.light = true
scene.lines = { beam, SceneTools.ray(FACE, { -6.4, -6, -9.5 }, "warm", 2.2, 0.55) }
local rings = {}
for i, ring in { { 5.3, 0.55 }, { 6.1, 0.95 }, { 7, 1.4 } } do
	table.insert(rings, {
		at = { 0, -0.15, ring[1] },
		lean = { math.pi / 2, 0 },
		color = "warm",
		radius = ring[2],
		wide = 0.14,
		streaks = 1,
		turns = 0.4,
		bright = 2,
		clear = 0.15 + 0.17 * i,
		flat = true,
		light = i == 1,
	})
end
scene.rings = rings
scene.lamps = {
	{ at = { -4.2, -1.3, -2.4 }, color = "hot", reach = 16, bright = 3, to = "Front", wide = 70 },
	{ at = { 6, 4.2, 0 }, color = "core", reach = 11, bright = 3, beats = true },
	{ at = { -6, 4.2, 0 }, color = "red", reach = 11, bright = 3, beats = true },
}
scene.meshes = { ["Body_Secondary.HaloA"] = "HaloA" }
return scene
