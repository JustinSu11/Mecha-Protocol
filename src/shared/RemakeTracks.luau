--!strict
-- The effects of the tracks that were remade from the parts guide, in the format of `RemakeScenes`. The belt and the wheels run with
-- the ground (`src/client/Walk.luau`), so nothing here drives them. The numbers are Claude's choices, taken from the previews.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, still, wave, turns = SceneTools.scene, SceneTools.still, SceneTools.wave, SceneTools.turns
local halo, motes, puffs, ray = SceneTools.halo, SceneTools.motes, SceneTools.puffs, SceneTools.ray

-- Salvage: a blowlamp keeps the engine's bulb red-hot in the middle, and the stack puffs.
local engine = scene(
	"SalvageTrack",
	{ hot = { 255, 224, 176 }, warm = { 255, 122, 44 }, core = { 84, 140, 255 }, smoke = { 126, 118, 112 } },
	still,
	function(now)
		return 0.95 + 0.1 * wave(now, 108) + 0.04 * wave(now, 251, 1)
	end
)
engine.air = {
	halo({ 4.8, 1.1, -3.6 }, "warm", 6.4, 0.45),
	halo({ -4.8, 1.1, -3.6 }, "warm", 6.4, 0.45),
	halo({ 0, 0.5, -6.2 }, "core", 2.4, 0.2),
	halo({ 5.4, 7.4, -16 }, "hot", 3, 0.4),
	halo({ -5.4, 7.4, -16 }, "hot", 3, 0.4),
	halo({ 0, 10.2, -11.9 }, "warm", 2.4, 0.4),
	puffs("Stack", { 0, 10.4, -11.9 }, "smoke", 3.4, { 1.6, 6 }, 0.35, { 1.6, 2.6 }, 9, "Top", { 0, 0, 0.8 }),
	motes({ 0, 0.6, -6 }, "warm", 3, { 1, 3 }, 60, "Top", { 0, -1.6, 0 }),
}
engine.lamps = { { at = { 0, 1.6, -3.6 }, color = "warm", reach = 18, bright = 4, beats = true } }

-- Military: a blue turbine behind the round port in each flank, and hot exhaust out of the back.
local turbine = scene(
	"MilitaryTrack",
	{ hot = { 214, 244, 255 }, warm = { 255, 134, 60 }, core = { 50, 150, 255 }, smoke = { 92, 94, 98 } },
	still,
	function(now)
		return 0.95 + 0.06 * wave(now, 48) + 0.03 * wave(now, 190)
	end
)
turbine.air = {
	halo({ 7.4, 4.55, 1 }, "core", 7, 0.45),
	halo({ -7.4, 4.55, 1 }, "core", 7, 0.45),
	halo({ 6.7, 4.55, 1 }, "hot", 2.6, 0.2),
	halo({ -6.7, 4.55, 1 }, "hot", 2.6, 0.2),
	halo({ 3.85, 5.6, -19.7 }, "hot", 2.4, 0.4),
	halo({ -3.85, 5.6, -19.7 }, "hot", 2.4, 0.4),
}
for _, x in { -2.5, 2.5 } do
	table.insert(turbine.air, {
		name = "Jet",
		picture = "Puff",
		color = "warm",
		clear = 0.35,
		at = { x, 4.2, 22 },
		rate = 9,
		lasts = { 0.4, 0.6 },
		size = { 2.4, 3.6 },
		speed = { 7, 9 },
		spread = 6,
		to = "Back",
		shines = true,
		covers = true,
		light = true,
	})
	table.insert(
		turbine.air,
		puffs("Exhaust", { x, 4.4, 25 }, "smoke", 1.8, { 2.4, 6 }, 0.6, { 2, 3 }, 12, "Back", { 0, 0.9, 0 })
	)
end
turbine.lamps = {
	{ at = { 7.6, 4.55, 1 }, color = "core", reach = 12, bright = 2, beats = true },
	{ at = { -7.6, 4.55, 1 }, color = "core", reach = 12, bright = 2, beats = true },
}

