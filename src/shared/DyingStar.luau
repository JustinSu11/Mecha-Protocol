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

DyingStar.air = {
	-- A calm flame that always burns in the nozzle.
	{
		name = "Flame",
		picture = "Puff",
		color = "flame",
		clear = 0.3,
		at = { 0, 0, 7 },
		rate = 22,
		lasts = { 0.45, 0.7 },
		size = { 5, 1 },
		speed = { 11, 14 },
		spread = 5,
		to = "Back",
		shines = true,
		light = true,
	},
	{
		name = "Core",
		picture = "Dot",
		color = "core",
		clear = 0.2,
		at = { 0, 0, 7 },
		rate = 14,
		lasts = { 0.35, 0.5 },
		size = { 3.4, 1 },
		speed = { 9, 12 },
		spread = 2,
		to = "Back",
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
	{ at = { 0, 0, -2.9 }, color = "star", reach = 24, bright = 2.4, beats = true },
	{ at = { 0, 0, 11 }, color = "flame", reach = 14, bright = 1.2, beats = true },
} :: { ShowpieceKit.Lamp }

return DyingStar
