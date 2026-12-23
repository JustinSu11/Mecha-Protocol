--!strict
-- The effects of the wheels that were remade from the parts guide, in the format of `RemakeScenes`. The numbers are Claude's
-- choices, taken from the previews. Each of them rolls (`rolls`): the model turns, and the effect stays where it is, so that dust,
-- smoke and drips belong to the ground. The model of a wheel on the other side of a mech is turned around, so whatever goes over
-- the ground is the same forward as backward.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, still, wave, turns = SceneTools.scene, SceneTools.still, SceneTools.wave, SceneTools.turns
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs

-- Hot bits that jump up off a spot and fall back.
local function sparks(at: { number }, color: string, rate: number, speed: number, fall: number): ShowpieceKit.Air
	return {
		name = "Sparks",
		picture = "Dot",
		color = color,
		clear = 0,
		at = at,
		rate = rate,
		lasts = { 0.35, 0.65 },
		size = { 1.1, 0.3 },
		speed = { speed * 0.5, speed },
		spread = 70,
		pull = { 0, -fall, 0 },
		to = "Top",
		shines = true,
		covers = true,
	}
end

-- Drops that let go of a spot and fall.
local function drips(at: { number }, color: string, rate: number, lasts: number, size: number): ShowpieceKit.Air
	return {
		name = "Drips",
		picture = "Dot",
		color = color,
		clear = 0,
		at = at,
		rate = rate,
		lasts = { lasts, lasts },
		size = { size, size * 0.8 },
		speed = { 0.2, 0.6 },
		spread = 6,
		pull = { 0, -24, 0 },
		to = "Bottom",
		shines = true,
		covers = true,
	}
end

-- A quarter of a circle of light around the axle, from angle `a` on. It turns with the bone it is on.
local function arc(
	on: string,
	color: string,
	x: number,
	radius: number,
	a: number,
	wide: { number },
	clear: { number }
): ShowpieceKit.Band
	local function spot(angle: number): { number }
		return { x, math.sin(angle) * radius, math.cos(angle) * radius }
	end
	local b = a + math.pi / 2
	local reach = 0.55 * radius
	return {
		name = "Streak",
		color = color,
		from = spot(a),
		to = spot(b),
		out = { 0, math.cos(a) * reach, -math.sin(a) * reach },
		into = { 0, math.cos(b) * reach, -math.sin(b) * reach },
		wide = wide,
		clear = clear,
		dots = 1,
		runs = 0,
		bright = 1.4,
		shines = 0.6,
		on = on,
		light = true,
	}
end

-- A bone at the axle that goes around it `count` times before everything starts over.
local function around(count: number): SceneTools.Move
	return function(_, now)
		return 0, 0, 0, turns(now, count), 0, 0
	end
end

-- Junk, "Bald Tire": the brake drum glows through the spokes and smokes, and the bare cords strike sparks off the ground.
local junk = scene(
	"JunkWheel",
	{ hot = { 255, 214, 150 }, warm = { 255, 130, 40 }, smoke = { 120, 114, 108 }, dust = { 128, 108, 88 } },
	still,
	function(now)
		return 0.9 + 0.07 * wave(now, 31) + 0.05 * wave(now, 97, 1)
	end
)
junk.rolls = true
junk.air = {
	halo({ 1.6, 0, 0 }, "warm", 11, 0.7),
	sparks({ 3, -10.6, 4 }, "hot", 12, 14, 30),
	sparks({ 3, -10.6, -4 }, "hot", 12, 14, 30),
	puffs("Dust", { 2, -10, 6 }, "dust", 1.8, { 2.6, 7 }, 0.3, { 1.2, 2.4 }, 70, "Top"),
	puffs("Dust", { 2, -10, -6 }, "dust", 1.8, { 2.6, 7 }, 0.3, { 1.2, 2.4 }, 70, "Top"),
	puffs("Smoke", { 4.6, 4, 0 }, "smoke", 2.2, { 2, 6 }, 0.3, { 1.6, 2.6 }, 14, "Top"),
	motes({ 2, 1, 0 }, "warm", 2, { 1, 2.4 }, 70, "Top", { 0, 0.6, 0 }),
}
junk.lamps = { { at = { 6, -4, 0 }, color = "warm", reach = 14, bright = 3, beats = true } }

