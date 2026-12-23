--!strict
-- The effects of the thrusters that were remade from the parts guide, in the format of `RemakeScenes`. The numbers are Claude's
-- choices, taken from the approved previews. The flame goes out of the back, and boosting adds the big flame of
-- `src/client/ThrusterFlames.luau`.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, still, wave, turns = SceneTools.scene, SceneTools.still, SceneTools.wave, SceneTools.turns
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs

-- A soft tongue of light from the bell to where the flame ends. The picture of the puff is thickest in its middle, and only the
-- first half of it is on the line, so it fades out toward the far end.
local function jet(
	mouth: number,
	finish: number,
	color: string,
	near: number,
	far: number,
	clear: number,
	bright: number
): ShowpieceKit.Line
	return {
		from = { 0, 0, finish },
		to = { 0, 0, mouth },
		color = color,
		wide = far,
		spreads = near,
		bright = bright,
		clear = { clear, clear },
		streaks = 0.5,
		speed = 0,
		picture = "Puff",
	}
end

-- Puffs of flame that shrink while they fly, on top of the steady tongue.
local function flame(
	name: string,
	at: number,
	color: string,
	size: { number },
	clear: number,
	speed: number
): ShowpieceKit.Air
	return {
		name = name,
		picture = "Puff",
		color = color,
		clear = clear,
		at = { 0, 0, at },
		rate = 11,
		lasts = { 0.6, 0.85 },
		size = size,
		speed = { speed * 0.85, speed },
		spread = 3,
		to = "Back",
		shines = true,
		covers = true,
		light = name == "Flame",
	}
end

-- Nitro Bottle: a tight blue flame with shock diamonds stands out of the bell, the cold neck smokes and the purge valve whiffs.
local street = scene(
	"StreetThruster",
	{
		hot = { 190, 225, 255 },
		core = { 38, 100, 255 },
		deep = { 74, 30, 220 },
		steam = { 222, 236, 250 },
	},
	still,
	function(now)
		return 0.92 + 0.08 * wave(now, 97)
	end
)
street.air = {
	flame("Flame", 10.2, "core", { 5.4, 1.4 }, 0.3, 19),
	flame("Haze", 10.6, "deep", { 6.2, 2.6 }, 0.55, 15),
	halo({ 0, 0, 10.2 }, "core", 10, 0.5),
	puffs("Frost", { 0, 2.8, 1.6 }, "steam", 2, { 1, 3 }, 0.62, { 0.7, 1.4 }, 30, "Back", { 0, -1.2, 0 }),
	puffs("Purge", { -3.9, -3.9, 6.5 }, "steam", 3.4, { 0.5, 2.8 }, 0.4, { 2, 3 }, 8, "Back", { -0.9, -0.9, 0 }),
}
-- The standing knots of a tuned bell.
for i = 1, 3 do
	table.insert(street.air, halo({ 0, 0, 9.6 + i * 2.4 }, "hot", 3.8 - i * 0.55, 0))
end
street.lines = {
	jet(9.4, 26, "deep", 8.5, 3.5, 0.25, 1.6),
	jet(9.4, 22, "core", 5.6, 1.6, 0.05, 2.4),
	jet(9.4, 17, "hot", 2.6, 0.6, 0.05, 2.2),
}
street.lamps = { { at = { 0, 0, 11.5 }, color = "core", reach = 16, bright = 4, beats = true } }

