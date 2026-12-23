--!strict
-- Heart of the Mountain: a great drop of teal light gathers under the dripstone, lets one drop fall into the pool, which rings,
-- and a double thread of light leaves the crystal.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave = SceneTools.wave
local halo, motes = SceneTools.halo, SceneTools.motes
local function at(x: number, y: number, z: number): { number }
	return { x * 0.995, z * 1, -y * 1 }
end
local TIP = { 0.1, 9.98, 0 }
local PERIOD = 4

local scene = SceneTools.scene(
	"ColossusRepairBeam",
	{ hot = { 208, 255, 244 }, warm = { 100, 232, 205 }, core = { 30, 200, 168 }, mist = { 90, 180, 165 } },
	SceneTools.still,
	function(now)
		-- One calm heartbeat.
		return 0.9 + 0.2 * math.max(0, wave(now, 33)) ^ 3 + 0.03 * wave(now, 97, 1)
	end
)

local fall = motes(at(0.95, -0.15, -0.8), "hot", 1 / PERIOD, { 0.1, 0.1 }, 0, "Bottom", { 0, -7, 0 })
fall.name, fall.size, fall.lasts, fall.clear = "Fall", { 0.4, 0.65 }, { 0.55, 0.55 }, 0
fall.covers, fall.light = true, true
local splash = motes(at(0.95, -0.15, -1.6), "warm", 14, { 1.4, 2.4 }, 65, "Top", { 0, -7, 0 })
splash.name, splash.size, splash.lasts = "Splash", { 0.3, 0.12 }, { 0.35, 0.5 }
splash.isOut = function(now: number): boolean
	local x = now % PERIOD
	return x > 0.55 and x < 0.75
end
local rising = motes(at(1.6, -0.2, -1.5), "warm", 2.4, { 0.4, 0.9 }, 45, "Top")
rising.size, rising.lasts = { 0.25, 0.1 }, { 2.4, 3 }
local give = motes(at(0.1, 9.4, 0), "warm", 6, { 0.9, 2 }, 40, "Front")
give.size, give.lasts, give.light = { 0.45, 0.14 }, { 1.6, 2.4 }, true
local mist = SceneTools.puffs("Mist", at(1.4, -0.2, -1.6), "mist", 1.6, { 1, 2.4 }, 0.88, { 0.2, 0.4 }, 60, "Top")
scene.air = {
	halo(at(2.2, -0.15, 0.2), "core", 3.8, 0.55),
	halo(at(1.9, -0.15, 0.1), "hot", 1.3, 0.3),
	halo(at(2.2, -0.15, -1.9), "core", 3.6, 0.82),
	halo(at(0.1, 8.4, 0), "core", 3.4, 0.68),
	halo(at(0.1, 10.1, 0), "hot", 0.9, 0.15),
	fall,
	splash,
	rising,
	give,
	mist,
}
local bands: { ShowpieceKit.Band } = {}
scene.bands = bands
-- A band of light along a curve, in pieces. `spot(u)` is a point of the curve for u from 0 to 1, in the preview's own numbers.
local function curve(
	pieces: number,
	spot: (number) -> (number, number, number),
	color: string,
	wide: (number) -> number,
	clear: (number) -> number,
	bright: number,
	light: boolean?,
	on: string?
)
	local function there(u: number): { number }
		local x, y, z = spot(u)
		return at(x, y, z)
	end
	local function way(u: number): { number }
		local a, b = there(u - 0.01), there(u + 0.01)
		local k = 1 / 0.02 / pieces / 3
		return { (b[1] - a[1]) * k, (b[2] - a[2]) * k, (b[3] - a[3]) * k }
	end
	for i = 0, pieces - 1 do
		local u, v = i / pieces, (i + 1) / pieces
		table.insert(bands, {
			name = "Curve",
			color = color,
			from = there(u),
			to = there(v),
			out = way(u),
			into = way(v),
			wide = { wide(u), wide(v) },
			clear = { clear(u), clear(v) },
			dots = 1,
			runs = 0,
			bright = bright,
			shines = 0.8,
			on = on,
			light = light,
		})
	end
end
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
thread("warm", 0.6, 0.24, 0.1, 0, 3.2)
thread("hot", 0.6, 0.15, 0.15, math.pi, 3.2)
-- Rings run out over the pool after the drop has landed: a small one first, then a wide one.
for k, ring in { { 0.65, 0.6, 1.2 }, { 1.3, 1.0, 1.7 } } do
	for i = 0, 3 do
		local first = #bands + 1
		curve(
			1,
			function(u: number)
				local a = (i + u) * math.pi / 2
				return 0.95 + math.cos(a) * ring[1], -0.15 + math.sin(a) * ring[1], -1.68
			end,
			"warm",
			function()
				return 0.13
			end,
			function()
				return 0.15 + 0.2 * k
			end,
			2.2,
			true
		)
		bands[first].isOut = function(now: number): boolean
			local x = now % PERIOD
			return x > ring[2] and x < ring[3]
		end
	end
end
scene.lamps = {
	{ at = at(2.8, -0.15, 0.2), color = "core", reach = 12, bright = 2.2, beats = true },
	{ at = at(0.1, 10.2, 0), color = "warm", reach = 7, bright = 2 },
}
return scene
