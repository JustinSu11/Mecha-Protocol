--!strict
-- The effects of the wings from the parts guide, in the format of `RemakeScenes`. The numbers are Claude's choices, taken from the
-- approved previews. A point (x, y, z) of a wing's Blender script is (x, z, -y) here, and +Z is behind the wing.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave = SceneTools.scene, SceneTools.wave
local halo, motes, puffs, ray = SceneTools.halo, SceneTools.motes, SceneTools.puffs, SceneTools.ray

-- A tongue of light from one spot to another that thins out, on a bone if it has one.
local function tongue(
	name: string,
	from: { number },
	to: { number },
	bend: { number },
	color: string,
	wide: number,
	clear: number,
	on: string?
): ShowpieceKit.Band
	return {
		name = name,
		color = color,
		from = from,
		to = to,
		out = { bend[1], bend[2], bend[3] },
		into = { -bend[1], bend[2], bend[3] },
		wide = { wide, wide * 0.08 },
		clear = { clear, 1 },
		dots = 3,
		runs = 0.9,
		bright = 1.8,
		shines = 0.5,
		on = on,
		light = true,
	}
end

-- A puff of flame that shrinks while it flies out of a nozzle or a vent.
local function flame(
	at: { number },
	color: string,
	size: { number },
	speed: number,
	to: string,
	on: string?
): ShowpieceKit.Air
	return {
		name = "Flame",
		picture = "Puff",
		color = color,
		clear = 0.25,
		at = at,
		on = on,
		rate = 8,
		lasts = { 0.35, 0.5 },
		size = size,
		speed = { speed * 0.8, speed },
		spread = 5,
		to = to,
		shines = true,
		covers = true,
		light = true,
	}
end

local list: { ShowpieceKit.Scene } = {}

-- Lantern Raider: the lanterns breathe, indigo flames trail off the saw teeth, and the teeth tip together. The game spins the fan.
local HINGE = { 0, 0, 5.6 }
local warlord = scene("WarlordWing", {
	amber = { 255, 168, 40 },
	hot = { 255, 222, 140 },
	flame = { 62, 48, 232 },
	pale = { 156, 160, 255 },
	night = { 40, 34, 120 },
}, function()
	return 0, 0, 0, 0, 0, 0
end, function(now)
	return 0.92 + 0.26 * wave(now, 29)
end)
warlord.bones = { LawA = { at = HINGE } }
warlord.move = function(_, now)
	return 0, 0, 0, 0.06 + 0.07 * wave(now, 17), 0, 0
end
warlord.meshes = { ["Body_Primary.LawA"] = "LawA" }
warlord.air = {}
local flames: { ShowpieceKit.Band } = {}
warlord.bands = flames
-- x of the point of each saw tooth, how far back it is, and how long its flame.
for i, tooth in { { -19.6, 14.4, 10 }, { -1.4, 14.2, 11 }, { 15, 13.2, 9.5 }, { 27, 11, 7 } } do
	local x, z, long = tooth[1], tooth[2], tooth[3]
	local side = if i % 2 == 0 then -1 else 1
	local from = { x, 0.1, z - 0.4 }
	table.insert(
		flames,
		tongue("Flame", from, { x + 2.2, 1.6, z + long }, { -2.4 * side, 0, 3.2 }, "flame", 2.8, 0.05, "LawA")
	)
	table.insert(
		flames,
		tongue("Core", from, { x + 0.8, 0.9, z + long * 0.6 }, { 1.6 * side, 0, 2.2 }, "pale", 0.9, 0.1, "LawA")
	)
	table.insert(warlord.air, puffs("Smoke", { x, 0, z + 1 }, "night", 1.2, { 1.4, 4 }, 0.55, { 4, 6 }, 14, "Back"))
end
for _, x in { -26.4, -8.8, 8.2, 22.3 } do
	table.insert(warlord.air, halo({ x, -0.9, 9.4 }, "amber", 5.2, 0.62))