-- Siege: fire behind the round grates in the middle, lamp light in the slits of the turrets, and steam.
local fortress = scene(
	"SiegeTrack",
	{ hot = { 255, 220, 150 }, warm = { 255, 136, 40 }, smoke = { 88, 84, 86 }, steam = { 214, 216, 222 } },
	still,
	function(now)
		return 0.94 + 0.08 * wave(now, 83) + 0.05 * wave(now, 197, 2)
	end
)
fortress.air = {
	halo({ 6.2, 2.3, 0 }, "warm", 7, 0.45),
	halo({ -6.2, 2.3, 0 }, "warm", 7, 0.45),
	halo({ 0, 7.8, -20.2 }, "hot", 3.4, 0.3),
	puffs("Stack", { 0, 10.2, -13.6 }, "smoke", 2.6, { 1.8, 6 }, 0.45, { 1.6, 2.6 }, 8, "Top", { 0, 0, 0.8 }),
	puffs("Valve", { 0, 8.3, 6.4 }, "steam", 1.6, { 0.8, 3 }, 0.5, { 1.6, 2.6 }, 7, "Top", { 0, 0, 0.9 }),
	motes({ 6, 1.4, 0 }, "warm", 0.6, { 0.6, 1.6 }, 50, "Top"),
	motes({ -6, 1.4, 0 }, "warm", 0.6, { 0.6, 1.6 }, 50, "Top"),
}
for _, x in { -4.5, 4.5 } do
	table.insert(
		fortress.air,
		puffs("Dust", { x, -7.5, 23.5 }, "smoke", 1.4, { 2.5, 8 }, 0.45, { 2, 3.5 }, 40, "Back", { 0, 0.6, 0 })
	)
end
for _, x in { -6.6, 6.6 } do
	for _, z in { -14.1, 14.1 } do
		table.insert(fortress.air, halo({ x, 2.95, z }, "warm", 7, 0.78))
	end
end
fortress.lamps = {
	{ at = { 7.6, 2.3, 0 }, color = "warm", reach = 13, bright = 2.5, beats = true },
	{ at = { -7.6, 2.3, 0 }, color = "warm", reach = 13, bright = 2.5, beats = true },
}

-- Warlord: a heart of green fire beats in its ribs, the boar breathes, and smoke with embers trails off the standards.
-- One heartbeat is two knocks.
local BEATS = 75
local function knock(now: number): number
	local at = now * BEATS / 120 % 1
	return math.exp(-((at - 0.14) / 0.07) ^ 2) + 0.6 * math.exp(-((at - 0.36) / 0.08) ^ 2)
end
local boar = scene(
	"WarlordTrack",
	{ hot = { 226, 255, 170 }, warm = { 140, 240, 60 }, core = { 60, 200, 30 }, smoke = { 62, 82, 62 } },
	function(_, now)
		return 0, 0, 0, -0.045 + 0.035 * math.sin(turns(now, 37)), 0, 0
	end,
	function(now)
		return 0.82 + 0.3 * knock(now)
	end
)
boar.bones = { LawA = { at = { 0, 5.2, -12.2 } } }
boar.meshes = { ["Body_Secondary.LawA"] = "LawA" }
boar.air = {
	halo({ 4.4, 0.05, 0 }, "core", 9, 0.5),
	halo({ -4.4, 0.05, 0 }, "core", 9, 0.5),
	halo({ 7.2, 7.25, -13.4 }, "hot", 2.6, 0.2),
	halo({ -7.2, 7.25, -13.4 }, "hot", 2.6, 0.2),
	{
		name = "Breath",
		picture = "Puff",
		color = "warm",
		clear = 0.55,
		at = { 0, 3.6, -22.4 },
		rate = 5,
		lasts = { 1.1, 1.5 },
		size = { 1.2, 4 },
		speed = { 2.4, 3.6 },
		spread = 12,
		pull = { 0, 1.6, 0 },
		to = "Front",
		shines = true,
		covers = true,
	},
	motes({ 0, 1, 0 }, "warm", 2, { 1, 2.4 }, 70, "Top"),
}
for _, x in { -5, 5 } do
	table.insert(
		boar.air,
		puffs("Smoke", { x, 8, 19.5 }, "smoke", 2, { 2.2, 6 }, 0.35, { 2, 3 }, 9, "Back", { 0, 0.8, 0 })
	)
	table.insert(boar.air, motes({ x, 8, 19.5 }, "hot", 0.9, { 2, 3 }, 14, "Back", { 0, 0.7, 0 }))