-- Warhorse: its neck plates lift and settle as it breathes, the bell pours fire, the two nostrils snort, and sparks fall.
local BREATH = 30
local warlord = scene("WarlordThruster", {
	hot = { 255, 214, 120 },
	warm = { 255, 132, 36 },
	core = { 232, 56, 8 },
	smoke = { 190, 178, 170 },
}, function(_, now)
	return 0, 0, 0.35 * wave(now, BREATH), 0, 0, 0
end, function(now)
	return 0.92 + 0.16 * wave(now, BREATH)
end)
warlord.bones = { Slide = { at = { 0, 0, 0 } } }
warlord.meshes = { ["Body_Primary.Slide"] = "Slide" }
warlord.air = {
	flame("Flame", 10, "warm", { 8.4, 2.6 }, 0.2, 18),
	flame("Ember", 10.4, "core", { 8.4, 3.4 }, 0.5, 14),
	halo({ 0, 0, 10 }, "warm", 11, 0.55),
	halo({ 0, 0, 8.6 }, "warm", 8, 0.1),
	halo({ 0, 0, 9 }, "hot", 4.6, 0.1),
	motes({ 0, -3, 10 }, "hot", 1.5, { 5, 9 }, 24, "Back", { 0, -4, 0 }),
}
-- The nostrils sit on the flanks and point out and back.
for _, side in { 1, -1 } do
	table.insert(
		warlord.air,
		puffs("Snort", { side * 5.3, 0, 4.9 }, "smoke", 1.3, { 0.8, 3.4 }, 0.45, { 2, 3 }, 10, "Back", {
			side * 1.1,
			0.4,
			0,
		})
	)
	table.insert(warlord.air, halo({ side * 5, 0, 4.6 }, "warm", 2.4, 0.35))
end
-- The mane: tongues of fire that stream back from both ridges and ride on the neck plates.
local mane: { ShowpieceKit.Band } = {}
warlord.bands = mane
for _, side in { 1, -1 } do
	for i = 0, 3 do
		local height, z = side * (4.2 + 0.5 * i), -4.4 + 2.2 * i
		table.insert(mane, {
			name = "Mane",
			color = if i % 2 == 0 then "warm" else "hot",
			from = { 0, height, z },
			to = { 0, height + side * 0.3, z + 5 },
			out = { 0, side * 0.5, 1.8 },
			into = { 0, 0, 1.8 },
			wide = { 0.45, 0.05 },
			clear = { 0.35, 1 },
			dots = 2,
			runs = 0.6,
			bright = 1.6,
			shines = 0.8,
			on = "Slide",
			light = i == 1,
		})
	end
end
warlord.lines = {
	jet(9, 24, "core", 9.4, 3.6, 0.2, 1.7),
	jet(9, 20, "warm", 6.6, 1.8, 0.05, 2.2),
	jet(9, 15.5, "hot", 3.2, 0.6, 0.05, 2),
}
warlord.lamps = { { at = { 0, 0, 11.5 }, color = "warm", reach = 16, bright = 4.5, beats = true } }

-- Falling Star: the meteorite turns in its iron claw (HaloA), the heat in its cracks throbs, and one thick tail of fire with
-- embers and smoke blows out of the iron bell.
local STAR = { 0, 0, -1.1 }
local extinction = scene("ExtinctionThruster", {
	hot = { 255, 226, 170 },
	warm = { 255, 128, 28 },
	core = { 214, 52, 6 },
	smoke = { 82, 66, 60 },
}, function(_, now)
	return 0, 0, 0, 0, 0, turns(now, 4)
end, function(now)
	return 0.96 + 0.1 * wave(now, 25) + 0.04 * wave(now, 131, 1)
end)
extinction.bones = { HaloA = { at = STAR } }
extinction.meshes = { ["Body_Hardware.HaloA"] = "HaloA" }
extinction.air = {
	flame("Flame", 10, "warm", { 8, 3 }, 0.3, 19),
	flame("Ember", 11, "core", { 9, 5 }, 0.5, 16),
	halo(STAR, "warm", 10, 0.74),
	halo({ 0, 0, 10 }, "warm", 7, 0.5),
	motes({ 0, 0, 10 }, "hot", 3.6, { 7, 12 }, 20, "Back"),
	puffs("Smoke", { 0, 0, 24 }, "smoke", 1.6, { 3, 7 }, 0.65, { 3, 5 }, 12, "Back"),
}
extinction.lines = {
	jet(9, 33, "core", 8.4, 4.5, 0.2, 1.6),
	jet(9, 27, "warm", 6.2, 2, 0.05, 2),
	jet(9, 19, "hot", 3, 0.6, 0.05, 2),
}
extinction.lamps = {
	{ at = STAR, color = "warm", reach = 10, bright = 2, beats = true },
	{ at = { 0, 0, 11.5 }, color = "warm", reach = 16, bright = 4, beats = true },
}

