--!strict
-- The effects of the flak guns that were remade from the parts guide, in the format of `RemakeScenes`. The numbers are Claude's choices,
-- taken from the approved previews.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave, turns = SceneTools.scene, SceneTools.wave, SceneTools.turns
local halo, motes, puffs, ray = SceneTools.halo, SceneTools.motes, SceneTools.puffs, SceneTools.ray

local scenes: { ShowpieceKit.Scene } = {}

-- A small light that dies fast: a fuse that sputters, or a spark.
local function sparks(
	at: { number },
	color: string,
	rate: number,
	speed: number,
	to: string,
	on: string?
): ShowpieceKit.Air
	return {
		name = "Sparks",
		picture = "Dot",
		color = color,
		clear = 0.05,
		at = at,
		on = on,
		rate = rate,
		lasts = { 0.5, 0.9 },
		size = { 1.3, 0.3 },
		speed = { speed * 0.5, speed },
		spread = 70,
		pull = { 0, -3, 0 },
		to = to,
		shines = true,
	}
end

-- Bottle Rocket: the fuses burn inside the bottles and spit sparks out of the necks, thin smoke comes after them, and the red crank
-- turns.
local bottle = scene(
	"JunkFlak",
	{ hot = { 255, 232, 170 }, warm = { 255, 162, 40 }, core = { 255, 110, 20 }, smoke = { 176, 168, 156 } },
	function(_, now)
		return 0, 0, 0, -turns(now, 4), 0, 0
	end,
	function(now)
		return 0.92 + 0.1 * wave(now, 89) + 0.07 * wave(now, 223, 1)
	end
)
bottle.bones = { HaloA = { at = { 1.45, 0, 1.3 } } }
bottle.meshes = { ["Body_Accent.HaloA"] = "HaloA" }
for _, side in { 1, -1 } do
	for _, along in { 12.63, 9.43, 6.23 } do
		table.insert(bottle.air, halo({ 3.5, side * 1.06, along }, "core", 2.5, 0.68))
		table.insert(
			bottle.air,
			sparks({ 3.3, side * 5.4, along - 0.5 }, "warm", 2.2, 3.4, if side > 0 then "Top" else "Bottom")
		)
	end
	table.insert(
		bottle.air,
		puffs("Smoke", { 3.2, side * 5.6, 9 }, "smoke", 1.5, { 0.6, 2.4 }, 0.68, { 0.8, 1.4 }, 30, "Top", { 0, 0.3, 0 })
	)
end
bottle.lamps = { { at = { 6, 0, 9 }, color = "warm", reach = 15, bright = 4, beats = true } }
table.insert(scenes, bottle)

-- Fireworks Stand: the Catherine wheel turns and throws a whirl of gold and pink fire, and the roman candles at the back spit sparks.
local WHEEL = { 4.2, 0, 6.9 }
local stand = scene(
	"SalvageFlak",
	{ hot = { 255, 236, 180 }, warm = { 255, 184, 40 }, core = { 255, 52, 150 }, cool = { 40, 205, 255 } },
	function(_, now)
		return 0, 0, 0, turns(now, 4), 0, 0
	end,
	function(now)
		return 1 + 0.12 * wave(now, 61) + 0.06 * wave(now, 157, 1)
	end
)
stand.bones = { HaloA = { at = { 3.9, 0, 6.9 } } }
stand.meshes = { ["Body_Detail.HaloA"] = "HaloA", ["Body_Glow.HaloA"] = "HaloA" }
stand.air = { halo({ 4.9, 0, 6.9 }, "warm", 2.8, 0.66) }
local whirl: { ShowpieceKit.Band } = {}
stand.bands = whirl
for i = 0, 5 do
	-- The rocket stands at `a` around the wheel, and its fire trails behind it.
	local a = 2 * math.pi * i / 6
	local function spot(angle: number, radius: number): { number }
		return { 4.95, math.sin(angle) * radius, WHEEL[3] - math.cos(angle) * radius }
	end
	local from, to = spot(a - 0.4, 2.8), spot(a - 1.35, 3.7)
	table.insert(whirl, {
		name = "Whirl",
		color = if i % 2 == 0 then "warm" else "core",
		from = from,
		to = to,
		out = { 0, -math.cos(a - 0.4) * 1.1, -math.sin(a - 0.4) * 1.1 },
		into = { 0, -math.cos(a - 1.2) * 0.9, -math.sin(a - 1.2) * 0.9 },
		wide = { 1.8, 0.4 },
		clear = { 0, 0.45 },
		dots = 1,
		runs = 0,
		bright = 1.5,
		shines = 0.3,
		on = "HaloA",
		light = true,
	})
	table.insert(stand.air, sparks(spot(a - 0.9, 3.6), if i % 2 == 0 then "hot" else "core", 2.4, 3, "Top", "HaloA"))
end
-- The roman candles at the back spray three colors.
for _, each in { { 0, 3.6, "warm" }, { 2.6, 2.4, "core" }, { -2.6, 2.4, "cool" } } do
	table.insert(stand.air, sparks({ each[1] :: number, each[2] :: number, 13.6 }, each[3] :: string, 6, 5, "Top"))
end
table.insert(stand.air, puffs("Smoke", { 4.6, 2.5, 6.9 }, "hot", 1, { 0.8, 2.6 }, 0.82, { 0.8, 1.3 }, 40, "Top"))
stand.lamps = { { at = { 7, 0, 6.9 }, color = "warm", reach = 15, bright = 3.5, beats = true } }
table.insert(scenes, stand)

-- Pigeon Chaser: the arc of the searchlight flickers, its beam stands out to the side with dust in it, and the roof vent spins.
-- The way the lamp looks: 48 degrees out from the barrels.
local function beamAt(far: number): { number }
	return { 1.15 + 0.743 * far, 0, -0.2 - 0.669 * far }