-- Street, "Racing Slick": white tire smoke boils off the road, and two streaks of blue light go around the rim.
local street = scene(
	"StreetWheel",
	{
		hot = { 255, 224, 170 },
		warm = { 255, 128, 36 },
		blue = { 70, 150, 255 },
		smoke = { 226, 230, 240 },
	},
	around(4),
	function(now)
		return 0.92 + 0.08 * wave(now, 19)
	end
)
street.rolls = true
street.bones = { Streaks = { at = { 0, 0, 0 } } }
street.air = {
	halo({ 1.6, 0, 0 }, "warm", 11, 0.72),
	puffs("Smoke", { 3, -9.6, 6 }, "smoke", 4.2, { 3.4, 8.5 }, 0.15, { 1.6, 3.4 }, 70, "Top", { 0, 1.2, 0 }),
	puffs("Smoke", { 3, -9.6, -6 }, "smoke", 4.2, { 3.4, 8.5 }, 0.15, { 1.6, 3.4 }, 70, "Top", { 0, 1.2, 0 }),
	sparks({ 2, -11, 4 }, "hot", 6, 9, 28),
	sparks({ 2, -11, -4 }, "hot", 6, 9, 28),
}
street.bands = {
	arc("Streaks", "blue", 4.4, 9.8, 0.4, { 0.9, 0.1 }, { 0.1, 0.9 }),
	arc("Streaks", "blue", 4.4, 9.8, 0.4 + math.pi, { 0.9, 0.1 }, { 0.1, 0.9 }),
}
street.lamps = { { at = { 6, -4, 0 }, color = "warm", reach = 14, bright = 2.5, beats = true } }

-- Riot, "Armored Wheel": the light bar swaps from red to blue and back, and washes the ground with each.
local riot = scene(
	"RiotWheel",
	{ red = { 255, 30, 30 }, blue = { 30, 90, 255 }, dust = { 118, 116, 132 }, glint = { 190, 210, 255 } },
	around(4),
	function(now)
		return 0.93 + 0.07 * wave(now, 61)
	end
)
riot.rolls = true
riot.bones = { Streaks = { at = { 0, 0, 0 } } }
-- Each color is on for a second.
local function redTurn(now: number): boolean
	return now % 2 < 1
end
local function blueTurn(now: number): boolean
	return not redTurn(now)
end
-- Both halves of the lenses are in one mesh each, the cells and the light bar. The tint leaves one color lit and the other dark.
riot.tint = function(now)
	return if redTurn(now) then { 1, 0.12, 0.08 } else { 0.1, 0.3, 1 }
end
local function flash(at: { number }, color: string, size: number, clear: number, isOut: (number) -> boolean)
	local light = halo(at, color, size, clear)
	light.rate, light.lasts, light.isOut = 5, { 0.6, 0.6 }, isOut
	return light
end
riot.air = {
	flash({ 4.8, 0, -2.7 }, "red", 6.5, 0.45, redTurn),
	flash({ 4.8, 0, 2.7 }, "blue", 6.5, 0.45, blueTurn),
	flash({ 3, -11, -5 }, "red", 8, 0.55, redTurn),
	flash({ 3, -11, 5 }, "blue", 8, 0.55, blueTurn),
	puffs("Dust", { 1, -10.4, 6 }, "dust", 1.4, { 2, 5.6 }, 0.62, { 1.2, 2.4 }, 70, "Top"),
	puffs("Dust", { 1, -10.4, -6 }, "dust", 1.4, { 2, 5.6 }, 0.62, { 1.2, 2.4 }, 70, "Top"),
	motes({ 3, 9.5, 0 }, "glint", 2, { 0.6, 1.6 }, 70, "Top"),
}
riot.bands = {
	arc("Streaks", "red", 4.3, 11.5, 0.2, { 0.6, 0.1 }, { 0.15, 0.9 }),
	arc("Streaks", "blue", 4.3, 11.5, 0.2 + math.pi, { 0.6, 0.1 }, { 0.15, 0.9 }),
}
riot.lamps = {
	{ at = { 6.5, 0, -3 }, color = "red", reach = 13, bright = 2.5, beats = true },
	{ at = { 6.5, 0, 3 }, color = "blue", reach = 13, bright = 2.5, beats = true },
}

