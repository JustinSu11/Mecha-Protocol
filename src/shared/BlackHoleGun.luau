--!strict
-- How the black hole in the Forbidden railgun moves, and the colors of its effect. Justin approved the look on 2026-12-22 and asked
-- for "minimal movement" (docs/models/black-hole-gun.md): the light turns around the hole and runs into it, a broken ring of armor turns
-- once in two minutes, and the loose plates float a little. models/parts/ForbiddenRailgun.py builds the model.
local ShowpieceKit = require("./ShowpieceKit")

local BlackHoleGun = {}

BlackHoleGun.ID = "ForbiddenRailgun"

BlackHoleGun.COLORS = {
	hot = { 226, 212, 255 },
	warm = { 176, 138, 255 },
	core = { 123, 77, 255 },
	deep = { 78, 36, 214 },
}
BlackHoleGun.colors = ShowpieceKit.colors(BlackHoleGun.COLORS)

BlackHoleGun.SECONDS = 120
-- Where the hole is, how big it is, and how far its disc of light leans around x and z.
BlackHoleGun.HOLE = { 0, 0, 8.5 }
BlackHoleGun.RADIUS = 3
BlackHoleGun.LEAN = { 0.12, 0.3 }
-- The way straight up from the disc.
local UP = { -math.sin(0.3), math.cos(0.3) * math.cos(0.12), math.cos(0.3) * math.sin(0.12) }
-- How many pieces the ring of armor has, and how many plates hang on the barrel and on the tail.
BlackHoleGun.RING, BlackHoleGun.PLATES, BlackHoleGun.TAILS = 14, 14, 4
-- How far the loose pieces float out and back.
BlackHoleGun.RING_FLOATS, BlackHoleGun.PLATE_FLOATS = 0.16, 0.1

-- The front of a part is -Z.
local HOLE = BlackHoleGun.HOLE
BlackHoleGun.bones = {
	Disc = { at = HOLE },
	Flow = { at = { 0, 0, 0 } },
	Gimbal = { at = HOLE },
	Ring = { at = HOLE },
	Rubble = { at = HOLE },
} :: { [string]: ShowpieceKit.Bone }
-- The way each loose piece floats, how far, and how late it starts.
local floats: { [string]: { number } } = {}
for i = 1, BlackHoleGun.RING do
	local a = 2 * math.pi * (i - 1) / BlackHoleGun.RING
	BlackHoleGun.bones[`Ring{i}`] = { at = HOLE, on = "Ring" }
	floats[`Ring{i}`] = { 0, math.sin(a), -math.cos(a), BlackHoleGun.RING_FLOATS, i * 1.9 }
end
-- Four plates over the barrel and three beside it, then the same on the other side.
for i = 1, BlackHoleGun.PLATES do
	local side, k = if i <= 7 then 1 else -1, (i - 1) % 7
	local isOver = k < 4
	local far = if isOver then 3 + 0.03 * k else 2.9 + 0.1 * (k - 4)
	local front = if isOver then ({ 4.3, 10.6, 16, 20.8 })[k + 1] else ({ 5, 10.4, 15.2 })[k - 3]
	BlackHoleGun.bones[`Plate{i}`] =
		{ at = { if isOver then 0 else side * far, if isOver then side * far else 0, -front } }
	floats[`Plate{i}`] =
		{ if isOver then 0 else side, if isOver then side else 0, 0, BlackHoleGun.PLATE_FLOATS, -0.6 * k }
end
for i = 1, BlackHoleGun.TAILS do
	local a = math.pi * (i - 0.5) / 2
	BlackHoleGun.bones[`Tail{i}`] = { at = { 2.4 * math.cos(a), 2.4 * math.sin(a), 18.6 } }
	floats[`Tail{i}`] = { math.cos(a), math.sin(a), 0, BlackHoleGun.PLATE_FLOATS, i }
end

-- A turn that comes out even when everything starts over.
local function turns(now: number, count: number): number
	return 2 * math.pi * count * now / BlackHoleGun.SECONDS
end

function BlackHoleGun.glow(now: number): number
	return 0.95 + 0.05 * math.sin(turns(now, 17))
end

