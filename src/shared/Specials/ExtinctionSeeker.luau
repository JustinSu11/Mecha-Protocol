--!strict
-- Carrion Swarm: the two halves of the feather armor breathe apart and together, ghost light runs from the tail to the bill
-- along the way the ravens fly, a beam sweeps out of the eye, and a dart's point shines in the open bill.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave = SceneTools.wave
local halo = SceneTools.halo
local function at(x: number, y: number, z: number): { number }
	return { x, z * 0.986, -y * 0.997 }
end

local CORE = at(0.2, -4.6, 0)
local BORE = at(0.2, 6.8, 0)
local TIP = at(0.2, 8.95, 0)
local EYE = at(0.75, 3.1, 2.9)
local NECK = at(0.75, 1.2, 2.9)

local scene = SceneTools.scene(
	"ExtinctionSeeker",
	{ hot = { 208, 255, 226 }, warm = { 120, 255, 170 }, core = { 40, 232, 108 }, down = { 12, 20, 18 } },
	function(name, now)
		if name == "Look" then
			return 0, 0, 0, 0.1 * wave(now, 16), 0.38 * wave(now, 11), 0
		end
		-- One half of the feathers rises while the other one sinks.
		local side = if name == "Upper" then 1 else -1
		return 0, side * 0.55 * wave(now, 17), 0, 0, 0, 0
	end,
	function(now)
		return 0.85 + 0.1 * wave(now, 17) + 0.05 * wave(now, 89, 1)
	end
)
scene.bones = { Upper = { at = CORE }, Lower = { at = CORE }, Look = { at = NECK } }
scene.meshes = { ["Body_Primary.HaloA"] = "Upper", ["Body_Primary.HaloB"] = "Lower" }

local down = SceneTools.motes(at(1, -9, 0), "down", 2.5, { 1, 2 }, 40, "Back", { 0, -0.5, 0 })
down.name, down.size, down.lasts, down.shines, down.clear = "Down", { 0.34, 0.2 }, { 2, 2.8 }, false, 0.1
local sparks = SceneTools.motes(at(2.4, -8.6, 0), "core", 3, { 2, 3.2 }, 12, "Front")
sparks.name, sparks.size, sparks.lasts = "Stream", { 0.3, 0.1 }, { 1.4, 2 }
scene.air = {
	halo(at(0.6, -6.6, 0), "core", 3, 0.82),
	halo(CORE, "core", 3.8, 0.72),
	halo(at(0.6, -2.6, 0), "core", 3, 0.82),
	halo(at(0.2, -4.6, 0.4), "hot", 1, 0.45),
	halo(EYE, "core", 2, 0.5),
	halo(BORE, "core", 1.7, 0.35),
	halo(TIP, "core", 1.1, 0.3),
	halo(TIP, "hot", 0.45, 0.15),
	sparks,
	down,
}

local bands: { ShowpieceKit.Band } = {}
scene.bands = bands
local function band(
	name: string,
	color: string,
	from: { number },
	to: { number },
	out: { number },
	into: { number },
	wide: { number },
	clear: { number },
	bright: number
): ShowpieceKit.Band
	local made: ShowpieceKit.Band = {
		name = name,
		color = color,
		from = from,
		to = to,
		out = out,
		into = into,
		wide = wide,
		clear = clear,
		dots = 1,
		runs = 0,
		bright = bright,
		shines = 0.8,
	}
	table.insert(bands, made)
	return made
end

-- The way of the flock, from the tail to the bill. A light runs along each stretch of it.
local way = {
	at(2.06, -9, 0.4),
	at(2.94, -7, -0.6),
	at(3.2, -4.8, 0.3),
	at(3.26, -2.6, -0.5),
	at(3.27, -0.2, 0.5),
	at(2.6, 3.6, -0.25),
}
local function slope(i: number): { number }
	local a, b = way[math.max(1, i - 1)], way[math.min(#way, i + 1)]
	return { (b[1] - a[1]) / 6, (b[2] - a[2]) / 6, (b[3] - a[3]) / 6 }
end
for i = 1, #way - 1 do
	local stretch = band(
		"Flight",
		"core",
		way[i],
		way[i + 1],
		slope(i),
		slope(i + 1),
		{ 0.14, 0.14 },
		{ 0.55, 0.55 },
		2
	)
	stretch.runs, stretch.light = 0.8, i == 3
end

-- The eye searches: its beam turns, and the eye itself stays.
for _, side in { -0.5, 0, 0.5 } do
	local to = { EYE[1] + side, EYE[2], EYE[3] - 3.2 }
	local ahead = { side / 3, 0, -1 }
	local ray = band("Ray", "core", EYE, to, ahead, ahead, { 0.1, 0.55 }, { 0.4, 0.96 }, 2)
	ray.on = "Look"
	ray.light = side == 0
end

-- The darts on their clip catch the light one after the other.
for k = 0, 4 do
	local angle = -0.1 - 0.215 * k
	local spot = at(1.75 + 0.12 * (k % 2), -0.7 + math.cos(angle) * 3.95, -0.62 + math.sin(angle) * 3.95)
	local glint = halo(spot, "warm", 0.6, 0.3)
	glint.lasts, glint.rate = { 0.6, 0.6 }, 3
	glint.isOut = function(now: number): boolean
		return math.floor(now * 2.5) % 5 == k
	end
	table.insert(scene.air, glint)
end

scene.rings = {
	{
		at = BORE,
		lean = { math.pi / 2, 0 },
		color = "core",
		radius = 0.75,
		wide = 0.25,
		streaks = 3,
		turns = 0.3,
		bright = 2,
		clear = 0.3,
		flat = true,
		light = true,
	},
}
scene.lamps = {
	{ at = { 3.4, 0, CORE[3] }, color = "core", reach = 10, bright = 1.6, beats = true },
	{ at = { TIP[1], 0, TIP[3] - 0.6 }, color = "core", reach = 7, bright = 1.3 },
}
return scene
