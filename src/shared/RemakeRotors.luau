--!strict
-- The effects of the rotors from the parts guide, in the format of `RemakeScenes`. The numbers are Claude's choices, taken from the
-- approved previews. The blades are meshes marked Fan, which `src/client/Walk.luau` spins. An effect can't turn with them, so what
-- the blades shed or trail goes all the way around.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, still, wave, turns = SceneTools.scene, SceneTools.still, SceneTools.wave, SceneTools.turns
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs

local TAU = 2 * math.pi

-- A spot `r` studs from the mast, `a` radians around it, the way the blades turn, and `y` up.
local function at(a: number, r: number, y: number): { number }
	return { math.cos(a) * r, y, -math.sin(a) * r }
end

-- A flat ring of light around the mast. Its `streaks` run the way the blades turn.
local function ring(
	y: number,
	radius: number,
	color: string,
	wide: number,
	streaks: number,
	turning: number,
	bright: number,
	clear: number,
	light: boolean?,
	z: number?
): ShowpieceKit.Ring
	return {
		at = { 0, y, z or 0 },
		lean = { 0, 0 },
		color = color,
		radius = radius,
		wide = wide,
		streaks = streaks,
		turns = turning,
		bright = bright,
		clear = clear,
		flat = true,
		light = light,
	}
end

-- A band of light along part of a circle around the mast, from angle `a` over `long` radians. It may get closer to the mast and
-- higher or lower on the way.
local function arc(
	color: string,
	a: number,
	long: number,
	r: { number },
	y: { number },
	wide: { number },
	clear: { number },
	runs: number,
	bright: number,
	on: string?,
	isLight: boolean?
): ShowpieceKit.Band
	local from, to = at(a, r[1], y[1]), at(a + long, r[2], y[2])
	-- How far the two ends pull, so that the curve is nearly a circle.
	local k = 4 / 3 * math.tan(long / 4)
	return {
		name = "Arc",
		color = color,
		from = from,
		to = to,
		out = { -math.sin(a) * r[1] * k, 0, -math.cos(a) * r[1] * k },
		into = { -math.sin(a + long) * r[2] * k, 0, -math.cos(a + long) * r[2] * k },
		wide = wide,
		clear = clear,
		dots = 1,
		runs = runs,
		solid = runs == 0 or nil,
		bright = bright,
		shines = 0.8,
		on = on,
		light = isLight,
	}
end

-- The same band, waving up and down like cloth.
local function wavy(band: ShowpieceKit.Band, high: number): ShowpieceKit.Band
	band.out[2] += high
	band.into[2] += high
	return band
end

local function line(
	from: { number },
	to: { number },
	color: string,
	wide: number,
	spreads: number,
	bright: number,
	clear: { number },
	speed: number,
	picture: string?
): ShowpieceKit.Line
	return {
		from = from,
		to = to,
		color = color,
		wide = wide,
		spreads = spreads,
		bright = bright,
		clear = clear,
		streaks = 2,
		speed = speed,
		picture = picture,
	}
end

-- War Drum: the drum beats and its crest flares with it, rose flames stream in a ring behind the glaives, embers fall off them
-- and the gearbox breathes light through its armor.
local function beat(now: number): number
	-- Two strokes and a rest, every four seconds.
	local t = now % 4
	return math.max(math.exp(-5 * t), 0.7 * math.exp(-5 * math.max(t - 0.7, 0)) * (if t >= 0.7 then 1 else 0))
end
local warlord = scene(
	"WarlordRotor",
	{
		hot = { 255, 190, 216 },
		core = { 255, 70, 150 },
		deep = { 214, 14, 90 },
		smoke = { 196, 40, 100 },
	},
	still,
	function(now)
		return 0.82 + 0.34 * beat(now)
	end
)
warlord.air = {
	halo({ 0, 8.4, 0 }, "core", 8, 0.62),
	halo({ 0, -5.6, 0 }, "deep", 12, 0.55),
}
local flames: { ShowpieceKit.Band } = {}
warlord.bands = flames
for i = 0, 3 do
	local a = TAU / 4 * i
	-- A long tongue of flame behind each tip, and a shorter one further in, lower.
	table.insert(
		flames,
		wavy(arc("core", a, 1.25, { 28.5, 25 }, { 2.6, -0.4 }, { 2.4, 0.2 }, { 0.15, 1 }, 1.4, 2.2), 5)
	)
	table.insert(
		flames,
		wavy(arc("deep", a + 0.7, 1.2, { 22, 25.5 }, { 0.6, -2.4 }, { 2.2, 0.2 }, { 0.2, 1 }, 1.1, 1.6), -4)
	)
	table.insert(flames, wavy(arc("hot", a + 0.3, 0.8, { 14, 17 }, { 1.8, 0 }, { 0.8, 0.15 }, { 0.3, 1 }, 1.6, 2), 3))
	local spot = at(a + 0.5, 22, 0.5)
	table.insert(warlord.air, puffs("Flame", spot, "smoke", 0.9, { 2.6, 5 }, 0.55, { 0.5, 1.5 }, 180, "Bottom"))
	table.insert(warlord.air, motes(at(a, 26, 1), "hot", 1.2, { 1.5, 3.5 }, 80, "Bottom", { 0, -1.5, 0 }))