-- Volcano Vent: fire out of the crater, ash that rolls off behind it, embers, steam from the three side vents, and the crust
-- that floats on the lava lake (Slide) rises and falls.
local volcano = scene("ColossusThruster", {
	hot = { 255, 210, 110 },
	warm = { 255, 116, 24 },
	core = { 206, 40, 6 },
	ash = { 74, 62, 58 },
	steam = { 220, 208, 172 },
}, function(_, now)
	return 0, 0, 0.14 * wave(now, 37), 0, 0, 0
end, function(now)
	return 0.94 + 0.12 * wave(now, 37) + 0.04 * wave(now, 143, 1)
end)
volcano.bones = { Slide = { at = { 0, 0, 0 } } }
volcano.meshes = { ["Body_Secondary.Slide"] = "Slide" }
volcano.air = {
	flame("Flame", 9.4, "warm", { 8.6, 3 }, 0.25, 16),
	flame("Ember", 9.8, "core", { 9.6, 4.6 }, 0.5, 13),
	halo({ 0, 0, 9.4 }, "warm", 10, 0.55),
	motes({ 0, 0, 10 }, "hot", 2.4, { 6, 11 }, 32, "Back", { 0, -3, 0 }),
	puffs("Ash", { 0, 0, 19 }, "ash", 2, { 3, 8 }, 0.35, { 2.5, 4.5 }, 18, "Back", { 0, 1.2, 0 }),
}
for _, vent in { { -2.7, 4.1, 5.5 }, { -1.6, -3.6, 1.1 }, { 4, 0.6, -2.4 } } do
	table.insert(
		volcano.air,
		puffs("Steam", vent, "steam", 0.8, { 0.5, 2.2 }, 0.62, { 0.7, 1.4 }, 20, "Back", { 0, 0.8, 0 })
	)
end
volcano.lines = {
	jet(8.5, 25, "core", 9.4, 4.4, 0.2, 1.6),
	jet(8.5, 20, "warm", 6.8, 2.2, 0.05, 2),
	jet(8.5, 15, "hot", 3.2, 0.8, 0.05, 1.9),
}
volcano.lamps = { { at = { 0, 0, 11.5 }, color = "warm", reach = 16, bright = 4.5, beats = true } }

-- Afterburner: one soft flame cone, rose outside and pale gold in its heart, stands out of the iris. The petals and their ring
-- (Slide) push out and draw back like a breath.
local BURN = 27
local military = scene("MilitaryThruster", {
	hot = { 255, 226, 176 },
	warm = { 255, 128, 74 },
	core = { 166, 56, 232 },
	smoke = { 150, 130, 132 },
}, function(_, now)
	return 0, 0, 0.35 * wave(now, BURN), 0, 0, 0
end, function(now)
	return 0.94 + 0.08 * wave(now, BURN) + 0.04 * wave(now, 151, 1)
end)
military.bones = { Slide = { at = { 0, 0, 0 } } }
military.meshes = { ["Body_Secondary.Slide"] = "Slide" }
military.air = {
	flame("Flame", 9.4, "warm", { 11.5, 3.4 }, 0.45, 18),
	flame("Ember", 9.8, "core", { 13, 7 }, 0.7, 14),
	halo({ 0, 0, 10.2 }, "warm", 12, 0.5),
	motes({ 0, 0, 10 }, "hot", 5, { 10, 19 }, 30, "Back"),
	puffs("Heat", { 0, 0, 22 }, "smoke", 1.2, { 3, 8 }, 0.8, { 3, 5 }, 10, "Back"),
}
military.lines = {
	jet(8, 27, "core", 13.5, 6, 0.5, 1.4),
	jet(8, 22, "warm", 9.6, 3, 0.1, 2.1),
	jet(8, 17, "hot", 4.6, 1, 0.05, 2.2),
}
military.lamps = { { at = { 0, 0, 11.5 }, color = "warm", reach = 16, bright = 4, beats = true } }

