--!strict
-- How the round mirror on the second Forbidden shield moves, and the colors of its effect. Justin approved the look on 2026-12-22: its
-- shards stay in place and only float, and it breaks apart when the shield goes down (docs/models/other-mirror.md).
-- models/parts/ForbiddenShield2.py builds the model. It comes out of the part along +Y, and the top of its picture is toward +Z.
local ShowpieceKit = require("./ShowpieceKit")

local OtherMirror = {}

OtherMirror.ID = "ForbiddenShield2"

OtherMirror.COLORS = {
	core = { 160, 240, 110 },
	smoke = { 44, 58, 44 },
	moon = { 206, 240, 214 },
	mote = { 200, 248, 170 },
}
OtherMirror.colors = ShowpieceKit.colors(OtherMirror.COLORS)

-- Everything starts over after this long.
OtherMirror.SECONDS = 60
-- The mirror is broken while the mech has none of this left in a fight.
OtherMirror.breaksWithout = "Shield"
-- Behind the moon on this channel wait the skies of the shards. It fades while the mirror breaks.
OtherMirror.fades = "Primary"

-- Where each shard and each piece of the wreath is in the whole mirror.
local SHARDS = {
	{ 4.229, -3.65, -0.336 },
	{ -3.211, -3.704, 2.935 },
	{ -1.406, -3.164, 2.744 },
	{ -3.34, -3.267, 0.44 },
	{ 3.383, -3.376, 1.346 },
	{ 1.01, -2.912, -1.972 },
	{ -0.655, -3.495, -3.862 },
	{ 0.047, -3.511, 3.952 },
	{ 1.462, -2.816, 0.993 },
	{ -0.617, -2.71, 0.873 },
	{ -1.2, -2.807, -1.234 },
	{ -3.417, -3.55, -2.148 },
	{ 2.982, -3.606, -2.89 },
	{ 1.832, -3.768, 4.078 },
	{ 1.877, -3.204, 2.587 },
	{ 2.423, -2.977, -0.477 },
	{ 3.474, -3.793, 2.89 },
	{ 0.463, -2.871, 1.982 },
	{ 0.56, -2.669, -0.197 },
}
local FRAMES = {
	{ -2.775, -4.44, 4.806 },
	{ -5.55, -4.44, 0.0 },
	{ -2.775, -4.44, -4.806 },
	{ 2.775, -4.44, -4.806 },
	{ 5.55, -4.44, 0.0 },
	{ 2.775, -4.44, 4.806 },
}
OtherMirror.bones = {} :: { [string]: ShowpieceKit.Bone }

local function random(i: number, k: number): number
	local x = math.sin(i * 127.1 + k * 311.7) * 43758.5453
	return x - math.floor(x)
end

-- A wave with a whole number of turns until everything starts over.
local function wave(now: number, seconds: number, ahead: number): number
	return math.sin(now * 2 * math.pi / seconds + ahead)
end

type Piece = {
	at: { number },
	ahead: number,
	moves: (number, number) -> (number, number, number, number, number, number),
}
local pieces: { [string]: Piece } = {}

-- How far around x, y and z a turn by `angle` around this line goes.
local function around(x: number, y: number, z: number, angle: number): (number, number, number)
	local long = math.sqrt(x * x + y * y + z * z)
	x, y, z = x / long, y / long, z / long
	local c, s = math.cos(angle), math.sin(angle)
	local k = 1 - c
	return math.atan2(x * s - y * z * k, c + z * z * k),
		math.asin(math.clamp(x * z * k + y * s, -1, 1)),
		math.atan2(z * s - x * y * k, c + x * x * k)
end

for i, at in SHARDS do
	local ahead, far = i * 2.4, 0.8 + 5 * random(i, 13)
	-- Broken, it hangs a little out of its place and turned away, and only floats there.
	local awayX, awayZ = at[1] * 0.12 + (random(i, 12) - 0.5) * 0.6, at[3] * 0.12 + (random(i, 15) - 0.5) * 0.6
	local lineX, lineY, lineZ = random(i, 16) - 0.5, random(i, 17) - 0.5, random(i, 18) - 0.5
	local turn = (random(i, 19) - 0.5) * 1.1
	pieces[`Shard{i}`] = {
		at = at,
		ahead = ahead,
		moves = function(now: number, down: number): (number, number, number, number, number, number)
			local x, y, z = 0, 0.1 * wave(now, 4, ahead), 0.05 * wave(now, 5, ahead)
			local turnX, turnY, turnZ = around(lineX, lineY, lineZ, turn * down)
			local still = 1 - down
			return x * still + awayX * down,
				y * still + (far + 0.2 * wave(now, 5, ahead)) * down,
				z * still + (awayZ + 0.12 * wave(now, 6, ahead)) * down,
				turnX + 0.025 * wave(now, 6, ahead),
				turnY,
				turnZ + 0.025 * wave(now, 5, ahead + 1.6)
		end,
	}
end
for i, at in FRAMES do
	local long = math.sqrt(at[1] ^ 2 + at[3] ^ 2)
	pieces[`Frame{i}`] = {
		at = at,
		ahead = i * 1.7,
		moves = function(now: number, down: number): (number, number, number, number, number, number)
			local out = 0.05 * wave(now, 5, i * 1.7) + 0.5 * down
			return at[1] / long * out, 0.25 * down, at[3] / long * out, 0, 0, 0
		end,
	}
end
for name, piece in pieces do
	OtherMirror.bones[name] = { at = piece.at }
end

function OtherMirror.move(name: string, now: number, down: number): (number, number, number, number, number, number)
	return pieces[name].moves(now, down)
end

function OtherMirror.glow(now: number, down: number): number
	return 0.86 + 0.14 * wave(now, 4, 0) + 0.2 * down
end

local air: { ShowpieceKit.Air } = {
	{
		name = "Motes",
		picture = "Dot",
		color = "mote",
		clear = 0.2,
		at = { 0, -4, 0 },
		rate = 10,
		lasts = { 1.8, 2.4 },
		size = { 0.5, 0.12 },
		speed = { 2, 3.4 },
		spread = 80,
		to = "Top",
		shines = true,
	},
}
-- Dark smoke that creeps out from under the wreath, all the way around. It starts at the edge, or the part would cover it.
for i = 1, 5 do
	local a = i * 2 * math.pi / 5
	table.insert(air, {
		name = "Smoke",
		picture = "Puff",
		color = "smoke",
		clear = 0.4,
		at = { 6.2 * math.cos(a), -5, 6.2 * math.sin(a) },
		rate = 2,
		lasts = { 2, 2.6 },
		size = { 2.4, 5 },
		speed = { 0.8, 1.6 },
		spread = 180,
	})
end
OtherMirror.air = air
OtherMirror.lamps = {
	-- Away from the mech, or it mirrors there as a bright spot.
	{ at = { 0, -4.8, 0 }, color = "core", reach = 11, bright = 1.2, beats = true, to = "Top" },
	-- Moonlight on the glass, so that it also shows underneath a mech.
	{ at = { 0, 6.8, 0 }, color = "moon", reach = 14, bright = 0.9 },
} :: { ShowpieceKit.Lamp }

return OtherMirror