end
warlord.rings = {
	ring(2.2, 29, "deep", 0.8, 4, 0.9, 1.4, 0.75, true),
}
warlord.lamps = { { at = { 0, 10, 0 }, color = "core", reach = 18, bright = 1.8, beats = true } }

-- Titan's Orrery: the great wheel (HaloA) turns against the blades, warm light stands between the gears, golden motes rise out of
-- the drum and the two small wheels on the rim throw sparks.
local colossus = scene("ColossusRotor", {
	hot = { 255, 232, 168 },
	core = { 255, 170, 40 },
	deep = { 255, 130, 10 },
}, function(_, now)
	return 0, 0, 0, 0, -turns(now, 4), 0
end, function(now)
	return 0.94 + 0.08 * wave(now, 21)
end)
colossus.bones = { HaloA = { at = { 0, 0, 0 } } }
colossus.meshes = { ["Body_Accent.HaloA"] = "HaloA" }
colossus.air = {
	halo({ 0, -5.8, 0 }, "core", 11, 0.55),
	halo({ 0, 9.4, 0 }, "hot", 5, 0.55),
}
for i = 0, 5 do
	-- Warm light in the drum, between the pillars.
	table.insert(colossus.air, halo(at(TAU / 6 * i + 0.75, 8.5, -6.4), "deep", 5.5, 0.62))
end
for i = 0, 3 do
	local spot = at(TAU / 4 * i + 0.4, 8, -5)
	table.insert(colossus.air, motes(spot, "hot", 0.85, { 1.2, 2.6 }, 30, "Top"))
end
for _, i in { 1, 4 } do
	local a = TAU * i / 6 + 0.25 + TAU / 12
	table.insert(colossus.air, motes(at(a, 14.2, -5), "core", 1.6, { 4, 7 }, 35, "Bottom", { 0, -5, 0 }))
end
colossus.rings = {
	ring(4.2, 28.8, "core", 0.55, 5, 0.85, 1.4, 0.45, true),
	ring(-8.1, 8.2, "deep", 2.6, 6, 0.08, 1.4, 0.55, true),
	ring(-4.4, 4.2, "core", 1.6, 4, -0.12, 1.6, 0.5),
}
colossus.lamps = {
	{ at = { 0, -2, 0 }, color = "core", reach = 16, bright = 1.9, beats = true },
}

-- Eye of the Storm: the eye winds in a slow spiral (Eye), cloud bands run around the tips, cloud tears off them and rain is flung
-- down, air spirals up the waterspout, and the loose plates (HaloA) circle over the hub.
local EYE = 5.3
local cataclysm = scene("CataclysmRotor", {
	hot = { 224, 252, 255 },
	core = { 90, 220, 245 },
	deep = { 30, 130, 200 },
	cloud = { 150, 196, 214 },
	rain = { 190, 240, 255 },
}, function(name, now)
	if name == "Eye" then
		return 0, 0, 0, 0, turns(now, 4), 0
	end
	return 0, 0.25 * wave(now, 21), 0, 0, turns(now, 4), 0
end, function(now)
	return 0.94 + 0.08 * wave(now, 33) + 0.04 * wave(now, 97, 1)
end)
cataclysm.bones = { HaloA = { at = { 0, 0, 0 } }, Eye = { at = { 0, EYE, 0 } } }
cataclysm.meshes = { ["Body_Secondary.HaloA"] = "HaloA" }
cataclysm.air = {
	halo({ 0, EYE + 0.4, 0 }, "core", 5, 0.75),
	halo({ 0, EYE + 0.6, 0 }, "hot", 1, 0.5),
	puffs("Mist", { 0, 4, 0 }, "cloud", 1.4, { 4, 7 }, 0.72, { 0.2, 0.8 }, 180, "Top"),
}
local winds: { ShowpieceKit.Band } = {}
cataclysm.bands = winds
for i = 0, 2 do
	local a = TAU / 3 * i
	-- The arms of cloud that wind out of the eye.
	table.insert(
		winds,
		arc("hot", a, 2.2, { 0.5, 4.4 }, { EYE + 1, EYE }, { 0.15, 0.6 }, { 0.45, 0.8 }, 0, 1.2, "Eye", true)
	)
	-- The wind off the blade tips, and a fainter band further in.
	table.insert(winds, arc("core", a - 0.5, 1.7, { 29, 24 }, { 3.4, 1.4 }, { 2.4, 0.3 }, { 0.3, 1 }, 1.2, 1.6))
	table.insert(winds, arc("cloud", a + 0.55, 1.3, { 21.5, 17 }, { 3, 1 }, { 1.6, 0.3 }, { 0.45, 1 }, 1, 1.1))
	-- The waterspout under the hub.
	table.insert(
		winds,
		arc("core", a, 2.4, { 7.6, 4 }, { -9, -1.4 }, { 1.1, 0.25 }, { 0.2, 0.85 }, 1.3, 1.6, nil, true)
	)