function BlackHoleGun.move(name: string, now: number): (number, number, number, number, number, number)
	if name == "Disc" or name == "Rubble" then
		-- A turn around its own leaning axis, as the turns around x, y and z that make it.
		local x, y, z = UP[1], UP[2], UP[3]
		local turn = -turns(now, if name == "Disc" then 7 else 1)
		local c, s = math.cos(turn), math.sin(turn)
		local turnX = math.atan2(x * s - y * z * (1 - c), c + z * z * (1 - c))
		local turnY = math.asin(math.clamp(y * s + x * z * (1 - c), -1, 1))
		local turnZ = math.atan2(z * s - x * y * (1 - c), c + x * x * (1 - c))
		return 0, 0, 0, turnX, turnY, turnZ
	elseif name == "Flow" then
		-- The light in the barrel winds around the axis, so turning it makes it run into the hole.
		return 0, 0, 0, 0, 0, -turns(now, 17)
	elseif name == "Gimbal" then
		return 0, 0, 0, -turns(now, 1), 0, 0
	elseif name == "Ring" then
		return 0, 0, 0, turns(now, 1), 0, 0
	end
	local way = floats[name]
	local out = way[4] * math.sin(turns(now, if way[4] == BlackHoleGun.RING_FLOATS then 15 else 17) + way[5])
	return way[1] * out, way[2] * out, way[3] * out, 0, 0, 0
end

local function ring(
	color: string,
	radius: number,
	wide: number,
	streaks: number,
	turning: number,
	bright: number,
	clear: number,
	isFlat: boolean,
	isLight: boolean?
): ShowpieceKit.Ring
	return {
		at = HOLE,
		lean = BlackHoleGun.LEAN,
		color = color,
		radius = radius,
		wide = wide,
		streaks = streaks,
		turns = turning,
		bright = bright,
		clear = clear,
		flat = isFlat,
		light = isLight,
	}
end
-- Light bent around the hole, which faces the player, and then a flat disc of soft bands. Faster and hotter toward the hole. The
-- outer bands have no edge, so they may reach into the mech.
BlackHoleGun.rings = {
	ring("hot", 3.7, 2.4, 4, -0.16, 1.5, 0.1, false, true),
	ring("core", 5.8, 4.8, 6, -0.09, 2.2, 0.24, true, true),
	ring("hot", 4.4, 2.6, 3, -0.14, 1.5, 0.1, true),
	ring("warm", 5.6, 2.2, 4, -0.11, 1.3, 0.2, true),
	ring("warm", 6.8, 1.6, 3, -0.085, 1.2, 0.2, true),
	ring("core", 7.6, 3.6, 5, -0.07, 2.4, 0.05, true),
	ring("core", 9.2, 2.4, 3, -0.055, 1.2, 0.2, true),
	ring("deep", 10, 3.4, 4, -0.045, 2, 0.24, true),
}
-- Thin light straight up and down from the disc, and the soft light in the barrel, which runs into the hole.
local function jet(way: number): ShowpieceKit.Line
	local function at(far: number): { number }
		return { HOLE[1] + way * far * UP[1], HOLE[2] + way * far * UP[2], HOLE[3] + way * far * UP[3] }
	end
	return {
		from = at(BlackHoleGun.RADIUS * 0.95),
		to = at(BlackHoleGun.RADIUS + 13),
		color = "warm",
		wide = 0.5,
		bright = 1.4,
		clear = { 0.1, 1 },
		streaks = 1,
		speed = 0,
	}
end
BlackHoleGun.lines = {
	jet(1),
	jet(-1),
	{
		from = { 0, 0, -23.5 },
		to = { 0, 0, 1.6 },
		color = "warm",
		wide = 0.9,
		bright = 1.2,
		clear = { 0.7, 0.5 },
		streaks = 4,
		speed = 5,
	},
} :: { ShowpieceKit.Line }
-- The rocks that drift around the hole, in the plane of its light.
BlackHoleGun.props = {
	{ model = "HoleRubble", at = HOLE, lean = { BlackHoleGun.LEAN[1], 0, BlackHoleGun.LEAN[2] }, on = "Rubble" },
} :: { ShowpieceKit.Prop }
BlackHoleGun.air = {
	-- The glow around the hole. Each fades in while another fades out, so it stays the same.
	{
		name = "Halo",
		picture = "Dot",
		color = "core",
		clear = 0.6,
		at = HOLE,
		rate = 2,
		lasts = { 1, 1 },
		size = { 15, 15 },
		speed = { 0, 0 },
		spread = 0,
		shines = true,
		covers = true,
		light = true,
	},
	{
		name = "Dust",
		picture = "Dot",
		color = "warm",
		clear = 0.1,
		at = HOLE,
		falls = 12,
		rate = 8,
		lasts = { 3, 4 },
		size = { 0.8, 0.25 },
		speed = { 2, 2.6 },
		spread = 0,
		shines = true,
	},
} :: { ShowpieceKit.Air }
BlackHoleGun.lamps = {
	{ at = { 0, 5, 8.5 }, color = "core", reach = 8, bright = 3, beats = true },
} :: { ShowpieceKit.Lamp }

return BlackHoleGun