end
table.insert(warlord.air, motes({ -8.8, -2, 10 }, "hot", 1.4, { 1.5, 3 }, 60, "Back"))
table.insert(warlord.air, motes({ 8.2, -2, 10 }, "hot", 1.4, { 1.5, 3 }, 60, "Back"))
table.insert(warlord.air, puffs("Wash", { -13.4, -3, -2.6 }, "pale", 2, { 4, 8 }, 0.72, { 4, 6 }, 30, "Bottom"))
warlord.rings = {
	{
		at = { -13.4, 2.7, -2.6 },
		lean = { 0, 0 },
		color = "flame",
		radius = 6.1,
		wide = 0.7,
		streaks = 4,
		turns = 0.4,
		bright = 2,
		clear = 0.25,
		flat = true,
		light = true,
	},
}
warlord.lamps = {
	{ at = { -17.6, -3, 9 }, color = "amber", reach = 11, bright = 1.6, beats = true },
	{ at = { 15, -3, 9 }, color = "amber", reach = 11, bright = 1.6, beats = true },
}
table.insert(list, warlord)

-- Mountain's Shoulder (ColossusWing): the light in the geode breathes from its root to its tip, crystal dust rises out of the
-- split, lift light comes out under the root and the iron flaps tip together. The game spins the fan.
local mountain = scene("ColossusWing", {
	teal = { 60, 220, 190 },
	pale = { 190, 255, 240 },
	deep = { 14, 150, 122 },
}, function()
	return 0, 0, 0, 0, 0, 0
end, function(now)
	return 0.9 + 0.16 * wave(now, 23)
end)
mountain.bones = { LawA = { at = { 0, -0.6, 9.5 } } }
mountain.move = function(_, now)
	return 0, 0, 0, 0.06 + 0.07 * wave(now, 13), 0, 0
end
mountain.meshes = { ["Body_Hardware.LawA"] = "LawA" }
mountain.air = {
	-- the light that stands in the split, big at the root
	halo({ -8.1, 1.9, -3.4 }, "deep", 6.6, 0.62),
	halo({ -0.7, 1.4, -3.1 }, "deep", 5.8, 0.64),
	halo({ 5.6, 1.4, -1.5 }, "deep", 4.8, 0.66),
	halo({ 10.2, 0.5, 0.5 }, "deep", 3.6, 0.66),
	-- crystal dust
	motes({ -6.4, 2.2, -3 }, "pale", 1.3, { 1, 2.2 }, 45, "Top", { 0, 0, 0.8 }),
	motes({ 0.8, 2.2, -1.8 }, "pale", 1.1, { 1, 2 }, 45, "Top", { 0, 0, 0.8 }),
	motes({ 7.6, 1.6, -0.8 }, "teal", 0.9, { 0.8, 1.8 }, 45, "Top", { 0, 0, 0.8 }),
	-- the lift under the root
	puffs("Draft", { -19, -4.4, -2.5 }, "teal", 2, { 3.5, 8 }, 0.7, { 4, 6 }, 14, "Bottom"),
}
mountain.rings = {
	{
		at = { -19, -4.4, -2.5 },
		lean = { 0, 0 },
		color = "teal",
		radius = 3.9,
		wide = 0.6,
		streaks = 3,
		turns = 0.3,
		bright = 1.6,
		clear = 0.3,
		flat = true,
		light = true,
	},
}
mountain.lamps = {
	{ at = { -5, 3.6, -2.5 }, color = "teal", reach = 9, bright = 1.2, beats = true },
	{ at = { -19, -5.5, -2.5 }, color = "teal", reach = 10, bright = 1.3 },
}
table.insert(list, mountain)

-- Last Payload: poison bubbles in the tanks, gas leaks from the burst tip and sinks, the two nozzles tilt down with their flames,
-- and the panels that came off bob ahead of the wing.
local SWIVEL = { -16.9, 0, 11.86 }
local function tilt(now: number): number
	return 0.55 + 0.2 * wave(now, 15)
end
local cataclysm = scene("CataclysmWing", {
	acid = { 176, 228, 24 },
	pale = { 236, 255, 150 },
	deep = { 92, 128, 10 },
	gas = { 146, 170, 30 },
}, function()
	return 0, 0, 0, 0, 0, 0
end, function(now)
	return 0.94 + 0.1 * wave(now, 42) + 0.04 * wave(now, 131, 1)
end)
cataclysm.bones = { LawA = { at = SWIVEL }, Slide = { at = { 0, 0, 0 } } }
cataclysm.move = function(name, now)
	if name == "LawA" then
		return 0, 0, 0, tilt(now), 0, 0
	end
	return 0, 0.35 * wave(now, 21), 0, 0, 0, 0