-- Welding Tank: a needle of blue-white gas stands out of the cutting nozzle, molten drops fall from its lip, and a thin smoke
-- trails off where the needle ends.
local salvage = scene(
	"SalvageThruster",
	{
		hot = { 215, 238, 255 },
		core = { 50, 140, 255 },
		deep = { 46, 42, 214 },
		spark = { 255, 158, 48 },
		smoke = { 128, 140, 156 },
	},
	still,
	function(now)
		return 0.93 + 0.07 * wave(now, 113) + 0.03 * wave(now, 271, 1)
	end
)
local drips = motes({ 0, -3.6, 10 }, "spark", 12, { 3, 7 }, 28, "Back", { 0, -15, 0 })
drips.lasts, drips.size = { 0.7, 1.2 }, { 0.5, 0.2 }
salvage.air = {
	halo({ 0, 0, 9.4 }, "core", 6.5, 0.55),
	halo({ 0, 0, 9 }, "hot", 2.8, 0.15),
	drips,
	puffs("Smoke", { 0, 0, 20 }, "smoke", 1.2, { 1, 4 }, 0.7, { 2, 3 }, 10, "Back", { 0, 1.2, 0 }),
}
salvage.lines = {
	jet(8.8, 29, "deep", 4, 1.4, 0.15, 2),
	jet(8.8, 23, "core", 2.6, 0.6, 0.02, 2.6),
	jet(8.8, 17, "hot", 1.2, 0.3, 0, 2.4),
}
salvage.lamps = { { at = { 0, 0, 11.5 }, color = "core", reach = 15, bright = 3.5, beats = true } }

-- Sprint Burner: a glow walks along the bent pipe from the chamber round the bend to the mouth, and the fire leaves the back.
local riot = scene(
	"RiotThruster",
	{
		hot = { 255, 232, 176 },
		warm = { 255, 130, 34 },
		core = { 214, 40, 22 },
	},
	still,
	function(now)
		return 0.92 + 0.1 * wave(now, 79) + 0.03 * wave(now, 241, 1)
	end
)
local burn = flame("Flame", 10, "warm", { 6.6, 2.2 }, 0.35, 17)
burn.at = { 0, -0.6, 10 }
local sparks = motes({ 0, -0.6, 10 }, "hot", 2.5, { 8, 13 }, 16, "Back")
sparks.size = { 0.45, 0.2 }
riot.air = {
	burn,
	halo({ 0, -0.6, 9.6 }, "warm", 8, 0.6),
	halo({ 0, -0.6, 8.8 }, "hot", 3.6, 0.35),
	sparks,
}
local walk: { ShowpieceKit.Band } = {}
riot.bands = walk
for _, side in { 2.5, -2.5 } do
	-- Round the bend on the chamber's side of the pipe, then down the long leg to the mouth.
	for _, leg in
		{
			{ from = { side, 3.5, -1 }, to = { side, 0.2, -4.6 }, out = { 0, 0, -5 }, into = { 0, 0, 4 } },
			{ from = { side, 0.2, -4.6 }, to = { side, 0.2, 6 }, out = { 0, 0, 3 }, into = { 0, 0, 3 } },
		}
	do
		table.insert(walk, {
			name = "Walk",
			color = "hot",
			from = leg.from,
			to = leg.to,
			out = leg.out,
			into = leg.into,
			wide = { 2.6, 2.6 },
			clear = { 0.3, 0.3 },
			dots = 1,
			runs = 0.6,
			bright = 1.8,
			shines = 1,
			light = true,
		})
	end
end
local burning: { ShowpieceKit.Line } = {
	jet(9.4, 23, "core", 7, 3, 0.35, 1.5),
	jet(9.4, 19, "warm", 4.6, 1.6, 0.15, 2),
	jet(9.4, 14.5, "hot", 2.4, 0.6, 0.1, 1.8),
}
riot.lines = burning
for _, line in burning do
	line.from[2], line.to[2] = -0.6, -0.6
