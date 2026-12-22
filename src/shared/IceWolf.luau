--!strict
-- How the ice wolf on the second Forbidden blink moves, and the colors of its effect. Justin approved the look on 2026-12-22 and
-- asked for "minimal movement", so it only breathes and looks around (docs/references/ice-wolf).
-- `src/client/ShowpiecePlayer.luau` plays this, and models/parts/ForbiddenBlink2.py builds the model. Everything is in studs from the
-- middle of the part, in seconds and in radians. It comes out of the part along +Y, and the top of its head is toward +Z.
local ShowpieceKit = require("./ShowpieceKit")

local IceWolf = {}

IceWolf.ID = "ForbiddenBlink2"

-- Every color of the effect. The ice has its own in the model, where players can paint it.
IceWolf.COLORS = {
	-- The core that glows through the cracks, and the eyes.
	core = { 255, 10, 90 },
	-- Cold air that sinks from the ring, and the wolf's breath.
	air = { 205, 232, 255 },
	snow = { 150, 212, 255 },
	-- The light behind the wolf, from the other side of the ring.
	gate = { 143, 208, 255 },
}

-- The colors of the effect on a part whose owner picked this palette number for its effects, or the usual ones.
IceWolf.colors = ShowpieceKit.colors(IceWolf.COLORS)

-- Everything starts over after this long, with three breaths in it.
IceWolf.SECONDS = 8
IceWolf.BREATHS = 3

-- Where each bone is, and which one carries it. The same places are in models/parts/ForbiddenBlink2.py.
IceWolf.bones = {
	Body = { at = { 0, -4.6, 0 } },
	Neck = { at = { 0, -2.4, 0 }, on = "Body" },
	Head = { at = { 0, 1, 1.6 }, on = "Neck" },
	Jaw = { at = { 0, 1.1, 0.8 }, on = "Head" },
	-- The blizzard in the ring, and the small ice that floats next to the wolf.
	Gate = { at = { 0, -4.6, 0 } },
	DriftA = { at = { 0, -0.03, 0 } },
	DriftB = { at = { 0, -0.03, 0 } },
} :: { [string]: ShowpieceKit.Bone }

local function wave(now: number, turns: number, ahead: number): number
	return math.sin(now / IceWolf.SECONDS * turns * 2 * math.pi + ahead)
end

-- How full of air it is, from -1 to 1.
function IceWolf.breath(now: number): number
	return wave(now, IceWolf.BREATHS, 0)
end

-- Whether it breathes out now, so that the cold shows.
function IceWolf.isOut(now: number): boolean
	return IceWolf.breath(now) < -0.35
end

-- How brightly the core glows, around 1. It also ticks once a second, like everything in its set, Zero Hour (Claude's choice).
function IceWolf.glow(now: number): number
	return 0.82 + 0.14 * IceWolf.breath(now) + 0.16 * math.exp(-(now % 1) * 4)
end

-- How far a bone moves along x, y and z, and how far it turns around them, seen from the bone that carries it.
function IceWolf.move(name: string, now: number): (number, number, number, number, number, number)
	local breath, look = IceWolf.breath(now), 0.3 * wave(now, 1, -0.5)
	if name == "Body" then
		return 0, 0.07 * breath, 0, -0.012 * breath, 0, 0
	elseif name == "Neck" then
		return 0, 0, 0, -0.025 * breath, 0, 0.4 * look
	elseif name == "Head" then
		return 0, 0, 0, -0.04 * wave(now, 2, 0), 0.1 * wave(now, 2, 1), 0.75 * look
	elseif name == "Jaw" then
		return 0, 0, 0, -0.16 - 0.04 * breath, 0, 0
	elseif name == "Gate" then
		return 0, 0, 0, 0, now / IceWolf.SECONDS * 2 * math.pi, 0
	elseif name == "DriftA" or name == "DriftB" then
		-- The shards stay where they are and only float. Justin asked for no swirling on 2026-12-22.
		local side = if name == "DriftA" then 1 else -1
		return 0, 0.16 * side * wave(now, 2, 0), 0, 0, 0.012 * side * wave(now, 1, 1), 0
	end
	return 0, 0, 0, 0, 0, 0
end

IceWolf.air = {
	-- Its breath, from between its teeth. A light one still breathes.
	{
		name = "Breath",
		picture = "Puff",
		color = "air",
		clear = 0.55,
		at = { 0, 4.6, 0.6 },
		on = "Jaw",
		rate = 16,
		lasts = { 0.6, 0.9 },
		size = { 0.35, 1.5 },
		speed = { 2.4, 3 },
		spread = 12,
		to = "Top",
		drag = 1.5,
		isOut = IceWolf.isOut,
		light = true,
	},
} :: { ShowpieceKit.Air }
-- Cold air that sinks over the edge of the ring, and snow that blows past the wolf. Both start in four places around it: in Studio,
-- the ice hid all that came out of the middle.
for i = 1, 4 do
	local a = (i - 0.5) * math.pi / 2
	table.insert(IceWolf.air, {
		name = "Cold",
		picture = "Puff",
		color = "air",
		clear = 0.7,
		at = { 6.4 * math.cos(a), -4.4, 6.4 * math.sin(a) },
		rate = 2,
		lasts = { 2.2, 3 },
		size = { 1.6, 4 },
		speed = { 0.4, 1 },
		spread = 180,
		pull = { 0, -0.7, 0 },
	})
	table.insert(IceWolf.air, {
		name = "Snow",
		picture = "Dot",
		color = "snow",
		clear = 0,
		at = { 4.2 * math.sin(a), -1.5, 4.2 * math.cos(a) },
		rate = 5,
		lasts = { 2, 3 },
		size = { 0.4, 0.3 },
		speed = { 1.5, 2.6 },
		spread = 35,
		to = "Top",
		pull = { 0, -0.6, 0 },
	})
end

IceWolf.lamps = {
	-- In its chest, and too short to turn the blizzard pink.
	{ at = { 0, -2, 0 }, color = "core", reach = 5, bright = 0.7, beats = true },
	-- Only onto the wolf. In Studio, one that shone all around mirrored as a white spot on the mech.
	{ at = { 0, -4.4, 0 }, color = "gate", reach = 14, bright = 0.9, to = "Top" },
} :: { ShowpieceKit.Lamp }

return IceWolf
