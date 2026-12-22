--!strict
-- How the dying star in the second Forbidden thruster moves, and the colors of its effect. Justin approved the look on 2026-12-22 and
-- asked for "minimal movement" (docs/models/star-thruster.md): the star and what is drawn off it turn, its cage breathes, and light
-- runs along the spars to the nozzle. models/parts/ForbiddenThruster2.py builds the model. The big flame while the pilot boosts is
-- the one of every thruster (src/client/ThrusterFlames.luau).
local ShowpieceKit = require("./ShowpieceKit")

local DyingStar = {}

DyingStar.ID = "ForbiddenThruster2"

DyingStar.COLORS = {
	star = { 255, 138, 58 },
	flame = { 255, 90, 24 },
	core = { 255, 200, 110 },
	skirt = { 240, 46, 12 },
}
DyingStar.colors = ShowpieceKit.colors(DyingStar.COLORS)

DyingStar.SECONDS = 18
-- The plates come in this many groups, and each moves out and back by this many studs.
DyingStar.GROUPS = 8
DyingStar.BREATH = 0.12
-- The lights on the spars are this far apart, and each takes this long to get to where the next one was.
DyingStar.STEP = 2.6
DyingStar.EVERY = 2

DyingStar.bones = {
	Star = { at = { 0, 0, -2.9 } },
	Flow = { at = { 0, 0, 0 } },
	Lights = { at = { 0, 0, 0 } },
} :: { [string]: ShowpieceKit.Bone }
local ways: { [string]: { number } } = {}
for i = 1, DyingStar.GROUPS do
	local a = ((i - 1) % 4 + 0.5) * math.pi / 2
	local front = if i > 4 then -1 else 1
	DyingStar.bones[`Plates{i}`] = { at = { 3.2 * math.cos(a), 3.2 * math.sin(a), -2.9 + 2.4 * front } }
	ways[`Plates{i}`] = { 0.8 * math.cos(a), 0.8 * math.sin(a), 0.6 * front, i }
end

function DyingStar.glow(now: number): number
	return 0.95 + 0.07 * math.sin(now * math.pi / 3)
end

-- The front is -Z, and the nozzle points along +Z.
function DyingStar.move(name: string, now: number): (number, number, number, number, number, number)
	local turn = now * 2 * math.pi / DyingStar.SECONDS
	if name == "Star" then
		return 0, 0, 0, 0, 0, turn
	elseif name == "Flow" then
		-- The streams wind around the axis, so turning them makes them run into the nozzle.
		return 0, 0, 0, 0, 0, -3 * turn
	elseif name == "Lights" then
		-- When they start over, each one is where the next one was. The ends are inside of clamps.
		return 0, 0, DyingStar.STEP * (now / DyingStar.EVERY % 1), 0, 0, 0
	end
	local way = ways[name]
	-- One group after the other.
	local out = DyingStar.BREATH * math.sin(now * math.pi / 3 + way[4] * 2.4)
	return way[1] * out, way[2] * out, way[3] * out, 0, 0, 0
end

-- A band of light along a curve, in this many pieces. Each piece leaves where the one before it arrived.
local function along(curve: (number) -> { number }, pieces: number, look: (number, number) -> ShowpieceKit.Band)
	local function way(v: number): { number }
		local a, b = curve(v - 0.001), curve(v + 0.001)
		local reach = 1 / (0.002 * 3 * pieces)
		return { (b[1] - a[1]) * reach, (b[2] - a[2]) * reach, (b[3] - a[3]) * reach }
	end
	for i = 1, pieces do
		local v0, v1 = (i - 1) / pieces, i / pieces
		local band = look(v0, v1)
		band.from, band.to, band.out, band.into = curve(v0), curve(v1), way(v0), way(v1)
		table.insert(DyingStar.bands, band)
	end
end
local function around(angle: number, radius: number, z: number): { number }
	return { radius * math.cos(angle), radius * math.sin(angle), z }
end

DyingStar.bands = {} :: { ShowpieceKit.Band }
-- The fire that is drawn off the star: a whirling funnel of threads into the nozzle, and three loose streams around it. They follow
-- the thin threads in the model, wind the same way and turn with them. The light on them runs from the star to the nozzle.
DyingStar.FUNNEL = 11
for q = 1, DyingStar.FUNNEL do
	local start, runs = 2 * math.pi * (q - 1) / DyingStar.FUNNEL, 0.7 + 0.13 * (q * 3 % 5)
	along(
		function(v)
			local wide = 2.16 + (1.15 - 2.16) * (1 - (1 - math.min(v, 1)) ^ 2.1)
			return around(start + 2.6 * v, wide, -1.23 + 4.13 * v)
		end,
		2,
		function(v0, v1)
			return {
				name = "Funnel",
				color = if q % 3 == 0 then "core" else "star",
				from = {},
				to = {},
				out = {},
				into = {},
				wide = { 1.15 - 0.4 * v0, 1.15 - 0.4 * v1 },
				clear = { 0.15, 0.15 },
				dots = 2,
				runs = runs,
				bright = 2,
				shines = 0.8,
				on = "Flow",
			}
		end
	)