end
cataclysm.meshes = { ["Body_Detail.LawA"] = "LawA", ["Body_Secondary.Slide"] = "Slide" }
cataclysm.air = {
	-- the gas that leaks from the burst vent at the tip
	puffs("Gas", { 28.3, 0.9, 12.8 }, "gas", 3.2, { 1.6, 6.5 }, 0.15, { 2.5, 3.5 }, 12, "Back", { 0.8, -2.4, 0 }),
}
local jets: { ShowpieceKit.Band } = {}
cataclysm.bands = jets
for _, x in { -20, -13.8 } do
	local mouth = { x, 0, 14.9 }
	table.insert(jets, tongue("Jet", mouth, { x, 0, 24 }, { 0, 0, 3 }, "acid", 3.6, 0.05, "LawA"))
	table.insert(jets, tongue("Core", mouth, { x, 0, 20.5 }, { 0, 0, 2 }, "pale", 1.8, 0, "LawA"))
	table.insert(jets, tongue("Twist", { x + 1.6, 0, 15 }, { x, 0, 23 }, { -3, 0, 2.6 }, "pale", 0.45, 0.2, "LawA"))
	table.insert(cataclysm.air, flame(mouth, "acid", { 3.4, 1 }, 14, "Back", "LawA"))
end
-- the middle of each open bay, as x and z
for _, bay in { { -12.2, -1.2 }, { -1.5, 0.8 }, { 8.4, 3.2 } } do
	local x, z = bay[1], bay[2]
	table.insert(cataclysm.air, halo({ x, 2.6, z }, "acid", 8.5, 0.8))
	table.insert(cataclysm.air, motes({ x, 2.8, z }, "pale", 1.6, { 1, 2.4 }, 55, "Top"))
end
cataclysm.lamps = {
	{ at = { -1.5, 5.5, 0.8 }, color = "acid", reach = 11, bright = 1.5, beats = true },
	{ at = { -16.9, -4, 17 }, color = "acid", reach = 10, bright = 1.4 },
}
table.insert(list, cataclysm)

-- Ashfall: the long feathers slide out and back as one, their lava with them. The river of lava throws a soft light, fire stands
-- under the two vents, embers rise and ash falls behind the tips.
local extinction = scene("ExtinctionWing", {
	hot = { 255, 208, 112 },
	warm = { 255, 112, 24 },
	core = { 212, 44, 6 },
	ash = { 116, 108, 102 },
}, function(_, now)
	local out = 0.5 + 0.5 * wave(now, 24)
	return 0.55 * out, -0.1 * out, 0.85 * out, 0, 0, 0
end, function(now)
	return 0.94 + 0.1 * wave(now, 25) + 0.04 * wave(now, 131, 1)
end)
extinction.bones = { HaloA = { at = { 0, 0, 0 } } }
extinction.meshes = {
	["Body_Primary.HaloA"] = "HaloA",
	["Body_Hardware.HaloA"] = "HaloA",
	["Body_Glow.HaloB"] = "HaloA",
}
extinction.air = {
	motes({ -13, 1.6, -5.8 }, "hot", 1, { 1.5, 3.5 }, 40, "Top"),
	motes({ -0.3, 1.8, -8.2 }, "warm", 1, { 1.5, 3.5 }, 40, "Top"),
	motes({ 12, 1.8, -8.4 }, "hot", 1, { 1.5, 3.5 }, 40, "Top"),
}
for _, x in { -17.3, -4.5, 8.2 } do
	local z = if x < -10 then -5.3 elseif x < 0 then -7.8 else -9
	table.insert(extinction.air, halo({ x, 1.6, z }, "warm", 7, 0.78))
end
for _, tip in { { -12.8, 10 }, { 1.5, 12 }, { 18.4, 11.5 } } do
	local x, z = tip[1], tip[2]
	table.insert(extinction.air, motes({ x, -1.5, z }, "ash", 0.9, { 2, 4 }, 30, "Back", { 0, -1.6, 0 }))
	table.insert(extinction.air, motes({ x + 6, -1.5, z - 1 }, "warm", 0.6, { 2, 3 }, 35, "Back", { 0, -2, 0 }))
