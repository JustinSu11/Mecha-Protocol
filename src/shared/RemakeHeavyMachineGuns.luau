--!strict
-- The effects of the machine guns from Warlord up that were remade from the parts guide, in the format of `RemakeScenes`. The numbers are Claude's choices,
-- taken from the approved previews.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave, turns = SceneTools.scene, SceneTools.wave, SceneTools.turns
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs

-- Everything here hangs on the middle of a gun and turns around its barrels, which point along -Z.
local function around(count: number): SceneTools.Move
	return function(_, now)
		return 0, 0, 0, 0, 0, turns(now, count)
	end
end

local function cloud(
	name: string,
	at: { number },
	color: string,
	rate: number,
	lasts: { number },
	size: { number },
	clear: number
): ShowpieceKit.Air
	return {
		name = name,
		picture = "Puff",
		color = color,
		clear = clear,
		at = at,
		rate = rate,
		lasts = lasts,
		size = size,
		speed = { 0.1, 0.5 },
		spread = 180,
		shines = true,
		covers = true,
		light = true,
	}
end

-- A piece of a spiral around the barrels, from the angle `a` on for `sweep` radians, and from `z` to `z + long`.
local function spiral(
	name: string,
	color: string,
	radius: { number },
	a: number,
	sweep: number,
	z: number,
	long: number
): ShowpieceKit.Band
	local pull = 4 / 3 * math.tan(sweep / 4)
	local b = a + sweep
	local r, q = radius[1], radius[2]
	return {
		name = name,
		color = color,
		from = { r * math.cos(a), r * math.sin(a), z },
		to = { q * math.cos(b), q * math.sin(b), z + long },
		out = { -r * pull * math.sin(a), r * pull * math.cos(a), long / 3 },
		into = { -q * pull * math.sin(b), q * pull * math.cos(b), long / 3 },
		wide = { 0.2, 0.2 },
		clear = { 0.2, 0.2 },
		dots = 2,
		runs = 0.4,
		bright = 1.4,
		shines = 0.5,
	}
end

-- War Drum: a roller pump pushes red coolant out of three tanks to the barrels. The light in the tanks beats like a heart: a strong
-- beat, a weak one, and a pause.
local drum = scene(
	"WarlordMachineGun",
	{ hot = { 255, 96, 80 }, core = { 255, 22, 30 }, mist = { 120, 10, 18 } },
	function(_, now)
		return 0, 0, 0, -turns(now, 4), 0, 0
	end,
	function(now)
		local at = now * 0.8 % 1
		return 0.72 + 0.6 * math.exp(-((at - 0.14) ^ 2) / 0.005) + 0.35 * math.exp(-((at - 0.38) ^ 2) / 0.007)
	end
)
drum.bones = { HaloA = { at = { 0, 0, 1.45 } } }
drum.meshes = { ["Body_Detail.HaloA"] = "HaloA" }
drum.air = {
	halo({ 4.2, 0.4, 8.5 }, "core", 5.5, 0.8),
	halo({ 4.4, 0, 1.45 }, "core", 5, 0.84),
	halo({ 2.9, 0, -2.1 }, "core", 4.2, 0.65),
	halo({ -2.9, 0, -2.1 }, "core", 4.2, 0.65),
	puffs("Mist", { 2.6, 0, -2.1 }, "mist", 1.6, { 0.9, 2.8 }, 0.6, { 0.5, 1 }, 60, "Top"),
}
drum.lamps = { { at = { 5.4, 0, 7 }, color = "core", reach = 11, bright = 1.8, beats = true } }