end
boar.lamps = {
	{ at = { 6.4, 0.6, 0 }, color = "core", reach = 14, bright = 3, beats = true },
	{ at = { -6.4, 0.6, 0 }, color = "core", reach = 14, bright = 3, beats = true },
}

-- Colossus: cold light wells out of the great crystal in the middle of its glacier, fog pours down its sides, snow falls and the beacon turns.
local groomer = scene(
	"ColossusTrack",
	{ hot = { 214, 242, 255 }, core = { 36, 120, 255 }, warm = { 255, 170, 60 }, fog = { 196, 220, 240 } },
	still,
	function(now)
		return 0.92 + 0.1 * wave(now, 34)
	end
)
groomer.air = {
	-- thin, so that the facets of the crystal stay in sight
	halo({ 5.8, 4.7, 3.8 }, "core", 8, 0.66),
	halo({ -5.8, 4.7, 3.8 }, "core", 8, 0.66),
	halo({ -2.6, 9.3, -8.8 }, "warm", 3.4, 0.25),
	halo({ 1.8, 8.9, -16.1 }, "hot", 2, 0.55),
	halo({ -1.8, 8.9, -16.1 }, "hot", 2, 0.55),
}
for _, x in { -5.6, 5.6 } do
	for _, z in { 17, 4 } do
		table.insert(
			groomer.air,
			puffs("Fog", { x, 3, z }, "fog", 0.9, { 1.8, 5.5 }, 0.62, { 0.6, 1.2 }, 14, "Bottom", { 0, -0.6, 0 })
		)
	end
end
-- Snow that the belt throws up behind it.
for _, x in { -4, 4 } do
	table.insert(
		groomer.air,
		puffs("Spray", { x, -7, 24 }, "hot", 1.5, { 2, 7 }, 0.3, { 4, 7 }, 30, "Back", { 0, -1.5, 0 })
	)
end
table.insert(groomer.air, motes({ 0, -6.5, 24 }, "hot", 1.5, { 5, 10 }, 40, "Back", { 0, -5, 0 }))
groomer.lamps = {
	{ at = { 7.4, 3.8, 3.9 }, color = "core", reach = 15, bright = 3, beats = true },
	{ at = { -7.4, 3.8, 3.9 }, color = "core", reach = 15, bright = 3, beats = true },
	{ at = { 8, -5, -8 }, color = "core", reach = 16, bright = 5, beats = true, to = "Bottom", wide = 160 },
	{ at = { -8, -5, -8 }, color = "core", reach = 16, bright = 5, beats = true, to = "Bottom", wide = 160 },
	{ at = { 8, -5, 10 }, color = "core", reach = 16, bright = 5, beats = true, to = "Bottom", wide = 160 },
	{ at = { -8, -5, 10 }, color = "core", reach = 16, bright = 5, beats = true, to = "Bottom", wide = 160 },
}

-- God: lamps shine in the prayer wheels, the shrines glow, and incense winds up at both ends.
local temple = scene(
	"GodTrack",
	{ hot = { 214, 255, 238 }, core = { 60, 236, 184 }, warm = { 255, 204, 110 }, smoke = { 168, 224, 206 } },
	still,
	function(now)
		return 0.95 + 0.07 * wave(now, 30) + 0.02 * wave(now, 130)
	end
)
temple.air = {
	motes({ 0, -2, 0 }, "hot", 1.4, { 0.8, 2 }, 80, "Top"),
	motes({ 0, 4, 8 }, "warm", 1.4, { 0.8, 2 }, 80, "Top"),
}
for _, z in { -10.4, -3.5, 3.5, 10.4 } do
	for _, x in { -5.4, 5.4 } do
		table.insert(temple.air, halo({ x, -4.6, z }, "core", 5.6, 0.55))
	end
end
for _, z in { -20.6, 20.6 } do
	table.insert(
		temple.air,
		puffs("Incense", { 0, 3, z }, "smoke", 1.6, { 0.8, 4 }, 0.5, { 1.8, 2.6 }, 5, "Top", { 0, 0, 0.7 })
	)