end
local lava: { ShowpieceKit.Line } = {
	ray({ -20, 1.4, -4.6 }, { -6, 1.6, -7.2 }, "warm", 3.4, 0.55),
	ray({ -6, 1.6, -7.2 }, { 8, 1.8, -9 }, "warm", 3, 0.55),
	ray({ 8, 1.8, -9 }, { 22, 2, -6.8 }, "core", 2.4, 0.55),
}
extinction.lines = lava
-- the fire under the vents: x, height, z and how wide the throat is
for _, vent in { { -13.6, -4.9, -6.1, 2.5 }, { 1, -4.6, -8.7, 2.1 } } do
	local x, y, z, r = vent[1], vent[2], vent[3], vent[4]
	table.insert(extinction.air, flame({ x, y, z }, "warm", { r * 1.6, r * 0.5 }, 12, "Bottom"))
	table.insert(lava, ray({ x, y + 0.2, z }, { x, y - r * 3.6, z }, "warm", r * 1.3, 0.2, 2))
	table.insert(lava, ray({ x, y + 0.2, z }, { x, y - r * 2.2, z }, "hot", r * 0.7, 0.1, 2))
end
extinction.lamps = {
	{ at = { -11, 3.5, -5.5 }, color = "warm", reach = 11, bright = 1.6, beats = true },
	{ at = { 8, 3.5, -9 }, color = "warm", reach = 11, bright = 1.4, beats = true },
	{ at = { -13.6, -6.5, -6.1 }, color = "core", reach = 12, bright = 1.6 },
}
table.insert(list, extinction)

-- Archangel: the two tiers of feathers open and close like a fan, the light a little further and later. A soft halo lies under
-- the row of feathers of light, small lights drift down from them and the halo behind the shoulder pours light.
local PIVOT = { -22, 0, -3 }
local god = scene("GodWing", {
	white = { 255, 250, 226 },
	light = { 255, 224, 140 },
	gold = { 255, 180, 48 },
}, function(name, now)
	local turn = if name == "HaloA" then 0.035 * wave(now, 17) else 0.06 * wave(now, 17, 0.8)
	return 0, 0, 0, 0, turn, 0
end, function(now)
	return 0.95 + 0.07 * wave(now, 27)
end)
god.bones = { HaloA = { at = PIVOT }, HaloB = { at = PIVOT } }
god.meshes = { ["Body_Primary.HaloA"] = "HaloA", ["Body_Glow.HaloB"] = "HaloB" }
local rays: { ShowpieceKit.Band } = {}
god.bands = rays
god.air = {}
-- The quill and the tip of each feather of light, as x, z and x, z, and how wide it is.
for i, f in
	{
		{ -20, -1, -23.6, 12, 4.4 },
		{ -15, -3, -16.4, 14, 4.8 },
		{ -9, -5, -6.4, 14.3, 4.9 },
		{ -3, -6.5, 3.8, 14, 4.9 },
		{ 3, -7.5, 13.8, 12.2, 4.8 },
		{ 8.5, -8, 22.4, 8.6, 4.5 },
		{ 13.5, -8.4, 28.6, 3.6, 4.1 },
		{ 17, -9, 29.6, -4.2, 3.4 },
	}
do
	local x, z, endX, endZ, wide = f[1], f[2], f[3], f[4], f[5]
	-- the soft halo under the part of the feather that shows past the armor
	local from = { x + (endX - x) * 0.45, -3.4, z + (endZ - z) * 0.45 }
	local to = { x + (endX - x) * 1.16, -3.4, z + (endZ - z) * 1.16 }
	local along = { (to[1] - from[1]) / 3, 0, (to[3] - from[3]) / 3 }
	table.insert(rays, {
		name = "Halo",
		color = "gold",
		from = from,
		to = to,
		out = along,
		into = along,
		wide = { wide * 1.9, wide * 1.3 },
		clear = { 0.68, 0.9 },
		dots = 1,
		runs = 0,
		bright = 1.3,
		shines = 0.35,
		on = "HaloB",
		light = true,
	})
	if i % 2 == 1 then
		table.insert(god.air, motes({ endX, -3, endZ }, "light", 1.3, { 0.5, 1.2 }, 80, "Bottom", { 0, -1.4, 0.3 }))
	end