-- Warlord, "War Chariot": the heart of red wax beats in the hub, and the wax drips off the wheel and pools under it.
local warlord = scene(
	"WarlordWheel",
	{ hot = { 255, 150, 90 }, warm = { 255, 40, 36 }, core = { 214, 6, 20 }, smoke = { 60, 26, 30 } },
	still,
	function(now)
		local beat = 0.5 + 0.5 * wave(now, 50)
		return 0.86 + 0.34 * beat * beat * beat
	end
)
warlord.rolls = true
warlord.air = {
	halo({ 3.9, 0, 0 }, "core", 9, 0.55),
	halo({ 3.9, 0, 0 }, "warm", 4, 0.65),
	-- From the tire, the hub and the points of the scythes, down to where the wax pools.
	drips({ 3.6, -9.6, 2.5 }, "warm", 7, 0.4, 1.7),
	drips({ 3.6, -9.6, -2.5 }, "warm", 7, 0.4, 1.7),
	drips({ 4.2, -2.6, 0 }, "warm", 4, 0.86, 1.8),
	drips({ 4.8, -6.5, 6.5 }, "warm", 3, 0.66, 1.5),
	drips({ 4.8, -6.5, -6.5 }, "warm", 3, 0.66, 1.5),
	halo({ 4, -11.4, 4 }, "core", 5, 0.3),
	halo({ 4, -11.4, -4 }, "core", 5, 0.3),
	motes({ 2, 0, 0 }, "warm", 4, { 2, 3.6 }, 180, "Top", { 0, 0.5, 0 }),
	puffs("Smoke", { -1, 9, 0 }, "smoke", 1.6, { 2, 5.4 }, 0.66, { 1.4, 2.4 }, 18, "Top"),
}
-- High and short, here and on the wheels below from grade 7 up: closer to the ground they painted a hard, round spot on it by day.
warlord.lamps = { { at = { 6, 1, 0 }, color = "core", reach = 11, bright = 2.5, beats = true } }

-- Colossus, "Millstone": the stone grinds. Black smoke rolls off its top, gobs of lava jump off the ground and drip off the hoop.
local colossus = scene(
	"ColossusWheel",
	{
		hot = { 255, 200, 90 },
		warm = { 255, 112, 26 },
		core = { 255, 70, 8 },
		smoke = { 34, 28, 30 },
		ash = { 92, 72, 64 },
	},
	still,
	function(now)
		return 0.92 + 0.08 * wave(now, 25) + 0.05 * wave(now, 67, 2)
	end
)
colossus.rolls = true
colossus.air = {
	halo({ 4.9, 0, 0 }, "core", 6.5, 0.66),
	halo({ 2, -11.2, 0 }, "warm", 9, 0.55),
	puffs("Smoke", { 1, 10.5, 0 }, "smoke", 4.8, { 4, 10 }, 0.05, { 2.2, 3.6 }, 16, "Top"),
	puffs("Ash", { 1, -10.4, 6 }, "ash", 0.5, { 2, 5.2 }, 0.6, { 1.4, 2.8 }, 70, "Top"),
	puffs("Ash", { 1, -10.4, -6 }, "ash", 0.5, { 2, 5.2 }, 0.6, { 1.4, 2.8 }, 70, "Top"),
	sparks({ 4, -10, 5 }, "warm", 9, 16, 28),
	sparks({ 4, -10, -5 }, "warm", 9, 16, 28),
	drips({ 3.8, -8.6, 2 }, "warm", 2.4, 0.5, 0.9),
	drips({ 3.8, -8.6, -2 }, "warm", 2.4, 0.5, 0.9),
	motes({ 0, 6, 0 }, "hot", 1.2, { 2.4, 5 }, 70, "Top", { 0, 0.6, 0 }),
}
-- the red root of the smoke
local root = puffs("Root", { 1, 10.2, -3 }, "warm", 3, { 3, 5.5 }, 0.55, { 0.7, 1.2 }, 14, "Top", { 0, 0.5, 0 })
root.lasts, root.shines = { 0.9, 1.1 }, true
table.insert(colossus.air, root)
colossus.lamps = { { at = { 6, 1, 0 }, color = "core", reach = 11, bright = 2.5, beats = true } }