end
temple.lines = {
	ray({ 0, 3, -20.6 }, { 0.8, 12, -18.6 }, "core", 1.2, 0.35),
	ray({ 0, 3, 20.6 }, { 0.8, 12, 23 }, "core", 1.2, 0.35),
}
temple.lamps = {
	{ at = { 7.4, -4.2, 0 }, color = "core", reach = 17, bright = 2.5, beats = true },
	{ at = { -7.4, -4.2, 0 }, color = "core", reach = 17, bright = 2.5, beats = true },
}

-- Junk, the scrapped dozer: the rockers bob over the glowing fire ports, the stacks puff black smoke and the beacon flashes.
local dozer = scene("JunkTrack", {
	hot = { 255, 216, 120 },
	warm = { 255, 160, 20 },
	fire = { 255, 80, 14 },
	smoke = { 92, 84, 78 },
	dust = { 156, 128, 96 },
}, function(_, now)
	return 0, 0.3 * wave(now, 36), 0, 0, 0, 0
end, function(now)
	return 0.95 + 0.1 * wave(now, 66) + 0.06 * wave(now, 197, 1)
end)
dozer.bones = { Slide = { at = { 0, 0.85, 0 } } }
dozer.meshes = { ["Body_Detail.Slide"] = "Slide" }
local flash = halo({ 1.2, 8.8, -10.6 }, "warm", 6, 0.45)
flash.rate, flash.lasts = 4, { 0.6, 0.6 }
flash.isOut = function(now: number)
	return now % 1.2 < 0.6
end
dozer.air = {
	flash,
	halo({ 3.9, 7.4, -14.2 }, "hot", 2.6, 0.4),
	halo({ -3.9, 7.4, -14.2 }, "hot", 2.6, 0.4),
	motes({ 6.3, 9.4, 11.8 }, "warm", 1, { 2, 3.4 }, 20, "Top"),
	motes({ -6.3, 9.4, 11.8 }, "warm", 1, { 2, 3.4 }, 20, "Top"),
}
for _, x in { -6.2, 6.2 } do
	table.insert(
		dozer.air,
		puffs("Stack", { x, 9.2, 11.8 }, "smoke", 2, { 2.2, 7 }, 0.1, { 2, 3 }, 10, "Top", { 0, 0, 0.8 })
	)
	-- two over the six ports
	for _, z in { -3.6, 4.6 } do
		table.insert(dozer.air, halo({ x, -4.2, z }, "fire", 4.6, 0.62))
	end
	table.insert(
		dozer.air,
		puffs("Dust", { x * 0.8, -10.6, 19 }, "dust", 1, { 3.4, 8.5 }, 0.35, { 1.4, 2.6 }, 50, "Back", { 0, 0.6, 0 })
	)
end
dozer.lamps = {
	{ at = { 7.4, -4.2, 0 }, color = "fire", reach = 14, bright = 3, beats = true },
	{ at = { -7.4, -4.2, 0 }, color = "fire", reach = 14, bright = 3, beats = true },
}

-- Riot, the police water track: the tank glows blue, the red and blue lights swell in turn and the nozzles wet the road.
local police = scene(
	"RiotTrack",
	{
		water = { 30, 176, 255 },
		red = { 255, 30, 30 },
		blue = { 30, 100, 255 },
		white = { 235, 244, 255 },
		spray = { 176, 220, 250 },
	},
	still,
	function(now)
		return 0.94 + 0.07 * wave(now, 36)
	end
)
police.air = {
	halo({ 3.5, 2.9, -22.6 }, "white", 2.6, 0.45),
	halo({ -3.5, 2.9, -22.6 }, "white", 2.6, 0.45),
}
for _, x in { -6, 6 } do
	for _, z in { 7.3, -1.3 } do
		table.insert(police.air, halo({ x, 4.4, z }, "water", 6.5, 0.76))
	end
end
-- The blocks of one color flash while the blocks between them are dark: each side of the bar has two of each.
local function isFirst(now: number): boolean
	return now % 1.6 < 0.8
end
for _, x in { -6.2, 6.2 } do
	for i, z in { 9.2, -2.2, 3.5, -7.9 } do
		local light = halo({ x, 8.8, z }, if i % 2 == 1 then "red" else "blue", 4.2, 0.35)
		light.rate, light.lasts = 2.5, { 0.8, 0.8 }
		light.isOut = if i <= 2
			then isFirst
			else function(now)
				return not isFirst(now)
			end
		table.insert(police.air, light)
	end