end
for i = 0, 5 do
	local a = TAU / 6 * i
	table.insert(
		cataclysm.air,
		puffs("Cloud", at(a, 27.5, 2.6), "cloud", 0.8, { 2.6, 6.5 }, 0.62, { 0.4, 1.4 }, 180, "Bottom")
	)
	table.insert(cataclysm.air, {
		name = "Rain",
		picture = "Dot",
		color = "rain",
		clear = 0.25,
		at = at(a + 0.5, 21, 1.5),
		rate = 2.4,
		lasts = { 0.9, 1.2 },
		size = { 0.6, 0.3 },
		speed = { 6, 10 },
		spread = 35,
		pull = { 0, -5, 0 },
		to = "Bottom",
		shines = true,
	})
end
cataclysm.rings = {
	ring(3.4, 29, "cloud", 1.5, 3, 0.9, 1.3, 0.55, true),
	ring(EYE - 0.4, 3.4, "core", 1.1, 3, 0.4, 1.6, 0.55),
	ring(EYE + 1.1, 2.3, "hot", 0.35, 2, 0.6, 1.6, 0.55, true),
}
cataclysm.lamps = { { at = { 0, 8, 0 }, color = "core", reach = 18, bright = 1.8, beats = true } }

-- Deep Time: the amber of the wings and of the hub glows with slow clouds, bone dust is shed off the wing tips and left in the air,
-- and warm motes rise out of the block of amber.
local extinction = scene(
	"ExtinctionRotor",
	{
		hot = { 255, 206, 100 },
		core = { 255, 150, 20 },
		deep = { 214, 90, 6 },
		dust = { 214, 194, 150 },
	},
	still,
	function(now)
		return 0.94 + 0.1 * wave(now, 23) + 0.04 * wave(now, 59, 2)
	end
)
extinction.air = {
	halo({ 0, 5, 0 }, "core", 11, 0.55),
	halo({ 0, 6.4, 0 }, "hot", 3.5, 0.55),
	motes({ 0, 6, 0 }, "hot", 2, { 1, 2.4 }, 40, "Top"),
}
for i = 0, 7 do
	local a = TAU / 8 * i
	table.insert(
		extinction.air,
		puffs("Dust", at(a, 28, 2), "dust", 0.8, { 1.4, 4 }, 0.6, { 0.4, 1.2 }, 180, "Bottom", { 0, -1.2, 0 })
	)
	table.insert(extinction.air, {
		name = "Crumbs",
		picture = "Dot",
		color = "dust",
		clear = 0.15,
		at = at(a + 0.4, 15 + 5 * (i % 3), 1),
		rate = 0.55,
		lasts = { 1.6, 2.2 },
		size = { 0.6, 0.35 },
		speed = { 0.5, 2 },
		spread = 60,
		pull = { 0, -5, 0 },
		to = "Bottom",
	})
end
extinction.rings = {
	ring(2.2, 28.6, "dust", 0.9, 4, 0.8, 1, 0.7, true),
}
extinction.lamps = { { at = { 0, 9, 0 }, color = "core", reach = 18, bright = 1.8, beats = true } }