-- Thunderhead: a storm cloud fills the drum, and thin forked bolts flash in it while the barrels turn through.
local storm = scene(
	"ColossusMachineGun",
	{
		hot = { 232, 242, 255 },
		pale = { 196, 218, 255 },
		core = { 100, 150, 240 },
		deep = { 62, 100, 205 },
		night = { 34, 48, 104 },
	},
	around(4),
	-- The lightning in the model flickers: it jumps between bright and dim.
	function(now)
		local step = math.floor(now * 10)
		local dice = (step * 37 + math.floor(step / 7) * 11) % 17
		return if dice < 3 then 1.35 elseif dice < 7 then 1 else 0.68
	end
)
storm.bones = { HaloA = { at = { 0, 0, 0 } } }
storm.meshes = { ["Body_Detail.HaloA"] = "HaloA" }
storm.air = {
	cloud("Thunder", { 0.4, 0, -1.8 }, "night", 2, { 3.5, 4.5 }, { 4.6, 5.4 }, 0.05),
	cloud("Thunder", { 0.4, 0, 2.6 }, "night", 2, { 3.5, 4.5 }, { 4.6, 5.4 }, 0.05),
	cloud("Cloud", { 1.2, 0.3, 0.4 }, "core", 2.2, { 2.6, 3.4 }, { 3.4, 4.8 }, 0.15),
	cloud("Mist", { 1.8, 0.7, -1.6 }, "pale", 2, { 1.6, 2.4 }, { 1.8, 3 }, 0.35),
	cloud("Mist", { 1.8, -0.6, 2 }, "pale", 2, { 1.6, 2.4 }, { 1.8, 3 }, 0.35),
	halo({ 2.4, 0, 0.5 }, "core", 8, 0.6),
	motes({ 1.4, 0, 0.5 }, "hot", 2, { 0.8, 2 }, 180, "Top"),
}
-- Dark clouds that don't shine: by day, light alone left the glass drum looking empty, seen in Studio on 2026-12-23.
for _, look in storm.air do
	if look.name == "Thunder" then
		look.shines = false
	end
end
storm.lamps = { { at = { 4.4, 0, 0.5 }, color = "pale", reach = 10, bright = 2.5, beats = true } }
-- Four bolts that jump from one spot to the next on the open sides of the drum, each in short crooked pieces with a fork. Each
-- shows at its own times, ten steps a second.
local flashes: { ShowpieceKit.Band } = {}
storm.bands = flashes
-- The dark middle of the storm. The clouds alone are too thin to see by day, so this wide band fills the glass behind the bolts.
table.insert(flashes, {
	name = "Dark",
	color = "night",
	from = { 0, 0, -3.6 },
	to = { 0, 0, 4.6 },
	out = { 0, 0, 2.8 },
	into = { 0, 0, 2.8 },
	wide = { 4.8, 4.8 },
	clear = { 0.25, 0.25 },
	dots = 1,
	runs = 0,
	solid = true,
	bright = 1,
	shines = 0,
	light = true,
})
for i, bolt in
	{
		{ { 2.5, 1, -3.4 }, { 2.8, 0.1, -2 }, { 2.6, 0.7, -0.9 }, { 2.9, -0.5, 0.4 }, { 2.5, -0.2, 1.8 } },
		{ { 2.4, -1.2, 4.2 }, { 2.8, -0.3, 3 }, { 2.7, -1, 2 }, { 2.9, 0.2, 0.9 }, { 2.6, 0.9, 0.6 } },
		{ { 1.4, 2.4, -2.8 }, { 0.5, 2.8, -1.3 }, { 1.2, 2.6, -0.2 }, { 0.2, 2.8, 1.2 }, { 0.8, 2.5, 3 } },
		{ { 1.6, -2.3, -2 }, { 2.3, -1.7, -0.6 }, { 1.8, -2.2, 0.8 }, { 2.5, -1.4, 1.6 }, { 2.2, -1.7, 3.6 } },
	}
do
	local function out(now: number): boolean
		return (math.floor(now * 10) * (3 + 2 * i) + i * 5) % 13 < 3
	end
	local function piece(from: { number }, to: { number }, wide: number)
		local way = { to[1] - from[1], to[2] - from[2], to[3] - from[3] }
		table.insert(flashes, {
			name = "Bolt",
			color = "hot",
			from = from,
			to = to,
			out = { way[1] / 3, way[2] / 3, way[3] / 3 },
			into = { way[1] / 3, way[2] / 3, way[3] / 3 },
			wide = { wide, wide * 0.7 },
			clear = { 0, 0.1 },
			dots = 1,
			runs = 0,
			bright = 1.5,
			shines = 0.7,
			isOut = out,
			light = true,
		})
	end
	for k = 1, #bolt - 1 do
		piece(bolt[k], bolt[k + 1], 0.36)
	end
	local at = bolt[3]
	piece(at, { at[1] * 1.04, at[2] * 1.04 + 0.5, at[3] + 1.2 }, 0.22)