end
for _, x in { -4.4, 4.4 } do
	table.insert(
		police.air,
		puffs("Spray", { x, -0.8, -23.4 }, "spray", 2, { 1.2, 4.5 }, 0.45, { 3, 4.5 }, 24, "Front", { 0, -3.5, 0 })
	)
end
police.lamps = {
	{ at = { 7.4, -2, 3 }, color = "water", reach = 14, bright = 2.5, beats = true },
	{ at = { -7.4, -2, 3 }, color = "water", reach = 14, bright = 2.5, beats = true },
}

-- Street, the road paver: blue gas burns under its screed, the asphalt steams, the auger turns and the nozzles spray lime paint.
local paver = scene("StreetTrack", {
	blue = { 40, 140, 255 },
	hot = { 255, 130, 30 },
	lime = { 160, 255, 30 },
	steam = { 206, 200, 196 },
	smoke = { 112, 106, 108 },
}, function(_, now)
	return 0, 0, 0, -turns(now, 4), 0, 0
end, function(now)
	return 0.95 + 0.08 * wave(now, 72) + 0.04 * wave(now, 190, 1)
end)
paver.bones = { LawA = { at = { 0, -4.56, 21.07 } } }
paver.meshes = { ["Body_Accent.LawA"] = "LawA" }
paver.air = {
	halo({ 6.4, -8.4, 19.6 }, "blue", 5.5, 0.45),
	halo({ -6.4, -8.4, 19.6 }, "blue", 5.5, 0.45),
	halo({ 0, 5.8, -12.2 }, "hot", 6.5, 0.7),
	puffs("Stack", { 0, 9, 10.3 }, "smoke", 1.2, { 1, 4 }, 0.55, { 1.6, 2.4 }, 9, "Top", { 0, 0, 0.6 }),
	puffs("Steam", { 0, 5.8, -12.2 }, "steam", 1.2, { 2, 5.5 }, 0.7, { 1, 1.8 }, 30, "Top", { 0, 0.5, 0 }),
}
for _, x in { -2.9, 2.9 } do
	table.insert(paver.air, {
		name = "Paint",
		picture = "Puff",
		color = "lime",
		clear = 0.3,
		at = { x, -6.8, 22.7 },
		rate = 6,
		lasts = { 0.4, 0.5 },
		size = { 0.9, 2.4 },
		speed = { 5, 6 },
		spread = 8,
		to = "Bottom",
		shines = true,
		covers = true,
	})
end
paver.lamps = { { at = { 7, -7.5, 19.6 }, color = "blue", reach = 14, bright = 3, beats = true } }

-- Cataclysm, the broken borer: ocher light beats in the split between the cutterheads, and the loose stones see-saw and hop.
local grinder = scene(
	"CataclysmTrack",
	{ hot = { 255, 200, 90 }, warm = { 255, 140, 24 }, dust = { 164, 128, 92 } },
	function(_, now)
		return 0, 0.4 * wave(now, 30), 0, 0.045 * wave(now, 21), 0, 0
	end,
	function(now)
		return 0.92 + 0.14 * wave(now, 44) + 0.06 * wave(now, 131, 2)
	end
)
grinder.bones = { LawA = { at = { 0, 4.93, 0 } } }
grinder.meshes = { ["Body_Secondary.LawA"] = "LawA" }
grinder.air = {
	motes({ 0, 2, 0 }, "hot", 1.5, { 1, 2.4 }, 60, "Top"),
	puffs("Dust", { 0, -8.4, 22 }, "dust", 2.4, { 2, 6 }, 0.45, { 2, 3.2 }, 45, "Back", { 0, 0.6, 0 }),
}
for _, x in { -5.4, 5.4 } do
	for _, z in { -6, 6 } do
		table.insert(grinder.air, halo({ x, -2.4, z }, "warm", 5.5, 0.72))
	end
end
grinder.lamps = { { at = { 7.6, -2.4, 0 }, color = "warm", reach = 17, bright = 3, beats = true } }

