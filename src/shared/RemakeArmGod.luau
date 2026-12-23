--!strict
-- The effect of Smite, the God punching arm, in the format of `RemakeScenes`. The numbers are Claude's choices, taken from
-- the approved preview.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, turns = SceneTools.scene, SceneTools.turns
local halo, wave = SceneTools.halo, SceneTools.wave

-- Each ring of law turns around its own tilted axis. One turn of the three angles can't say that without flipping, so a
-- ring hangs on a chain of bones: lean it, turn it around the upright axis, and lean it back.
type Ring = { at: { number }, leanX: number, leanZ: number, count: number }
local function lean(at: { number }, axis: { number }, count: number): Ring
	local long = math.sqrt(axis[1] ^ 2 + axis[2] ^ 2 + axis[3] ^ 2)
	return { at = at, leanX = math.atan2(axis[3], axis[2]), leanZ = math.asin(-axis[1] / long), count = count }
end
local RINGS: { [string]: Ring } = {
	HaloA = lean({ 0, -0.79, 3.61 }, { -0.202, 0.949, 0.242 }, 4),
	LawA = lean({ 0, -8.98, 1.78 }, { 0.207, 0.973, -0.105 }, -3),
}

local smite = scene(
	"GodFist",
	{ hot = { 255, 250, 225 }, warm = { 255, 208, 80 }, core = { 255, 162, 20 } },
	function(name, now)
		local own, step = string.match(name, "^(%a+)(%d?)$")
		local ring = RINGS[own :: string]
		if step == "1" then
			return 0, 0, 0, ring.leanX, 0, ring.leanZ
		elseif step == "2" then
			return 0, 0, 0, 0, turns(now, ring.count), 0
		elseif step == "3" then
			return 0, 0, 0, 0, 0, -ring.leanZ
		end
		return 0, 0, 0, -ring.leanX, 0, 0
	end,
	function(now)
		return 0.95 + 0.07 * wave(now, 25) + 0.04 * wave(now, 83, 1)
	end
)
for name, ring in RINGS do
	smite.bones[name .. "1"] = { at = ring.at }
	smite.bones[name .. "2"] = { at = ring.at, on = name .. "1" }
	smite.bones[name .. "3"] = { at = ring.at, on = name .. "2" }
	smite.bones[name] = { at = ring.at, on = name .. "3" }
end
smite.meshes = { ["Body_Accent.HaloA"] = "HaloA", ["Body_Accent.LawA"] = "LawA" }
smite.hangs = "Hand"

-- A spot of the bolt: `x` out of its flat face, `s` along it from the middle of the fist, `h` across it.
local function bolt(x: number, s: number, h: number): { number }
	local axis = { -0.533, -0.482, -0.695 }
	local up = { -0.293, 0.876, -0.383 }
	local out = { 0.794, 0, -0.608 }
	return {
		out[1] * x + axis[1] * s + up[1] * h,
		-27 + out[2] * x + axis[2] * s + up[2] * h,
		-0.2 + out[3] * x + axis[3] * s + up[3] * h,
	}
end

local function between(a: { number }, b: { number }): { number }
	return { b[1] - a[1], b[2] - a[2], b[3] - a[3] }
end

local function band(
	from: { number },
	to: { number },
	out: { number },
	into: { number },
	color: string,
	wide: number,
	clear: number,
	dots: number,
	runs: number
): ShowpieceKit.Band
	return {
		name = "Bolt",
		color = color,
		from = from,
		to = to,
		out = out,
		into = into,
		wide = { wide, wide },
		clear = { clear, clear },
		dots = dots,
		runs = runs,
		bright = 1.4,
		shines = 0.6,
		light = true,
	}
end

local bands: { ShowpieceKit.Band } = {}
smite.bands = bands
-- Light that races along the middle of the bolt, on both of its faces.
for _, x in { -1.8, 1.8 } do
	for _, k in { -1, 1 } do
		local from, to = bolt(x, 3.6 * k, 0.4 * k), bolt(x, 17.5 * k, 0.8 * k)
		local way = between(from, to)
		table.insert(bands, band(from, to, way, way, "hot", 1.1, 0.35, 3, 1.1))
	end
end
-- Arcs that leap from one point of the bolt to the next, with two sharp corners each. They take turns, three out of four.
local arcs: { { { number } } } = {
	{ { 11.2, 6.4 }, { 12.4, 9.6 }, { 14.6, 6.6 }, { 16.2, 5.3 } },
	{ { 8.2, -5.1 }, { 9.6, -8 }, { 11.8, -4.8 }, { 13.2, -2.7 } },
	{ { -11.2, -6.4 }, { -12.4, -9.6 }, { -14.6, -6.6 }, { -16.2, -5.3 } },
	{ { -8.2, 5.1 }, { -9.6, 8 }, { -11.8, 4.8 }, { -13.2, 2.7 } },
}
for i, spots in arcs do
	for step = 1, 3 do
		local from, to = bolt(0, spots[step][1], spots[step][2]), bolt(0, spots[step + 1][1], spots[step + 1][2])
		local way = between(from, to)
		for _, look in { { color = "warm", wide = 1.8, clear = 0.55 }, { color = "hot", wide = 0.55, clear = 0 } } do
			local arc = band(from, to, way, way, look.color, look.wide, look.clear, 1, 0)
			arc.name, arc.solid = "Arc", true
			arc.isOut = function(now: number): boolean
				return math.floor(now * 5 + i * 1.7) % 4 ~= 0
			end
			table.insert(bands, arc)
		end
	end
end

local air: { ShowpieceKit.Air } = {}
smite.air = air
local function add(made: ShowpieceKit.Air, on: string?)
	made.hangs = on
	table.insert(air, made)
end
-- Small gold sparks that drift off, big enough to see.
local function sparks(color: string, at: { number }, rate: number, size: number, speed: number, on: string?)
	add({
		name = "Sparks",
		picture = "Dot",
		color = color,
		clear = 0,
		at = at,
		rate = rate,
		lasts = { 1.6, 2.4 },
		size = { size, 0.25 },
		speed = { speed * 0.6, speed },
		spread = 180,
		pull = { 0, 0.7, 0 },
		to = "Front",
		shines = true,
		covers = true,
	}, on)
end
sparks("hot", bolt(0, 16, 2), 3.5, 2.4, 4.5)
sparks("hot", bolt(0, -16, -2), 3.5, 2.4, 4.5)
sparks("warm", { 0, -3, 3 }, 2, 2, 6.5, "Fore")
sparks("warm", { 0, 17, 5 }, 1.5, 1.7, 6, "Upper")
-- The light round the bolt. It stays faint, so the jagged outline shows.
add(halo(bolt(0, 14, 2), "core", 8, 0.76))
add(halo(bolt(0, -14, -2), "core", 8, 0.76))
-- The heart of the coil, seen between its shells.
add(halo({ 4.6, -5.5, -0.5 }, "core", 5, 0.82), "Fore")
add(halo({ -4.6, -5.5, -0.5 }, "core", 5, 0.82), "Fore")
-- The lit eye on the shoulder.
add(halo({ 11.2, 33, 3 }, "warm", 3.4, 0.55), "Upper")

smite.lamps = {
	{ at = bolt(8, 9, 3), color = "warm", reach = 12, bright = 1.3, beats = true },
	{ at = { 9, -5, -4 }, color = "core", reach = 12, bright = 0.9, beats = true, hangs = "Fore" },
}

local scenes: { ShowpieceKit.Scene } = { smite }

return scenes