end
local chaser = scene(
	"StreetFlak",
	{ hot = { 226, 250, 255 }, warm = { 120, 220, 255 }, core = { 40, 170, 240 } },
	function(_, now)
		return 0, 0, 0, turns(now, 4), 0, 0
	end,
	function(now)
		return 0.92 + 0.07 * wave(now, 44) + 0.08 * wave(now, 209, 1)
	end
)
chaser.bones = { HaloA = { at = { 2, 0, 10.4 } } }
chaser.meshes = { ["Body_Detail.HaloA"] = "HaloA" }
chaser.air = {
	halo(beamAt(2.8), "hot", 1.6, 0.45),
	halo(beamAt(3.2), "core", 5.2, 0.76),
	motes(beamAt(6), "warm", 4, { 0.3, 0.9 }, 180, "Top"),
}
chaser.lines = {
	ray(beamAt(2.6), beamAt(15), "core", 6.5, 0.7),
	ray(beamAt(2.6), beamAt(11), "warm", 2.8, 0.68),
}
chaser.lamps = { { at = beamAt(4.4), color = "warm", reach = 15, bright = 4, beats = true } }
table.insert(scenes, chaser)

-- Flare Gun: the rack of spare flares turns slowly in its case, their red flames gutter, and red smoke leaves the two stacks.
local flares = scene(
	"RiotFlak",
	{ hot = { 255, 214, 170 }, warm = { 255, 96, 40 }, core = { 255, 26, 44 }, smoke = { 150, 40, 48 } },
	function(_, now)
		return 0, 0, 0, 0, turns(now, 4), 0
	end,
	function(now)
		return 0.95 + 0.12 * wave(now, 107) + 0.08 * wave(now, 251, 1)
	end
)
flares.bones = { HaloA = { at = { 2, 0, 3.9 } } }
flares.meshes = { ["Body_Accent.HaloA"] = "HaloA", ["Body_Glow.HaloA"] = "HaloA" }
flares.air = {
	halo({ 2.6, 0.2, 3.9 }, "core", 6.4, 0.5),
	halo({ 4.9, 0.2, 3.9 }, "core", 5.2, 0.62),
	motes({ 2, 1, 3.9 }, "warm", 2, { 1.4, 2.4 }, 30, "Top"),
}
for i, high in { -0.05, -0.4, 0.15, -0.2, -0.55 } do
	local a = 2 * math.pi * (i - 1) / 5 + 0.3
	table.insert(flares.air, {
		name = "Flame",
		picture = "Puff",
		color = "core",
		clear = if i % 2 == 0 then 0.35 else 0.15,
		at = { 2 + math.cos(a) * 1.85, high + 0.8, 3.9 - math.sin(a) * 2.4 },
		on = "HaloA",
		rate = 5.5,
		lasts = { 0.35, 0.65 },
		size = { 1.7, 0.4 },
		speed = { 1.4, 2.4 },
		spread = 10,
		to = "Top",
		shines = true,
		covers = true,
		light = true,
	})
end
for _, side in { 1, -1 } do
	table.insert(
		flares.air,
		puffs("Smoke", { 5.8, side * 2.2, 0 }, "smoke", 1.8, { 0.7, 3 }, 0.45, { 1, 1.7 }, 22, "Top", { 0.3, 0.5, 0.3 })
	)
end
flares.lamps = { { at = { 6.5, 0.5, 3.9 }, color = "core", reach = 15, bright = 4, beats = true } }
table.insert(scenes, flares)

-- Skywatch: the dish turns with its feed lamp and three faint radio rings in front of it, and the sweep goes round the green screen.
local skywatch = scene(
	"MilitaryFlak",
	{ hot = { 214, 255, 224 }, warm = { 110, 255, 160 }, core = { 40, 235, 110 } },
	function(name, now)
		if name == "HaloB" then
			return 0, 0, 0, -turns(now, 4), 0, 0
		end
		return 0, 0, 0, 0, turns(now, 4), 0
	end,
	function(now)
		return 0.95 + 0.08 * wave(now, 29)
	end
)
skywatch.bones = { HaloA = { at = { 0.4, 0, -4.2 } }, HaloB = { at = { 3.6, 0, 5.6 } } }
skywatch.meshes = { ["Body_Detail.HaloA"] = "HaloA", ["Body_Glow.HaloA"] = "HaloA", ["Body_Glow.HaloB"] = "HaloB" }
skywatch.air = {
	halo({ 0.4, 0, -6.1 }, "core", 1.8, 0.45, "HaloA"),
	halo({ 4.8, 0, 5.6 }, "core", 5, 0.84),
	motes({ 4.4, 0, 5.6 }, "warm", 4, { 0.6, 1.4 }, 70, "Top"),
}
local waves: { ShowpieceKit.Band } = {}
skywatch.bands = waves
for i = 1, 3 do
	local far, wide = -6.3 - i * 0.95, 0.8 + i * 0.45
	table.insert(waves, {
		name = "Wave",
		color = "warm",
		from = { 0.4 - wide, 0, far + 0.45 },
		to = { 0.4 + wide, 0, far + 0.45 },
		out = { wide * 0.7, 0, -0.65 },
		into = { wide * 0.7, 0, 0.65 },
		wide = { 0.45, 0.45 },
		clear = { 0.3 + i * 0.14, 0.3 + i * 0.14 },
		dots = 1,
		runs = 0,
		bright = 1.2,
		shines = 0.4,
		on = "HaloA",
		light = i == 1,
	})
end
skywatch.lamps = { { at = { 6.6, 0, 5.6 }, color = "core", reach = 11, bright = 2.5, beats = true } }
table.insert(scenes, skywatch)

return scenes
