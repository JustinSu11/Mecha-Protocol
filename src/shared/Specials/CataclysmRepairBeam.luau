--!strict
-- Phoenix Thread: the great wheel turns, fire stands on the two distaffs and is drawn into one bright thread that runs to the
-- needle and on, and four loose bobbins rock round it.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave, turns = SceneTools.wave, SceneTools.turns
local halo, motes = SceneTools.halo, SceneTools.motes
local function at(x: number, y: number, z: number): { number }
	return { x * 0.995, z * 1, -y * 1 }
end
local TIP = { 0.5, 9.95, 0 }

local scene = SceneTools.scene("CataclysmRepairBeam", {
	hot = { 255, 232, 150 },
	warm = { 255, 170, 40 },
	core = { 255, 100, 24 },
	pink = { 255, 34, 110 },
}, function(name, now)
	if name == "Wheel" then
		return 0, 0, 0, turns(now, 4), 0, 0
	end
	return 0, 0, 0, 0, 0, 0.2 * wave(now, 6)
end, function(now)
	return 0.92 + 0.12 * wave(now, 27) + 0.04 * wave(now, 143, 1)
end)
scene.bones = { Wheel = { at = at(0.5, -5.3, 0) }, Bobbins = { at = at(0.5, 1.3, 0) } }
scene.meshes = { ["Body_Primary.HaloA"] = "Wheel", ["Body_Secondary.HaloB"] = "Bobbins" }

local embers = motes(at(0.5, 9.9, 0), "warm", 5, { 0.8, 2 }, 50, "Front")
embers.size, embers.lasts = { 0.4, 0.1 }, { 1.4, 2.2 }
scene.air = {
	halo(at(0.5, 10, 0), "pink", 3.4, 0.3),
	halo(at(0.5, 10, 0), "hot", 1, 0.1),
	halo(at(1.9, -5.3, 0), "warm", 1.8, 0.6),
	embers,
}
for _, side in { 1, -1 } do
	table.insert(scene.air, halo(at(1.7, 1.6, 2.72 * side), "pink", 3.8, 0.55))
	table.insert(scene.air, halo(at(1.5, 1.6, 2.72 * side), "warm", 1.3, 0.55))
	local flame = motes(at(0.6, 1.6, 2.9 * side), "pink", 5, { 1, 1.8 }, 35, if side > 0 then "Top" else "Bottom")
	flame.name, flame.picture = "Flame", "Puff"
	flame.size, flame.lasts, flame.clear = { 1.3, 0.3 }, { 0.6, 1 }, 0.45
	flame.covers, flame.light = true, true
	table.insert(scene.air, flame)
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
-- The one thread: a broad orange glow with a bright line in it, from the spool through the eyelets and the needle.
for k, wide in { 0.75, 0.26 } do
	curve(
		3,
		function(u: number)
			return 0.5, 3.2 + 6.75 * u, 0
		end,
		if k == 1 then "core" else "hot",
		function()
			return wide
		end,
		function()
			return if k == 1 then 0.4 else 0
		end,
		if k == 1 then 2 else 3,
		true
	)
end
thread("warm", 0.5, 0.2, 0.05, 0, 3.6)
thread("pink", 0.5, 0.14, 0.15, math.pi, 3.6)
for _, side in { 1, -1 } do
	-- Two strands of fire are drawn from each knot into the thread.
	for i, start in { -0.7, 0.7 } do
		curve(
			3,
			function(u: number)
				local twist = start + u * 5
				local round = 0.45 * math.sin(u * math.pi)
				return 0.4 + 0.1 * u + math.cos(twist) * round,
					1.2 + 3 * u,
					-- Its direction is taken just past the end, where a fraction power of a number below zero is no number.
					side * (2.2 * math.max(0, 1 - u) ^ 1.4 + math.sin(twist) * round * 0.5)
			end,
			if i == 1 then "warm" else "pink",
			function(u: number)
				return 0.24 * (1 - 0.6 * u)
			end,
			function(u: number)
				return 0.15 + 0.2 * u
			end,
			2.4
		)
	end
	-- Tongues of flame lick off it, outward and to the front.
	for i, tongue in { { 0.9, -1.2, 1.3 }, { -0.4, 0.9, 1.5 }, { 0.5, 1.9, 0.9 } } do
		curve(
			2,
			function(u: number)
				return 0.5 + tongue[1] * u + 0.25 * math.sin(u * 5 + i),
					1.6 + tongue[2] * u * u + 0.3 * u,
					side * (3.0 + tongue[3] * u)
			end,
			if i == 2 then "warm" else "pink",
			function(u: number)
				return 0.8 * (1 - u) + 0.05
			end,
			function(u: number)
				return 0.05 + 0.85 * u
			end,
			2.2,
			i == 1
		)
	end
end
scene.lamps = {
	{ at = at(3.6, 0.6, 0), color = "core", reach = 13, bright = 2.4, beats = true },
	{ at = at(0.5, 10.2, 0), color = "warm", reach = 7, bright = 2 },
}
return scene