-- Extinction, the march of the frozen mammoth: cold light stands behind it, its breath smokes, snow sprays off the belts and the
-- black armor rises and sinks over its back.
local march = scene(
	"ExtinctionTrack",
	{ hot = { 224, 244, 255 }, core = { 60, 150, 255 }, warm = { 150, 208, 255 }, snow = { 206, 224, 244 } },
	function(_, now)
		return 0, 0.3 * wave(now, 17), 0, 0, 0, 0
	end,
	function(now)
		return 0.94 + 0.08 * wave(now, 24)
	end
)
march.bones = { LawA = { at = { 0, 4, 0 } } }
march.meshes = { ["Body_Primary.LawA"] = "LawA" }
march.air = {
	puffs("Breath", { 0, -4.2, -22.4 }, "snow", 1, { 1, 3.5 }, 0.6, { 1.6, 2.6 }, 12, "Front", { 0, 0.6, 0 }),
	motes({ 0, 8, 6 }, "hot", 0.6, { 0.6, 1.6 }, 80, "Top", { 0, -0.8, 0 }),
}
for _, x in { -5.6, 5.6 } do
	table.insert(march.air, halo({ x, -7, -5 }, "core", 6, 0.7))
	table.insert(march.air, halo({ x, -7, 8 }, "core", 6, 0.7))
	table.insert(march.air, halo({ x * 0.4, 5.5, 4 }, "warm", 8, 0.72))
	table.insert(
		march.air,
		puffs("Snow", { x * 0.7, -8.6, 20 }, "snow", 0.9, { 2, 6 }, 0.45, { 2, 3.5 }, 40, "Back", { 0, 0.6, 0 })
	)
end
march.lamps = {
	{ at = { 7.6, -5, 0 }, color = "core", reach = 15, bright = 2.5, beats = true },
	{ at = { -7.6, -5, 0 }, color = "core", reach = 15, bright = 2.5, beats = true },
}

-- Forbidden, the scorched path: the small sun burns blue-white in the loop, its two orbit rings turn slowly, the dead moons sail
-- up and down and embers rise from the burnt horizon.
local world = scene(
	"ForbiddenTrack",
	{ hot = { 214, 242, 255 }, core = { 40, 130, 255 }, warm = { 255, 128, 36 }, smoke = { 116, 92, 90 } },
	function(name, now)
		if name == "HaloA" then
			return 0, 0, 0, turns(now, 2), 0, 0
		end
		return 0, 0.35 * wave(now, 15), 0, 0, 0, 0
	end,
	function(now)
		return 0.95 + 0.07 * wave(now, 30) + 0.03 * wave(now, 130)
	end
)
world.bones = { HaloA = { at = { 0, -2.07, 0 } }, HaloB = { at = { 0, 7, 0 } } }
world.meshes = { ["Body_Accent.HaloA"] = "HaloA", ["Body_Secondary.HaloB"] = "HaloB" }
world.air = {
	halo({ 2.6, -2.07, 0 }, "core", 10, 0.6),
	halo({ -2.6, -2.07, 0 }, "core", 10, 0.6),
	halo({ 4, -2.07, 0 }, "hot", 3.6, 0.45),
	halo({ -4, -2.07, 0 }, "hot", 3.6, 0.45),
}
for _, x in { -5, 5 } do
	table.insert(world.air, motes({ x, 6, -8 }, "warm", 0.5, { 0.8, 2 }, 40, "Top"))
	table.insert(world.air, motes({ x, 6, 8 }, "warm", 0.5, { 0.8, 2 }, 40, "Top"))
	table.insert(
		world.air,
		puffs("Ash", { x * 0.7, -8, 20 }, "smoke", 0.8, { 2, 6 }, 0.55, { 1.6, 3 }, 30, "Back", { 0, 0.8, 0 })
	)
end
world.lamps = {
	{ at = { 7.6, -2.07, 0 }, color = "core", reach = 17, bright = 3, beats = true },
	{ at = { -7.6, -2.07, 0 }, color = "core", reach = 17, bright = 3, beats = true },
}

local scenes: { ShowpieceKit.Scene } =
	{ engine, turbine, fortress, boar, groomer, temple, dozer, police, paver, grinder, march, world }

return scenes