-- Cataclysm, "Ruin Roller": flame blades and arms of light wind around the broken hub, fire stands between the blocks, and the two
-- halves of the burst rim come and go a little, against each other.
local cataclysm = scene(
	"CataclysmWheel",
	{ hot = { 255, 214, 140 }, warm = { 255, 170, 40 }, core = { 255, 40, 104 }, smoke = { 70, 24, 46 } },
	function(name, now)
		if name == "LawA" then
			return 0, 0, 0, -turns(now, 4), 0, 0
		elseif name == "Whirl" then
			return 0, 0, 0, -turns(now, 3), 0, 0
		end
		local way = if name == "HaloA" then 1 else -1
		return 0.3 * way * wave(now, 21), 0, 0, 0.035 * way * wave(now, 23, 1), 0, 0
	end,
	function(now)
		return 0.92 + 0.12 * wave(now, 29) + 0.05 * wave(now, 83, 1)
	end
)
cataclysm.rolls = true
cataclysm.bones = {
	LawA = { at = { 0, 0, 0 } },
	HaloA = { at = { 0, 0, 0 } },
	HaloB = { at = { 0, 0, 0 } },
	Whirl = { at = { 0, 0, 0 } },
}
cataclysm.meshes = {
	["Body_Glow.LawA"] = "LawA",
	["Body_Primary.HaloA"] = "HaloA",
	["Body_Primary.HaloB"] = "HaloB",
}
local function lick(at: { number }, color: string): ShowpieceKit.Air
	local made = puffs("Fire", at, color, 2.4, { 3.6, 1.2 }, 0.45, { 1.4, 2.6 }, 20, "Top")
	made.lasts, made.shines, made.covers, made.light = { 0.9, 1.4 }, true, true, true
	return made
end
cataclysm.air = {
	halo({ 3.2, 0, 0 }, "warm", 4.6, 0.55),
	halo({ 1.4, 0, 0 }, "core", 15, 0.74),
	lick({ 1, 9, 0 }, "core"),
	lick({ 1, 3.5, 8.2 }, "core"),
	lick({ 1, 3.5, -8.2 }, "core"),
	lick({ 1, -5.5, 7.2 }, "warm"),
	lick({ 1, -5.5, -7.2 }, "warm"),
	halo({ 1, -11.3, 0 }, "core", 8, 0.55),
	motes({ 1.5, 0, 0 }, "hot", 3, { 2.6, 4.4 }, 180, "Top"),
}
local whirl: { ShowpieceKit.Band } = {}
cataclysm.bands = whirl
for i = 1, 5 do
	local a = 2 * math.pi * i / 5
	local function spot(angle: number, radius: number): { number }
		return { 1.5, math.sin(angle) * radius, math.cos(angle) * radius }
	end
	local b = a + 1.9
	table.insert(whirl, {
		name = "Arm",
		color = if i % 2 == 0 then "warm" else "core",
		from = spot(a, 2.8),
		to = spot(b, 11.2),
		out = { 0, math.sin(a) * 4.5, math.cos(a) * 4.5 },
		into = { 0, math.cos(b) * 6.5, -math.sin(b) * 6.5 },
		wide = { 0.7, 2.2 },
		clear = { 0.1, 0.75 },
		dots = 1,
		runs = 0,
		bright = 1.5,
		shines = 0.5,
		on = "Whirl",
		light = true,
	})
end
cataclysm.lamps = { { at = { 6, 1, 0 }, color = "core", reach = 11, bright = 2.5, beats = true } }