end

-- Firestorm: a whirl of fire twists up through the cage, yellow-white at its heart, orange around it and pink at the edges.
local function tongue(
	name: string,
	color: string,
	at: { number },
	rate: number,
	lasts: { number },
	size: { number },
	clear: number,
	speed: { number },
	spread: number
): ShowpieceKit.Air
	return {
		name = name,
		picture = "Puff",
		color = color,
		clear = clear,
		at = at,
		rate = rate,
		lasts = lasts,
		size = size,
		speed = speed,
		spread = spread,
		to = "Front",
		shines = true,
		covers = name ~= "Heart",
		light = true,
	}
end

local firestorm = scene(
	"CataclysmMachineGun",
	{ hot = { 255, 244, 188 }, warm = { 255, 152, 62 }, core = { 255, 66, 156 } },
	function(name, now)
		return 0, 0, 0, 0, 0, turns(now, if name == "HaloA" then -4 else 4)
	end,
	function(now)
		return 0.94 + 0.06 * wave(now, 130) + 0.05 * wave(now, 67, 1)
	end
)
firestorm.bones = { HaloA = { at = { 0, 0, 0 } }, HaloB = { at = { 0, 0, 0 } } }
firestorm.meshes = { ["Body_Detail.HaloA"] = "HaloA", ["Body_Glow.HaloB"] = "HaloB" }
firestorm.air = {
	tongue("Edge", "core", { 1, 0, 3.6 }, 8, { 1.1, 1.5 }, { 3, 4.8 }, 0.3, { 3.5, 5 }, 12),
	tongue("Flame", "warm", { 1.4, 0, 1 }, 6, { 0.9, 1.2 }, { 2.2, 3 }, 0.42, { 3, 5 }, 14),
	tongue("Heart", "hot", { 1.8, 0, 2 }, 9, { 0.8, 1.1 }, { 2.6, 0.8 }, 0.2, { 4, 6 }, 7),
	halo({ 1.8, 0, -1.6 }, "hot", 3.4, 0.45),
	halo({ 0, 0, 0 }, "core", 10, 0.62),
	motes({ 0, 0, 3 }, "warm", 3, { 3, 5 }, 25, "Front"),
}
firestorm.lamps = { { at = { 3.6, 0.5, -0.5 }, color = "warm", reach = 11, bright = 3, beats = true } }
local whirl: { ShowpieceKit.Band } = {}
firestorm.bands = whirl
for i = 0, 3 do
	local a = math.pi / 2 * i
	for k, piece in
		{
			{ color = "warm", radius = { 1, 1.6 }, z = 5, wide = { 0.5, 1.3 } },
			{ color = "core", radius = { 1.6, 2.9 }, z = 0.2, wide = { 1.3, 0.3 } },
		}
	do
		local made = spiral("Flame", piece.color, piece.radius, a + (k - 1) * 2.2, 2.2, piece.z, -4.8)
		made.wide, made.clear, made.runs, made.on = piece.wide, { 0.3, 0.45 }, 0.9, "HaloB"
		made.bright, made.shines, made.light = 1.2, 0.3, true
		table.insert(whirl, made)
	end
end

-- Ash Rain: the cracks in the burnt barrels and over the embers breathe, sparks fall away and flakes of ash drift back.
local ashRain = scene(
	"ExtinctionMachineGun",
	{
		hot = { 255, 204, 104 },
		warm = { 255, 116, 30 },
		core = { 214, 44, 12 },
		ash = { 150, 134, 124 },
		smoke = { 74, 68, 64 },
	},
	around(4),
	function(now)
		return 0.93 + 0.12 * wave(now, 22) + 0.05 * wave(now, 71, 1)
	end
)
ashRain.bones = { HaloA = { at = { 0, 0, 0 } } }
ashRain.meshes = { ["Body_Detail.HaloA"] = "HaloA", ["Body_Glow.HaloA"] = "HaloA" }
local function flakes(at: { number }, color: string, rate: number, size: { number }, clear: number): ShowpieceKit.Air
	local made = puffs("Ash", at, color, rate, size, clear, { 1, 2.4 }, 70, "Back", { 0, -0.7, 0.5 })
	made.picture, made.lasts = "Dot", { 2.8, 3.6 }
	return made