end
riot.lamps = { { at = { 0, -0.6, 11.5 }, color = "warm", reach = 16, bright = 4, beats = true } }

-- Siege Rocket: black powder burns white-yellow in the clay nozzle, thick smoke rolls off, the fuse sputters and the nozzle
-- (Slide) rides in and out on its sprung tie rods.
local RIDE = 40
local siege = scene("SiegeThruster", {
	hot = { 255, 232, 150 },
	warm = { 255, 156, 30 },
	core = { 220, 72, 6 },
	smoke = { 196, 184, 168 },
}, function(_, now)
	return 0, 0, 0.22 * wave(now, RIDE), 0, 0, 0
end, function(now)
	return 0.93 + 0.1 * wave(now, RIDE) + 0.03 * wave(now, 149, 1)
end)
siege.bones = { Slide = { at = { 0, 0, 0 } } }
siege.meshes = { ["Body_Accent.Slide"] = "Slide" }
siege.air = {
	flame("Flame", 10.2, "warm", { 7.6, 2.4 }, 0.35, 18),
	halo({ 0, 0, 10.4 }, "warm", 7, 0.65),
	motes({ 0, 0, 10 }, "hot", 1.5, { 7, 12 }, 22, "Back", { 0, -4, 0 }),
	motes({ -2.1, -3.9, 4.3 }, "hot", 1.2, { 1, 2.5 }, 90, "Back", { 0, 2, 0 }),
	puffs("Smoke", { 0, 0, 19 }, "smoke", 2, { 3, 8 }, 0.45, { 3, 5 }, 14, "Back", { 0, 1.2, 0 }),
}
siege.lines = {
	jet(9.4, 25, "core", 8.6, 4, 0.3, 1.5),
	jet(9.4, 20, "warm", 6, 2, 0.1, 1.9),
	jet(9.4, 14.5, "hot", 2.6, 0.6, 0.1, 1.6),
}
siege.lamps = { { at = { 0, 0, 11.5 }, color = "warm", reach = 16, bright = 3.5, beats = true } }

-- Eruption: the loose turbine wheel (HaloA) and the loose nozzle (HaloB) turn against each other around the twister of pink
-- and yellow fire.
local eruption = scene("CataclysmThruster", {
	hot = { 255, 222, 80 },
	warm = { 255, 70, 120 },
	core = { 150, 16, 140 },
	smoke = { 104, 62, 96 },
}, function(name, now)
	return 0, 0, 0, 0, 0, turns(now, if name == "HaloA" then 4 else -3)
end, function(now)
	return 0.93 + 0.09 * wave(now, 40) + 0.04 * wave(now, 133, 1)
end)
eruption.bones = { HaloA = { at = { 0, 0, 2.6 } }, HaloB = { at = { 0, 0, 7.8 } } }
eruption.burns = "warm"
eruption.meshes = { ["Body_Accent.HaloA"] = "HaloA", ["Body_Primary.HaloB"] = "HaloB" }
eruption.air = {
	flame("Flame", 10, "warm", { 7.4, 2.4 }, 0.4, 18),
	halo({ 0, 0, 9 }, "warm", 7, 0.68),
	motes({ 0, 0, 9 }, "hot", 3, { 6, 11 }, 30, "Back"),
	puffs("Smoke", { 0, 0, 22 }, "smoke", 1.4, { 3, 8 }, 0.55, { 3, 5 }, 12, "Back"),
}
eruption.lines = {
	jet(8.5, 26, "core", 8.8, 4, 0.3, 1.6),
	jet(8.5, 20, "warm", 5.4, 1.8, 0.1, 2),
	jet(8.5, 14.5, "hot", 2.2, 0.6, 0.1, 1.9),
}
eruption.lamps = { { at = { 0, 0, 11.5 }, color = "warm", reach = 16, bright = 4, beats = true } }

return { street, warlord, extinction, military, volcano, salvage, riot, siege, eruption }