-- Sun Chariot: the sun beats in its golden net with layers of light around it, short rays swell out of it in turns, golden
-- glints fall off the points of the blades and light motes rise.
local SUN = 5.2
local god = scene(
	"GodRotor",
	{
		white = { 255, 250, 232 },
		hot = { 255, 226, 110 },
		core = { 255, 182, 8 },
		deep = { 255, 120, 0 },
	},
	still,
	function(now)
		return 0.95 + 0.14 * wave(now, 50) + 0.05 * wave(now, 131, 1)
	end
)
god.air = {
	halo({ 0, SUN, 0 }, "deep", 12, 0.7),
	halo({ 0, SUN, 0 }, "core", 7.6, 0.8),
	halo({ 0, SUN + 3, 0 }, "white", 2.6, 0.35),
	motes({ 0, SUN, 0 }, "hot", 3, { 2, 4 }, 70, "Top"),
}
for i = 0, 5 do
	local a = TAU / 6 * i
	table.insert(god.air, {
		name = "Glint",
		picture = "Dot",
		color = "core",
		clear = 0.05,
		at = at(a, if i % 2 == 0 then 29.3 else 22.8, 2.6),
		rate = 1.3,
		lasts = { 0.9, 1.4 },
		size = { 1.7, 0.2 },
		speed = { 0.5, 2 },
		spread = 70,
		to = "Bottom",
		shines = true,
		covers = true,
	})
end
local rays: { ShowpieceKit.Line } = {}
god.lines = rays
for i = 0, 11 do
	local a = TAU / 12 * i
	local long = i % 2 == 0
	table.insert(rays, {
		from = at(a, 3.6, SUN + 0.2),
		to = at(a, if long then 10 else 7.4, SUN + 0.4),
		color = if long then "core" else "hot",
		wide = if long then 1.6 else 1.1,
		spreads = 0.15,
		bright = 2.4,
		clear = { 0.15, 0.9 },
		streaks = 1,
		speed = if long then 1.5 else 2.5,
		picture = "Puff",
	})
end
table.insert(rays, line({ 0, SUN + 3, 0 }, { 0, SUN + 11, 0 }, "hot", 1.8, 0.2, 1.8, { 0.35, 1 }, 2, "Puff"))
god.rings = {
	ring(SUN, 5, "hot", 0.9, 4, -0.2, 2, 0.35, true),
	ring(SUN - 2, 7, "core", 1.3, 6, 0.15, 1.6, 0.55),
	ring(3, 29.3, "core", 0.8, 3, 0.85, 1.5, 0.45, true),
}
god.lamps = { { at = { 0, 10, 0 }, color = "hot", reach = 16, bright = 1.6, beats = true } }

-- Deathwatch Lantern: a pale ghost flame in three layers stands in the lantern and its tongues sway (FlameA, FlameB) against each
-- other, the drowned town lies in its light, black smoke leaves through the top, will-o'-the-wisps drift over the roofs, the eye
-- spots leave rings of light as they spin, and pale ghost dust falls off the moth wings all around.
local function lantern(name: string, now: number): (number, number, number, number, number, number)
	local way = if name == "FlameA" then 1 else -1
	return 0, 0.25 * wave(now, 22, way), 0, 0, way * turns(now, 4), 0
end
local forbidden = scene(
	"ForbiddenRotor",
	{
		hot = { 226, 255, 200 },
		pale = { 186, 255, 150 },
		core = { 110, 240, 80 },
		deep = { 26, 160, 70 },
		ghost = { 160, 232, 132 },
		smoke = { 14, 20, 18 },
		veil = { 92, 150, 90 },
	},
	lantern,
	function(now)
		-- A flame never burns evenly.
		return 0.96 + 0.07 * wave(now, 61) + 0.05 * wave(now, 149, 1) + 0.03 * wave(now, 317, 2)
	end
)
forbidden.bones = { FlameA = { at = { 0, 2, 0 } }, FlameB = { at = { 0, 2, 0 } } }
forbidden.air = {
	-- The heart of the flame, and the breath of light around it.
	halo({ 0, 2.8, 0 }, "hot", 2.8, 0.35),
	halo({ 0, 4.4, 0 }, "core", 7, 0.55),
	halo({ 0, 3.6, 0 }, "deep", 13, 0.66),
	puffs("Smoke", { 0, 9.4, 0 }, "smoke", 1.5, { 2, 6.5 }, 0.35, { 2.4, 3.6 }, 14, "Top", { 0.5, 0.4, 0 }),
	motes({ 0, 3, 0 }, "pale", 0.4, { 1.2, 2.4 }, 25, "Top"),
}
for i = 0, 1 do
	local a = TAU / 2 * i + 0.6
	table.insert(forbidden.air, motes(at(a, 4.6, 1.3), "ghost", 0.35, { 0.4, 1 }, 90, "Top"))
