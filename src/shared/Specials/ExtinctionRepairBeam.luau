--!strict
-- Last Rites: a light wanders slowly in the great flame of ice, its four plates of armor breathe, cold mist sinks from the
-- candles, and a thread of frost light leaves the blade.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave, turns = SceneTools.wave, SceneTools.turns
local halo, motes = SceneTools.halo, SceneTools.motes
local function at(x: number, y: number, z: number): { number }
	return { x * 1, z * 1, -y * 1 }
end
local TIP = { 0, 9.95, 0 }

local scene = SceneTools.scene("ExtinctionRepairBeam", {
	hot = { 236, 248, 255 },
	warm = { 160, 214, 255 },
	core = { 70, 160, 255 },
	mist = { 170, 205, 240 },
}, function(name, now)
	if name == "Soul" then
		return 0.3 * wave(now, 13, 1), 0, 0.9 * wave(now, 9), 0, 0, 0
	end
	local out = 0.2 * (1 - math.cos(turns(now, 21)))
	return 0, if name == "Over" then out else -out, 0, 0, 0, 0
end, function(now)
	return 0.92 + 0.1 * wave(now, 21) + 0.03 * wave(now, 79, 1)
end)
scene.bones = {
	Soul = { at = at(0, 0, 0) },
	Over = { at = at(0, 4.4, 2.4) },
	Under = { at = at(0, 4.4, -2.4) },
}
scene.meshes = { ["Body_Primary.LampA"] = "Over", ["Body_Primary.LampB"] = "Under" }

-- The light in the ice. It is drawn before the flame, so that it shows.
local function wandering(x: number, y: number, z: number, color: string, size: number, clear: number)
	local made = halo({ x, z, -y }, color, size, clear, "Soul")
	made.at = { x, z, 0 }
	return made
end
local mist = SceneTools.puffs("Mist", at(0.6, -3, -2.4), "mist", 2.2, { 1.2, 3.6 }, 0.74, { 0.4, 0.9 }, 55, "Bottom")
local snow = motes(at(1.5, 1, 2.8), "warm", 2, { 0.4, 1 }, 130, "Bottom", { 0, -0.5, 0 })
snow.name, snow.size, snow.lasts = "Snow", { 0.3, 0.14 }, { 2.6, 3.4 }
local flakes = motes(at(0, 9.8, 0), "hot", 5.5, { 1, 2.4 }, 34, "Front")
flakes.size, flakes.lasts, flakes.light = { 0.45, 0.14 }, { 1.2, 1.8 }, true
scene.air = {
	wandering(3, -1, 0, "warm", 4.4, 0.4),
	wandering(3.1, -1, 0, "hot", 2, 0.12),
	wandering(0, -1, 2.2, "warm", 2, 0.45),
	halo(at(2.6, 2.6, 0), "warm", 6, 0.76),
	halo(at(0, 10.1, 0), "core", 3, 0.35),
	halo(at(0, 10.1, 0), "hot", 1, 0.1),
	mist,
	snow,
	flakes,
}
-- A small cold light stands on every other candle.
for _, wick in { { 0.2, -4.55, 3.95 }, { 0.15, -0.95, 3.4 }, { -0.2, -2.7, -3.75 } } do
	table.insert(scene.air, halo(at(wick[1] + 0.5, wick[2], wick[3]), "core", 1.7, 0.55))
end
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
thread("warm", 0.55, 0.26, 0.08, 0, 3.6)
thread("hot", 0.55, 0.16, 0.12, math.pi, 3.6)
-- Threads of light wander up the face of the flame.
for i = 0, 1 do
	curve(
		5,
		function(u: number)
			local swing = math.sin(u * 7 + i * 3)
			return 2.6 * math.max(0, math.sin(u * math.pi)) ^ 0.5 + 0.1,
				-3.6 + 8.6 * u,
				1.3 * swing * math.sin(u * math.pi)
		end,
		if i == 0 then "warm" else "hot",
		function(u: number)
			return (if i == 0 then 0.22 else 0.1) * math.sin(u * math.pi) + 0.03
		end,
		function(u: number)
			return 1 - 0.6 * math.sin(u * math.pi)
		end,
		2.2,
		i == 0
	)
end
scene.lamps = {
	{ at = at(3.8, -1, 0), color = "core", reach = 14, bright = 2.6, beats = true },
	{ at = at(0, 10.2, 0), color = "warm", reach = 7, bright = 2 },
}
return scene