-- Military, "Snow Chains": the sun gear turns over a green-lit gear case, oil drops off the low gears and the chains throw snow.
local military = scene(
	"MilitaryWheel",
	{
		hot = { 224, 255, 200 },
		warm = { 70, 236, 104 },
		oil = { 130, 224, 50 },
		snow = { 232, 244, 255 },
		dust = { 158, 152, 140 },
	},
	around(4),
	function(now)
		return 0.92 + 0.1 * wave(now, 29)
	end
)
military.rolls = true
military.bones = { HaloA = { at = { 0, 0, 0 } } }
military.meshes = { ["Body_Detail.HaloA"] = "HaloA" }
military.air = {
	halo({ 4.7, 0, 0 }, "warm", 9, 0.76),
	drips({ 3.9, -4.8, 1.2 }, "oil", 2.5, 0.7, 0.7),
	drips({ 3.9, -4.8, -1.2 }, "oil", 2.5, 0.7, 0.7),
	sparks({ 2, -11.2, 5 }, "snow", 9, 11, 26),
	sparks({ 2, -11.2, -5 }, "snow", 9, 11, 26),
	puffs("Dust", { 1, -10.4, 7 }, "dust", 2, { 2.4, 6.5 }, 0.5, { 1.2, 2.4 }, 70, "Top"),
	puffs("Dust", { 1, -10.4, -7 }, "dust", 2, { 2.4, 6.5 }, 0.5, { 1.2, 2.4 }, 70, "Top"),
}
military.lamps = { { at = { 6, -3, 0 }, color = "warm", reach = 14, bright = 2.5, beats = true } }

-- Siege, "Juggernaut Wheel": cold light in the cylinder, and steam from the whistle, the dome and, in turn, the two drain cocks.
local siege = scene(
	"SiegeWheel",
	{
		hot = { 190, 240, 255 },
		warm = { 80, 196, 255 },
		steam = { 232, 234, 240 },
		lamp = { 255, 168, 60 },
		dust = { 132, 108, 84 },
	},
	still,
	function(now)
		return 0.92 + 0.14 * wave(now, 30)
	end
)
siege.rolls = true
local function stroke(sign: number, at: { number }): ShowpieceKit.Air
	local made = puffs("Drain", at, "steam", 4, { 1.2, 4 }, 0.4, { 1.8, 3 }, 16, "Bottom", { 0, 1.6, 0 })
	made.lasts = { 0.9, 1.3 }
	made.isOut = function(now)
		return sign * wave(now, 30) > 0.2
	end
	return made
end
siege.air = {
	halo({ 5, 0, -6.4 }, "warm", 5.5, 0.66),
	halo({ -5.2, 6.3, -3.5 }, "lamp", 3.2, 0.5),
	puffs("Whistle", { 3.1, 3.5, 5.3 }, "steam", 2.6, { 1, 4 }, 0.45, { 1.8, 2.8 }, 14, "Top", { 0, 0.4, 0.7 }),
	puffs("Dome", { 3.1, 0.4, 9.3 }, "steam", 1.6, { 1, 3.4 }, 0.55, { 1.2, 2 }, 16, "Top", { 0, 0.3, 0.7 }),
	stroke(1, { 3.1, -2.7, -4.4 }),
	stroke(-1, { 3.1, -2.7, -8.7 }),
	puffs("Dust", { 1, -10.4, 7 }, "dust", 1.8, { 2.4, 6 }, 0.55, { 1.2, 2.4 }, 70, "Top"),
	puffs("Dust", { 1, -10.4, -7 }, "dust", 1.8, { 2.4, 6 }, 0.55, { 1.2, 2.4 }, 70, "Top"),
	sparks({ 2, -11.2, 3 }, "lamp", 4, 10, 28),
	sparks({ 2, -11.2, -3 }, "lamp", 4, 10, 28),
}
siege.lamps = { { at = { 6.5, 0, -6.4 }, color = "warm", reach = 14, bright = 2.5, beats = true } }

-- Salvage, "Patched Tire": the hub dynamo's colored light walks around the ring of bulbs and swells and dims.
local salvage = scene(
	"SalvageWheel",
	{
		warm = { 255, 170, 60 },
		red = { 255, 50, 34 },
		amber = { 255, 170, 10 },
		green = { 40, 230, 100 },
		blue = { 50, 140, 255 },
		pink = { 255, 50, 180 },
		dust = { 138, 120, 94 },
	},
	around(4),
	function(now)
		return 0.9 + 0.22 * wave(now, 46)
	end
)
salvage.rolls = true
salvage.bones = { Streaks = { at = { 0, 0, 0 } } }
salvage.air = {
	halo({ 4.6, 0, 0 }, "warm", 4.4, 0.62),
	puffs("Dust", { 1, -10.4, 6 }, "dust", 1.4, { 2, 5.4 }, 0.6, { 1.2, 2.4 }, 70, "Top"),
	puffs("Dust", { 1, -10.4, -6 }, "dust", 1.4, { 2, 5.4 }, 0.6, { 1.2, 2.4 }, 70, "Top"),
	sparks({ -4.2, 5.4, 5.5 }, "amber", 5, 6, 26),
}
for i, color in { "red", "amber", "green", "blue", "pink" } do
	local a = 2 * math.pi * i / 5
	table.insert(salvage.air, halo({ 4.2, math.sin(a) * 5.3, math.cos(a) * 5.3 }, color, 3.4, 0.66, "Streaks"))
