--!strict
-- Lifeline: two groups of dark leeches that glow from inside drift round the jar, bubbles rise past them, and green light runs
-- through the glass veins to the point of the needle and out of it.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave = SceneTools.wave
local halo, motes = SceneTools.halo, SceneTools.motes
local function at(x: number, y: number, z: number): { number }
	return { x * 0.995, z * 1, -y * 1 }
end
local TIP = { 0.35, 9.95, 0 }
local MIDDLE = at(0.35, -2.7, 0)

local scene = SceneTools.scene(
	"WarlordRepairBeam",
	{ hot = { 226, 255, 190 }, warm = { 150, 240, 80 }, core = { 80, 210, 30 }, glass = { 190, 240, 200 } },
	function(name, now)
		local way = if name == "One" then 1 else -1
		return 0, 0, 0.4 * wave(now, 7, way), 0, 0, way * 0.2 * wave(now, 5, way * 2)
	end,
	function(now)
		return 0.95 + 0.1 * wave(now, 27) + 0.03 * wave(now, 89, 1)
	end
)
scene.bones = { One = { at = MIDDLE }, Two = { at = MIDDLE } }
scene.meshes = { ["Body_Glow.LampA"] = "One", ["Body_Glow.LampB"] = "Two" }

local bubbles = motes(at(1.6, -4.6, -2.1), "glass", 1.8, { 0.7, 1.1 }, 26, "Top")
bubbles.name, bubbles.size, bubbles.lasts = "Bubbles", { 0.22, 0.32 }, { 3, 3.6 }
local life = motes(at(0.35, 8.6, 0), "warm", 6, { 0.8, 2 }, 36, "Front")
life.size, life.lasts, life.light = { 0.45, 0.14 }, { 1.6, 2.6 }, true
scene.air = {
	halo(at(0.35, 10.1, 0), "core", 2.8, 0.35),
	halo(at(0.35, 10.1, 0), "hot", 0.9, 0.1),
	bubbles,
	life,
	halo(at(3.4, -2.8, 0), "core", 6, 0.93),
	halo(at(2.9, -4.4, 1), "glass", 1.1, 0.75),
}
for _, i in { 0, 2, 3, 5 } do
	local a = i * math.pi / 3 + math.pi / 6
	table.insert(
		scene.air,
		halo(at(0.35 + math.cos(a) * 2.5, 7.8 + (i % 2) * 0.5, math.sin(a) * 2.5), "core", 1.3, 0.62)
	)
end
local bands: { ShowpieceKit.Band } = {}
scene.bands = bands
-- A twisted thread of light that leaves the point and fades out.
local function thread(color: string, round: number, wide: number, clear: number, start: number, reach: number)
	local pieces = 8
	local function spot(u: number): ({ number }, { number })
		local a = u * 7 + start
		local r = round * math.sin(u * math.pi)
		local way = round * math.pi * math.cos(u * math.pi)
		return at(TIP[1] + math.cos(a) * r, TIP[2] + reach * u, TIP[3] + math.sin(a) * r),
			at(
				(math.cos(a) * way - math.sin(a) * 7 * r) / pieces / 3,
				reach / pieces / 3,
				(math.sin(a) * way + math.cos(a) * 7 * r) / pieces / 3
			)
	end
	for i = 0, pieces - 1 do
		local u, v = i / pieces, (i + 1) / pieces
		local from, out = spot(u)
		local to, into = spot(v)
		table.insert(bands, {
			name = "Thread",
			color = color,
			from = from,
			to = to,
			out = out,
			into = into,
			wide = { wide * (1 - 0.7 * u), wide * (1 - 0.7 * v) },
			clear = { clear + (1 - clear) * u * u, clear + (1 - clear) * v * v },
			dots = 1,
			runs = 0,
			bright = 2.4,
			shines = 0.8,
			light = i < 4,
		})
	end
end
thread("warm", 0.45, 0.2, 0.1, 0, 3)
thread("hot", 0.45, 0.14, 0.15, math.pi, 3)
-- Light runs through the upper and the lower vein to the front.
for _, side in { 1, -1 } do
	local points = {
		{ 1.25, -6.7, 2.1 },
		{ 1.9, -5.9, 3.55 },
		{ 1.95, -0.2, 3.55 },
		{ 1.5, 1.8, 2.8 },
		{ 1.05, 2.7, 1.35 },
	}
	for i = 1, #points - 1 do
		local p, q = points[i], points[i + 1]
		local from, to = at(p[1], p[2], p[3] * side), at(q[1], q[2], q[3] * side)
		local way = { (to[1] - from[1]) / 3, (to[2] - from[2]) / 3, (to[3] - from[3]) / 3 }
		table.insert(bands, {
			name = "Vein",
			color = "warm",
			from = from,
			to = to,
			out = way,
			into = way,
			wide = { 0.5, 0.5 },
			clear = { 0.45, 0.45 },
			dots = 3,
			runs = 0.6,
			bright = 2.2,
			shines = 0.8,
			light = i == 2,
		})
	end
end
scene.lamps = {
	{ at = at(4, -1, 1), color = "core", reach = 12, bright = 2.2, beats = true },
	{ at = at(0.35, 10.2, 0), color = "warm", reach = 7, bright = 2 },
}
return scene
