--!strict
-- Evil Eye: the pupil looks around, green light swells behind the three rings of glass, green smoke of the curse rises off the
-- bezel, and the four hover vanes push green light backwards.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave = SceneTools.wave

local scene = SceneTools.scene(
	"CataclysmDrone",
	{ hot = { 232, 255, 196 }, warm = { 150, 240, 60 }, core = { 80, 220, 30 }, sky = { 170, 220, 255 } },
	function(_, now)
		-- Where it looks: mostly one slow sweep, with a smaller one on top.
		local x = 0.24 * wave(now, 11) + 0.08 * wave(now, 31)
		local y = 0.17 * wave(now, 17, 1) + 0.05 * wave(now, 43)
		return x, y, 0, 0, 0, 0
	end,
	function(now)
		return 0.86 + 0.14 * wave(now, 29) + 0.04 * wave(now, 89, 1)
	end
)
scene.bones = { HaloA = { at = { 0, 0, -2 } } }
scene.meshes = { ["Body_Hardware.HaloA"] = "HaloA" }

local smoke = SceneTools.puffs(
	"Curse",
	{ 0, 4.8, 0.8 },
	"core",
	2.4,
	{ 1, 2.6 },
	0.78,
	{ 0.6, 1.2 },
	55,
	"Top",
	{ 0, 0, 0.5 }
)
smoke.shines = true
local motes = SceneTools.motes({ 0, 0, 0 }, "warm", 3.5, { 1.6, 2.8 }, 180, "Front")
motes.size = { 0.34, 0.1 }
scene.air = {
	SceneTools.halo({ 0, 0, 1.4 }, "core", 11.5, 0.8),
	SceneTools.halo({ 0, 0, 4.9 }, "warm", 3, 0.6),
	SceneTools.halo({ 0, -2.3, -6 }, "warm", 1.1, 0.4),
	-- The light that glints on the glass.
	SceneTools.halo({ -0.55, 0.75, -3.4 }, "sky", 0.8, 0.2),
	smoke,
	motes,
}
local lines: { ShowpieceKit.Line } = {}
scene.lines = lines
for _, degrees in { -38, 218, 142, 38 } do
	local a = math.rad(degrees)
	local low = math.sin(a) < 0
	local r = if low then 5.3 else 5.2
	local x, y, z = r * math.cos(a), r * math.sin(a), if low then 4.5 else 4.7
	table.insert(lines, {
		from = { x, y, z },
		to = { x, y, z + 2.6 },
		color = "warm",
		wide = 0.85,
		spreads = 0.2,
		bright = 1.4,
		clear = { 0.25, 1 },
		streaks = 1,
		speed = 3,
		picture = "Puff",
		light = not low,
	})
end
-- Thin arcs of the curse that crawl round between the rings of glass.
local bands: { ShowpieceKit.Band } = {}
scene.bands = bands
for i, ring in { { 3.06, -0.75, 0.6 }, { 2.07, -1.3, 2.7 }, { 4.5, -0.45, 4.4 } } do
	local r, z, start = ring[1], ring[2], ring[3]
	local sweep = 2.0
	local function at(a: number): { number }
		return { r * math.cos(a), r * math.sin(a), z }
	end
	local pull = r * 4 / 3 * math.tan(sweep / 4)
	local function along(a: number): { number }
		return { -pull * math.sin(a), pull * math.cos(a), 0 }
	end
	table.insert(bands, {
		name = "Arc",
		color = "warm",
		from = at(start),
		to = at(start + sweep),
		out = along(start),
		into = along(start + sweep),
		wide = { 0.3, 0.3 },
		clear = { 0.5, 0.5 },
		dots = 2,
		runs = if i % 2 == 0 then -0.6 else 0.6,
		bright = 2,
		shines = 1,
		light = i == 1,
	})
end
scene.lamps = {
	{ at = { 0, 0, 6 }, color = "core", reach = 12, bright = 2.4, beats = true },
	{ at = { 0, 0, -5.5 }, color = "sky", reach = 7, bright = 1.2 },
}
return scene