end
for q = 1, 3 do
	local start = 2 * math.pi * (q - 1) / 3
	local function curve(v: number): { number }
		local wide = 2.62 + (0.8 - 2.62) * v * v + 0.85 * math.sin(math.pi * math.min(1, v * 1.15)) * (1 - v * 0.4)
		return around(start + 3.4 * v, wide, -2.5 + 5.4 * v)
	end
	-- A soft body of glowing gas, and hot light that runs through it.
	for _, layer in
		{
			{ color = "flame", wide = 3, clear = 0.1, dots = 1, runs = 0.55, bright = 2.4 },
			{ color = "core", wide = 0.9, clear = 0, dots = 2, runs = 1.1, bright = 1.8 },
		}
	do
		along(curve, 3, function(v0, v1)
			return {
				name = "Stream",
				color = layer.color,
				from = {},
				to = {},
				out = {},
				into = {},
				wide = { layer.wide * (1 - 0.4 * v0), layer.wide * (1 - 0.4 * v1) },
				clear = { layer.clear, layer.clear },
				dots = layer.dots,
				runs = layer.runs,
				bright = layer.bright,
				shines = 0.8,
				on = "Flow",
			}
		end)
	end
end

-- The flame that always burns in the nozzle. A red skirt starts wide inside of the bell and draws together, streaks run down it, and
-- a pale core sits in its middle.
type Tongue = {
	radius: { number },
	wide: { number },
	clear: { number },
	dots: number,
	runs: number,
	bright: number,
	shines: number,
	light: boolean?,
}
local function flame(name: string, color: string, at: { number }, turn: number, look: Tongue)
	local from, to = at[1], at[2]
	table.insert(DyingStar.bands, {
		name = name,
		color = color,
		from = around(turn, look.radius[1], from),
		to = around(turn, look.radius[2], to),
		out = { -math.cos(turn) * look.radius[1] * 0.75, -math.sin(turn) * look.radius[1] * 0.75, (to - from) * 0.32 },
		into = { 0, 0, (to - from) * 0.4 },
		wide = look.wide,
		clear = look.clear,
		dots = look.dots,
		runs = look.runs,
		bright = look.bright,
		shines = look.shines,
		light = look.light,
	})
end
DyingStar.SKIRT = 9
for i = 1, DyingStar.SKIRT do
	local turn = 2 * math.pi * i / DyingStar.SKIRT
	flame("Skirt", "skirt", { 5.2, 17 + i % 3 * 0.8 }, turn, {
		radius = { 3.5, 0.8 },
		wide = { 4, 2.6 },
		clear = { 0, 0.25 },
		dots = 1,
		runs = 0,
		bright = 1.1,
		shines = 0.45,
		light = true,
	})
	flame("Streak", if i % 2 == 0 then "star" else "flame", { 6.5, 17 }, turn + 0.35, {
		radius = { 3.2, 0.6 },
		wide = { 1.3, 0.9 },
		clear = { 0.1, 1 },
		dots = 2,
		runs = 1.1 + 0.17 * (i * 2 % 5),
		bright = 1.4,
		shines = 0.9,
	})
end
for _, layer in
	{ { color = "star", wide = 4.4, to = 16, bright = 1.4 }, { color = "core", wide = 3, to = 15, bright = 1.9 } }
do
	flame("Core", layer.color, { 4, layer.to }, 0, {
		radius = { 0, 0 },
		wide = { layer.wide, layer.wide * 0.6 },
		clear = { 0, 0.1 },
		dots = 1,
		runs = 0,
		bright = layer.bright,
		shines = 0.7,
		light = true,
	})
end

DyingStar.air = {
	-- What comes loose at the end of the flame.
	{
		name = "Flame",
		picture = "Puff",
		color = "flame",
		clear = 0.55,
		at = { 0, 0, 11 },
		rate = 12,
		lasts = { 0.45, 0.7 },
		size = { 2.6, 1 },
		speed = { 9, 12 },
		spread = 5,
		to = "Back",
		shines = true,
		light = true,
	},
	-- The light around the star.
	{
		name = "Halo",
		picture = "Dot",
		color = "star",
		clear = 0.6,
		at = { 0, 0, -2.9 },
		rate = 3,
		lasts = { 1.3, 1.3 },
		size = { 11, 11 },
		speed = { 0, 0 },
		spread = 0,
		shines = true,
	},
	-- Sparks that are drawn into the nozzle with the streams.
	{
		name = "Sparks",
		picture = "Dot",
		color = "core",
		clear = 0.1,
		at = { 0, 0, -1.5 },
		rate = 9,
		lasts = { 0.7, 1.1 },
		size = { 0.5, 0.15 },
		speed = { 3, 4.5 },
		spread = 35,
		to = "Back",
		shines = true,
	},
} :: { ShowpieceKit.Air }
DyingStar.lamps = {
	-- It ends before the mech, or it burns a spot onto the wall that the part sits on.
	{ at = { 0, 0, -2.9 }, color = "star", reach = 7, bright = 3, beats = true },
	{ at = { 0, 0, 11 }, color = "flame", reach = 14, bright = 1.2, beats = true },
} :: { ShowpieceKit.Lamp }

return DyingStar
