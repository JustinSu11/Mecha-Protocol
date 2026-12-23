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
	puffs("Valve", { 0, 8.3, 6.4 }, "steam", 2.4, { 0.8, 3 }, 0.5, { 1.6, 2.6 }, 7, "Top", { 0, 0, 0.9 }),
	motes({ 6, 1.4, 0 }, "warm", 1.6, { 0.6, 1.6 }, 50, "Top"),
	motes({ -6, 1.4, 0 }, "warm", 1.6, { 0.6, 1.6 }, 50, "Top"),
}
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

-- Colossus: cold light wells up in the crevasses of its glacier, fog pours down its sides, snow falls and the beacon turns.
local groomer = scene(
	"ColossusTrack",
	{ hot = { 214, 242, 255 }, core = { 36, 120, 255 }, warm = { 255, 170, 60 }, fog = { 196, 220, 240 } },
	still,
	function(now)
		return 0.92 + 0.1 * wave(now, 34)
	end
)
groomer.air = {
	halo({ 5.6, 4.3, 3.9 }, "core", 8.5, 0.4),
	halo({ -5.6, 4.3, 3.9 }, "core", 8.5, 0.4),
	halo({ 5.8, 3.6, 3.9 }, "hot", 3.4, 0.45),
	halo({ -5.8, 3.6, 3.9 }, "hot", 3.4, 0.45),
	halo({ -2.6, 9.85, -9 }, "warm", 3.4, 0.25),
	halo({ 1.8, 9.45, -17.2 }, "hot", 2.2, 0.5),
	halo({ -1.8, 9.45, -17.2 }, "hot", 2.2, 0.5),
}
for _, x in { -5.6, 5.6 } do
	for _, z in { 17, 4 } do
		table.insert(
			groomer.air,
			puffs("Fog", { x, 3, z }, "fog", 0.9, { 1.8, 5.5 }, 0.62, { 0.6, 1.2 }, 14, "Bottom", { 0, -0.6, 0 })
		)
	end
end
table.insert(groomer.air, {
	name = "Snow",
	picture = "Dot",
	color = "hot",
	clear = 0.1,
	at = { 0, 13, 4 },
	falls = 11,
	rate = 3.6,
	lasts = { 2.6, 3.6 },
	size = { 0.5, 0.35 },
	speed = { 0.6, 1.4 },
	spread = 30,
	pull = { 0, -1.8, 0 },
	shines = true,
})
groomer.lamps = {
	{ at = { 7.4, 3.8, 3.9 }, color = "core", reach = 15, bright = 3, beats = true },
	{ at = { -7.4, 3.8, 3.9 }, color = "core", reach = 15, bright = 3, beats = true },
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

local scenes: { ShowpieceKit.Scene } = { engine, turbine, fortress, boar, groomer, temple }

return scenes