end
table.insert(god.air, halo({ -22, 5.4, -3 }, "light", 4.2, 0.82))
table.insert(god.air, halo({ -5, 5.4, -10.8 }, "light", 4.2, 0.82))
table.insert(god.air, halo({ -23.6, -1.8, 6.4 }, "gold", 9, 0.65))
table.insert(god.air, flame({ -23.6, -1.8, 6.4 }, "light", { 4.6, 1.2 }, 12, "Bottom"))
god.lines = {
	ray({ -23.6, -1.4, 6.4 }, { -23.6, -12, 6.4 }, "gold", 5.4, 0.3, 2),
	ray({ -23.6, -1.4, 6.4 }, { -23.6, -8.5, 6.4 }, "white", 2.8, 0.1, 2),
}
god.lamps = {
	{ at = { -23.6, -4, 6.4 }, color = "gold", reach = 11, bright = 1.5, beats = true },
	{ at = { 6, -5, 6 }, color = "light", reach = 11, bright = 0.7, beats = true },
}
table.insert(list, god)

-- Elsewhere, the Forbidden wing: the broken panes hang at the tip and breathe, the other sky's air falls out of the rose window and
-- the two vents, stardust drips off the lancets, and the moon, the city and the carved knots glow. The numbers are Claude's choices,
-- taken from the approved preview. A point (x, y, z) of the wing's Blender script is (x, z, -y) here, and +Z is behind the wing.
local elsewhere = scene("ForbiddenWing", {
	magenta = { 255, 70, 230 },
	cyan = { 70, 226, 255 },
	violet = { 150, 78, 255 },
	night = { 74, 30, 150 },
	moon = { 140, 100, 200 },
}, function()
	return 0, 0, 0, 0, 0, 0
end, function(now)
	return 0.98 + 0.05 * wave(now, 21)
end)
elsewhere.bones = { HaloA = { at = { 24, -1.6, 4.5 } } }
elsewhere.move = function(_, now)
	return 0.3 * wave(now, 11), 0.5 * wave(now, 17), 0.1 * wave(now, 15, 1), 0, 0, 0
end
elsewhere.meshes = { ["Body_Secondary.HaloA"] = "HaloA", ["Body_Glow.HaloA"] = "HaloA" }

elsewhere.air = {
	-- The moon and the city shine into the air above the pane, and the three lamps in the knots of the arch.
	halo({ 8.8, -0.7, -3.4 }, "moon", 9, 0.82),
	halo({ -6, -0.2, 2 }, "night", 10, 0.72),
	halo({ -22.4, 3.2, -1 }, "violet", 5, 0.72),
	halo({ -20, 4.9, -10.2 }, "cyan", 2, 0.5),
	halo({ -3, 4.9, -12.1 }, "cyan", 2, 0.5),
	halo({ 13.6, 4.9, -8.6 }, "cyan", 2, 0.5),
	-- Stardust off the lancets and the broken panes.
	motes({ -15.8, -1, 10.2 }, "magenta", 1.1, { 1, 2.2 }, 24, "Bottom", { 0, 0, 0.6 }),
	motes({ -1.8, -1, 12.7 }, "cyan", 1.1, { 1, 2.2 }, 24, "Bottom", { 0, 0, 0.6 }),
	motes({ 13.4, -1, 14 }, "magenta", 1.1, { 1, 2.2 }, 24, "Bottom", { 0, 0, 0.6 }),
	motes({ 24, -1.8, 7 }, "cyan", 1.1, { 0.8, 2 }, 40, "Bottom", { 0, 0, 0.6 }),
}
-- What the rose window and the two vents under the notches draw down.
table.insert(elsewhere.air, puffs("Lift", { -22.4, -3.6, -1 }, "violet", 1.6, { 5, 8 }, 0.72, { 3, 5 }, 8, "Bottom"))
table.insert(
	elsewhere.air,
	puffs("Vent", { -13.2, -4.8, -0.4 }, "magenta", 1, { 2.2, 4.5 }, 0.72, { 2.5, 4 }, 6, "Bottom")
)
table.insert(
	elsewhere.air,
	puffs("Vent", { -0.2, -4.8, -0.2 }, "magenta", 1, { 2.2, 4.5 }, 0.72, { 2.5, 4 }, 6, "Bottom")
)

elsewhere.rings = {
	{
		at = { -22.4, 4.4, -1 },
		lean = { 0, 0 },
		color = "violet",
		radius = 3.6,
		wide = 0.45,
		streaks = 3,
		turns = 0.3,
		bright = 1.4,
		clear = 0.45,
		flat = true,
		light = true,
	},
}
elsewhere.lamps = {
	{ at = { -22.4, -4, -1 }, color = "magenta", reach = 10, bright = 1.2, beats = true },
	{ at = { 0, 5.5, -2 }, color = "violet", reach = 12, bright = 1, beats = false },
}
table.insert(list, elsewhere)

return list