end
-- Ghost dust: it falls off all four wings, and they spin, so it falls all around.
for i = 0, 7 do
	local a = TAU / 8 * i
	local r = if i % 2 == 0 then 26 else 18.5
	table.insert(forbidden.air, {
		name = "Dust",
		picture = "Dot",
		color = "ghost",
		clear = 0.05,
		at = at(a, r, -2.8),
		rate = 1.5,
		lasts = { 1.6, 2.2 },
		size = { 1.5, 0.4 },
		speed = { 0.6, 2.6 },
		spread = 75,
		pull = { 0, -2.4, 0 },
		to = "Bottom",
		shines = true,
		covers = true,
	})
end
for i = 0, 1 do
	local a = TAU / 2 * i + 0.4
	table.insert(
		forbidden.air,
		puffs("Veil", at(a, 21, -3.4), "veil", 0.4, { 3.5, 8 }, 0.68, { 0.5, 1.5 }, 60, "Bottom")
	)
end
local fire: { ShowpieceKit.Line } = {}
forbidden.lines = fire
-- The flame in layers: a wide deep green body, a brighter middle and a thin pale heart.
table.insert(fire, line({ 0, 1.5, 0 }, { 0, 9.2, 0 }, "deep", 5.2, 0.6, 1.6, { 0.25, 0.85 }, 2, "Puff"))
table.insert(fire, line({ 0, 1.6, 0 }, { 0, 7.6, 0 }, "core", 3, 0.3, 2, { 0.15, 0.9 }, 3, "Puff"))
table.insert(fire, line({ 0, 1.8, 0 }, { 0, 5.4, 0 }, "hot", 1.5, 0.2, 2.4, { 0.05, 0.8 }, 4, "Puff"))
local tongues: { ShowpieceKit.Band } = {}
forbidden.bands = tongues
for i = 0, 3 do
	local a = TAU / 4 * i
	local on = if i % 2 == 0 then "FlameA" else "FlameB"
	-- A tongue that twists up around the heart.
	local from, to = at(a, 1.7, 2), at(a + 2.2, 0.3, if i % 2 == 0 then 8.6 else 7)
	table.insert(tongues, {
		name = "Tongue",
		color = if i % 2 == 0 then "core" else "pale",
		from = from,
		to = to,
		out = at(a + 1.2, 2.2, 1.4),
		into = at(a - 0.6, 1.4, 2.4),
		wide = { 1.1, 0.1 },
		clear = { 0.15, 0.7 },
		dots = 2,
		runs = 1.4,
		bright = 2.2,
		shines = 0.8,
		on = on,
		light = true,
	})
end
for i = 0, 1 do
	-- The thin ghost trails behind the long forewings.
	table.insert(
		tongues,
		arc("ghost", TAU / 2 * i, 1.3, { 29.4, 27 }, { -1.6, -3.6 }, { 0.8, 0.15 }, { 0.3, 1 }, 1.2, 1.6)
	)
end
forbidden.rings = {
	-- Still water around the flame.
	ring(0.9, 3.4, "core", 0.7, 3, 0.12, 1.2, 0.55),
	ring(0.8, 6.6, "deep", 1.2, 5, -0.07, 1.4, 0.5),
	-- What the eye spots and the wing tips leave behind as they spin.
	ring(-0.9, 19, "core", 0.4, 2, 0.75, 1.2, 0.75),
	ring(-2.4, 29, "ghost", 0.8, 2, 0.75, 1.3, 0.65, true),
}
-- More ghost dust than the soft pictures allow: short falls of light all around under the wings, each with two specks that sink.
for i = 0, 27 do
	-- The golden angle spreads them so that no rows show.
	local a = 2.39996 * i
	local r = 14 + 14 * ((i * 0.618) % 1)
	local top = -3.2 - 2.5 * ((i * 0.381) % 1)
	table.insert(fire, {
		from = at(a, r, top),
		to = at(a + 0.04, r + 0.6, top - 6),
		color = if i % 3 == 0 then "pale" else "ghost",
		wide = 1.4,
		spreads = 0.6,
		bright = 2.6,
		clear = { 0, 0.65 },
		streaks = 2,
		speed = 1.6 + 0.2 * (i % 4),
		picture = "Dot",
	})
end
forbidden.lamps = { { at = { 0, 5, 0 }, color = "core", reach = 16, bright = 1.9, beats = true } }

return { warlord, colossus, cataclysm, extinction, god, forbidden }
