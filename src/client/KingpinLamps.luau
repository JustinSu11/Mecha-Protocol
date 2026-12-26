--!strict
-- How the lamps of the Kingpin film rise and fall, by the name that KingpinLooks gives them. They follow the lamps of the
-- approved film. 1 is as bright as KingpinLooks says.
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))

local KingpinLamps = {}

local clamp, mix = FilmKit.clamp, FilmKit.mix

-- From 0 at `from` to 1 at `to`.
local function rise(from: number, to: number, t: number): number
	return FilmKit.ease((t - from) / (to - from))
end

-- Jumps to 1 at `at` and is gone `long` later.
local function flash(t: number, at: number, long: number): number
	return if t < at then 0 else math.max(0, 1 - (t - at) / long) ^ 2
end

-- When the crate strikes the ground, when the stone on each finger lights up, when the lid starts to leak light, when it opens,
-- when the hole starts to rise and when the gun fires, in seconds of the film.
local STRIKE = 7.5
local STONES, LEAK = { 9.8, 10.25, 10.7, 11.15 }, 12.21
local OPEN, RISE, SHOW, SHOT = 12.75, 14.05, 22.45, 24.05

-- The crate's fire turns from cold white to the color of the grade between these seconds of the fall. Justin wants it smooth.
local FIRE_TURNS = { 0.5, 1.95 }
local FIRE_COLD, FIRE_WARM = Color3.fromHex("DFE8FF"), Color3.fromHex("FFF6EE")

-- The giant letters light up one after the other: when the first one starts, how much later each next one, and how long one takes.
-- They did it with a flicker in the film, which looked like a fault.
local LETTERS = { first = 0.5, next = 0.1, takes = 0.22 }

-- The red light of the crate on the yard after the strike: the second, and how bright it is then. It glides in between.
local RED = {
	{ 7.5, 7.6 },
	{ 8.1, 2.2 },
	{ 8.8, 1 },
	{ 9.65, 0.76 },
	{ 12.84, 0.76 },
	{ 13.06, 2.2 },
	{ 14.4, 2.2 },
	{ 15.4, 0 },
}

-- All by the second of the film, so that a light goes on through the moment where two shots meet.
local CURVES: { [string]: (at: number) -> number } = {
	red = function(at)
		if at < STRIKE then
			return 1.5 * clamp((at - STRIKE + 1.05) / 1.05) ^ 3
		end
		for i = 2, #RED do
			local from, to = RED[i - 1], RED[i]
			if at < to[1] then
				return mix(from[2], to[2], rise(from[1], to[1], at))
			end
		end
		return 0
	end,
	-- The floodlights on the ground, until the hole takes their light.
	floods = function(at)
		return 1 - 0.85 * rise(RISE + 0.9, RISE + 2.6, at)
	end,
	gems = function(at)
		local all = 0.7 * rise(LEAK, LEAK + 0.3, at)
		for _, stone in STONES do
			all += rise(stone + 0.1, stone + 0.45, at) * (0.5 + 0.9 * flash(at, stone, 1.2))
		end
		return all
	end,
	inside = function(at)
		return rise(OPEN + 0.14, OPEN + 0.27, at) * (0.8 + 1.1 * flash(at, OPEN + 0.15, 0.5))
	end,
	hole = function(at)
		return 2.4 * rise(RISE + 0.8, RISE + 2, at) * (1 - 0.5 * rise(RISE + 2.35, RISE + 3.15, at))
	end,
	-- In front of the letters. Roblox only draws a lamp from some way on, so these would switch on while the camera comes closer.
	ground = function(at)
		return rise(SHOW + 0.35, SHOW + 0.75, at)
	end,
	blast = function(at)
		local after = at - SHOT
		if after < 0 then
			return 0
		end
		return ((1 - rise(0.45, 0.9, after)) * rise(0, 0.03, after) + math.exp(-after * 5)) / 1.78
	end,
	violet = function(at)
		return 0.27
			+ 0.68 * flash(at, SHOT, 0.9)
			+ 0.16 * rise(SHOW + 0.5, SHOW + 1.5, at) * (1 - rise(SHOT, SHOT + 0.2, at))
	end,
}

-- How far the fire has turned, `t` seconds into the fall: 0 is white, 1 is the grade's color.
function KingpinLamps.fireTurned(t: number): number
	return clamp((t - FIRE_TURNS[1]) / (FIRE_TURNS[2] - FIRE_TURNS[1]))
end

-- The color of the fire on the way. It goes over white heat, so it never passes through the color of another grade.
function KingpinLamps.fireColor(turned: number, own: Color3): Color3
	return FIRE_COLD:Lerp(FIRE_WARM, turned):Lerp(FIRE_WARM:Lerp(own, turned), turned)
end

-- How bright this letter is, `t` seconds after KingpinShots.LETTERS: from off (0) to on (1).
function KingpinLamps.letter(number: number, t: number): number
	local from = LETTERS.first + (number - 1) * LETTERS.next
	return rise(from, from + LETTERS.takes, t)
end

-- `at` is the second of the film.
function KingpinLamps.strength(follows: string?, at: number): number
	local curve = follows and CURVES[follows]
	return if curve then curve(at) else 1
end

return KingpinLamps