end
ashRain.air = {
	halo({ 2.4, 0, 2.6 }, "warm", 6.5, 0.6),
	halo({ 1.6, 0, -6 }, "core", 8, 0.74),
	halo({ 0, 0, -13.4 }, "warm", 4, 0.62),
	motes({ 1.5, 1.6, 0 }, "warm", 2, { 0.8, 2.2 }, 180, "Top", { 0, -0.8, 0.6 }),
	motes({ 0.5, 1, -7 }, "hot", 1.5, { 0.8, 2 }, 180, "Top", { 0, -0.8, 0.8 }),
	-- Ash: small dark flakes that don't shine.
	puffs("Ash", { 0, 2.8, -3 }, "ash", 2, { 1.3, 0.8 }, 0, { 1, 2.4 }, 80, "Top", { 0, -1.2, 0.9 }),
	puffs("Ash", { 1.8, 0.8, -8 }, "ash", 2, { 1.2, 0.7 }, 0, { 0.8, 2 }, 180, "Top", { 0, -0.9, 0.9 }),
	flakes({ 0.8, 2.6, 0 }, "core", 1, { 0.9, 0.3 }, 0.15),
	puffs("Smoke", { 0, 0.4, -14 }, "smoke", 1.5, { 1, 3.6 }, 0.66, { 0.6, 1.4 }, 20, "Top", { 0, 0.4, 0.5 }),
}
ashRain.lamps = { { at = { 4.4, 0.6, -1 }, color = "warm", reach = 11, bright = 3, beats = true } }

-- Thousand Prayers: the drum of script and the barrels turn one way, the paper ribbons drift the other way, threads of mint light
-- wind around them, and the muzzle sparkles.
local prayers = scene(
	"GodMachineGun",
	{ hot = { 226, 255, 244 }, warm = { 130, 244, 206 }, core = { 40, 206, 160 } },
	function(name, now)
		return 0, 0, 0, 0, 0, turns(now, if name == "HaloA" then 4 else -2)
	end,
	function(now)
		return 0.95 + 0.18 * wave(now, 26)
	end
)
prayers.bones = { HaloA = { at = { 0, 0, 0 } }, HaloB = { at = { 0, 0, 0 } } }
prayers.meshes = { ["Body_Detail.HaloA"] = "HaloA", ["Body_Glow.HaloA"] = "HaloA", ["Body_Secondary.HaloB"] = "HaloB" }
local sparkle = halo({ 0, 0, -14.6 }, "hot", 2.4, 0.25)
sparkle.covers = false
prayers.air = {
	sparkle,
	halo({ 0, 0, -14.3 }, "warm", 3.4, 0.76),
	halo({ 2.6, 0, 2.6 }, "warm", 7, 0.74),
	halo({ 0, 0, -1 }, "core", 13, 0.86),
	motes({ 0, 0, -2 }, "warm", 4, { 0.6, 1.4 }, 180, "Top", { 0, 0.25, 0 }),
	motes({ 0, 0, -14.4 }, "hot", 1, { 0.6, 1.2 }, 50, "Front"),
}
prayers.lamps = { { at = { 4.6, 1, -2 }, color = "warm", reach = 11, bright = 2.5, beats = true } }
local threads: { ShowpieceKit.Band } = {}
prayers.bands = threads
-- Each thread is three pieces that follow each other: one winds out of the drum, around the barrels and away.
for i = 0, 3 do
	local a = math.pi / 2 * i + 0.4
	local z = if i % 2 == 0 then 7 else 2
	for k = 0, 2 do
		local made = spiral("Thread", "hot", { 4.3 + 0.35 * k, 4.65 + 0.35 * k }, a + 1.3 * k, 1.3, z - 4.6 * k, -4.6)
		made.wide = { 0.16 + 0.06 * k, 0.22 + 0.06 * k }
		made.clear = { if k == 0 then 0.7 else 0.35, if k == 2 then 0.8 else 0.35 }
		made.dots, made.runs, made.on, made.light = 1, 0, "HaloB", true
		table.insert(threads, made)
	end
end

return { drum, storm, firestorm, ashRain, prayers }
