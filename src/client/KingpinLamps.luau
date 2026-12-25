--!strict
-- How the lamps of the Kingpin film rise and fall, by the name that KingpinLooks gives them. They follow the lamps of the
-- approved film. 1 is as bright as KingpinLooks says, `t` is the time in the shot.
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

-- When the stone on each finger lights up in the shot "lock", in seconds, and when the lid starts to leak light.
local STONES, LEAK = { 0.15, 0.6, 1.05, 1.5 }, 2.56
-- When the crate strikes the ground in the shot "wide", and when the gun fires in the last one.
local STRIKE, SHOT = 1.05, 1.6

-- The crate's fire turns from cold white to the color of the grade between these seconds of the fall. Justin wants it smooth.
local FIRE_TURNS = { 0.3, 1.75 }
local FIRE_COLD, FIRE_WARM = Color3.fromHex("DFE8FF"), Color3.fromHex("FFF6EE")

local CURVES: { [string]: (shot: string, t: number) -> number } = {
	-- The red light of the crate on the yard.
	red = function(shot, t)
		if shot == "wide" then
			local after = t - STRIKE
			if after < 0 then
				return 1.5 * (t / STRIKE) ^ 3
			end
			return mix(7.6, 2.1, 1 - (1 - clamp(after / 0.6)) ^ 1.6)
		elseif shot == "land" then
			return 1 + 1.5 * flash(0.2 + t * 0.87, 0, 0.5)
		end
		return 0.34 + 0.66 * rise(0.1, 0.3, t)
	end,
	gems = function(_, t)
		local all = 1.5 * rise(LEAK, LEAK + 0.14, t)
		for _, at in STONES do
			all += rise(at, at + 0.05, t) * (0.5 + 0.9 * flash(t, at, 0.45))
		end
		return all
	end,
	inside = function(_, t)
		return rise(0.14, 0.22, t) * (0.8 + 1.1 * flash(t, 0.15, 0.5))
	end,
	hole = function(_, t)
		return 2.4 * rise(0.8, 2, t) * (1 - 0.5 * rise(2.35, 3.15, t))
	end,
	blast = function(_, t)
		local after = t - SHOT
		if after < 0 then
			return 0
		end
		return ((1 - rise(0.45, 0.9, after)) * rise(0, 0.03, after) + math.exp(-after * 5)) / 1.78
	end,
	violet = function(_, t)
		return 0.27 + 0.68 * flash(t, SHOT, 0.9) + 0.16 * rise(0.5, 1.5, t) * (1 - rise(SHOT, SHOT + 0.2, t))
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

function KingpinLamps.strength(follows: string?, shot: string, t: number): number
	local curve = follows and CURVES[follows]
	return if curve then curve(shot, t) else 1
end

return KingpinLamps