end
salvage.lamps = { { at = { 6, -2, 0 }, color = "warm", reach = 13, bright = 2.5, beats = true } }

-- Extinction, "Comet Wheel": the comet burns in the hub, streaks of its tail run around the rim and throw off fire and embers.
local extinction = scene(
	"ExtinctionWheel",
	{ hot = { 255, 236, 200 }, warm = { 255, 136, 30 }, core = { 255, 60, 12 }, ion = { 60, 150, 255 } },
	around(4),
	function(now)
		return 0.94 + 0.14 * wave(now, 38) + 0.05 * wave(now, 91, 1)
	end
)
extinction.rolls = true
extinction.bones = { Streaks = { at = { 0, 0, 0 } } }
-- Flames that stand up off the tail and shrink away.
local function flame(at: { number }): ShowpieceKit.Air
	local made = puffs("Fire", at, "core", 2.6, { 3.4, 0.8 }, 0.45, { 2, 3.6 }, 24, "Top")
	made.lasts, made.shines, made.covers, made.light = { 0.8, 1.2 }, true, true, true
	return made
end
extinction.air = {
	halo({ 4.9, 0, 0 }, "warm", 6, 0.6),
	halo({ 2, 0, 0 }, "core", 15, 0.76),
	flame({ 0, 10.6, 0 }),
	flame({ 0, 5.6, 9 }),
	flame({ 0, 5.6, -9 }),
	sparks({ 1, -10.8, 4 }, "warm", 7, 13, 28),
	sparks({ 1, -10.8, -4 }, "warm", 7, 13, 28),
	motes({ 3, 0, 0 }, "hot", 1.6, { 2.4, 4.4 }, 180, "Top"),
}
extinction.bands = {}
for i = 0, 2 do
	local a = 2 * math.pi * i / 3
	table.insert(
		extinction.bands :: { ShowpieceKit.Band },
		arc("Streaks", "warm", 4.1, 10, a, { 0.9, 0.1 }, { 0.15, 0.9 })
	)
	table.insert(
		extinction.bands :: { ShowpieceKit.Band },
		arc("Streaks", "ion", 4.9, 5.6, a + 1, { 0.8, 0.2 }, { 0.3, 0.9 })
	)
end
extinction.lamps = { { at = { 6, 1, 0 }, color = "warm", reach = 11, bright = 2.5, beats = true } }

-- Forbidden, "Wheel of Endings": the two hands jump one tick every second, and the red heart and its light beat with them.
local function tick(now: number): number
	return math.exp(-4 * (now % 1))
end
local endings = scene(
	"ForbiddenWheel",
	{ hot = { 255, 190, 170 }, core = { 255, 40, 56 }, deep = { 170, 8, 30 } },
	function(_, now)
		return 0, 0, 0, -2 * math.pi / 120 * (math.floor(now) + math.min(1, (now % 1) / 0.14)), 0, 0
	end,
	function(now)
		return 0.8 + 0.2 * tick(now)
	end
)
endings.rolls = true
endings.bones = { HaloA = { at = { 0, 0, 0 } } }
endings.meshes = { ["Body_Accent.HaloA"] = "HaloA" }
endings.air = {
	halo({ 3.2, 0, 0 }, "core", 4.2, 0.72),
	halo({ 1, 0, 0 }, "deep", 17, 0.86),
	halo({ 4.2, 5.3, 1.1 }, "core", 2, 0.45, "HaloA"),
	motes({ 1.5, 0, 0 }, "core", 1.4, { 1.6, 3 }, 180, "Top", { 0, 0.5, 0 }),
}
endings.lamps = { { at = { 6, 1, 0 }, color = "core", reach = 11, bright = 2.5, beats = true } }

return { junk, street, riot, warlord, colossus, cataclysm, military, siege, salvage, extinction, endings }
