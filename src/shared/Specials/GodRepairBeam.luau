--!strict
-- Aqua Vitae: two broad ribbons of living water turn slowly round the sphere and flow into the golden lotus, drops leave the
-- shell, and a warm light stands in the middle of the water.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave, turns = SceneTools.wave, SceneTools.turns
local halo, motes = SceneTools.halo, SceneTools.motes
local function at(x: number, y: number, z: number): { number }
	return { x * 1, z * 1, -y * 1 }
end
local TIP = { 0, 9.6, 0 }

local scene = SceneTools.scene("GodRepairBeam", {
	hot = { 255, 250, 224 },
	warm = { 255, 214, 140 },
	core = { 70, 226, 180 },
	foam = { 180, 255, 228 },
}, function(_, now)
	return 0, 0, 0, 0, 0, turns(now, 4)
end, function(now)
	return 0.92 + 0.09 * wave(now, 23) + 0.03 * wave(now, 89, 1)
end)
scene.bones = { Flow = { at = at(0, 0, 0) } }
scene.meshes = { ["Body_Glow.HaloA"] = "Flow", ["Body_Primary.HaloB"] = "Flow" }

local drips = motes(at(2.2, -0.8, -2.8), "foam", 3, { 0.3, 0.8 }, 70, "Bottom", { 0, -2.4, 0 })
drips.name, drips.size, drips.lasts = "Drips", { 0.3, 0.16 }, { 1.6, 2.2 }
local spray = motes(at(0.4, 4.4, 0), "foam", 4, { 1.6, 3 }, 180, "Top")
spray.name, spray.size, spray.lasts = "Spray", { 0.3, 0.1 }, { 1.4, 2 }
local give = motes(at(0, 9.6, 0), "warm", 7, { 1, 2.4 }, 34, "Front")
give.size, give.lasts, give.light = { 0.45, 0.14 }, { 1.2, 1.8 }, true
scene.air = {
	halo(at(2.9, -0.7, 0), "warm", 1.6, 0.6),
	halo(at(2.6, -0.7, 0), "core", 5.5, 0.88),
	halo(at(0, 9.9, 0), "warm", 3.4, 0.4),
	halo(at(0, 9.9, 0), "hot", 0.9, 0.15),
	drips,
	spray,
	give,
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
thread("core", 0.65, 0.26, 0.08, 0, 3.8)
thread("warm", 0.65, 0.16, 0.12, math.pi, 3.8)
-- Each ribbon goes once round the part, from the top or the foot of the sphere into the lotus. A soft broad light with a bright
-- line on each of its edges turns with the solid water.
for k = 0, 1 do
	local function path(u: number): (number, number, number)
		local a = k * math.pi + math.pi / 2 - u * math.pi * 2
		local r =
			math.min(3.95, 2 * math.max(0, 1 - u) ^ 1.5 + 0.75 * u + 2.15 * math.max(0, math.sin(math.pi * u)) ^ 0.8)
		return math.cos(a) * r, -1.4 + 10.6 * u, math.sin(a) * r
	end
	local function width(u: number): number
		return 0.25 + 1.6 * math.max(0, math.sin(math.pi * (0.12 + 0.82 * u))) ^ 1.1
	end
	curve(8, path, "core", width, function(u: number)
		return 0.62 + 0.3 * u ^ 3
	end, 1.6, true, "Flow")
	for _, side in { -0.55, 0.55 } do
		curve(
			8,
			function(u: number)
				local x, y, z = path(u)
				return x, y + side * width(u), z
			end,
			"foam",
			function()
				return 0.12
			end,
			function(u: number)
				return 0.2 + 0.6 * u ^ 3
			end,
			2,
			side > 0,
			"Flow"
		)
	end
end
-- Two streams of spray arch over and under the part, from the shell to the lotus. A second layer covers where its pieces meet.
for _, side in { 1, -1 } do
	local function stream(u: number): (number, number, number)
		local bow = math.max(0, math.sin(u * math.pi)) ^ 0.9
		return 0.2 + 0.9 * bow, -0.2 + 8.6 * u, side * (3.8 * (1 - u) + 0.7 * u + 2.5 * bow)
	end
	for k, wide in { 1.1, 0.3 } do
		for _, part in { { 0, 1, 6 }, { 1 / 12, 5 / 6, 5 } } do
			local function along(u: number): number
				return part[1] + u * part[2]
			end
			curve(
				part[3],
				function(u: number)
					return stream(along(u))
				end,
				if k == 1 then "core" else "foam",
				function(u: number)
					return wide * (0.4 + 0.6 * math.max(0, math.sin(along(u) * math.pi)))
				end,
				function(u: number)
					local ends = 1 - math.max(0, math.sin(along(u) * math.pi)) ^ 0.5
					return (if k == 1 then 0.55 else 0.3) + (if k == 1 then 0.45 else 0.7) * ends
				end,
				1.8,
				true
			)
		end
	end
end
scene.lamps = {
	{ at = at(3.6, 0.5, 0), color = "core", reach = 13, bright = 2, beats = true },
	{ at = at(0, 10, 0), color = "warm", reach = 7, bright = 2 },
}
return scene
