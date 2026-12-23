--!strict
-- The effects of the machine guns that were remade from the parts guide, in the format of `RemakeScenes`. The numbers are Claude's choices,
-- taken from the approved previews.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, still, wave, turns = SceneTools.scene, SceneTools.still, SceneTools.wave, SceneTools.turns
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs

-- A soft flash that is on only while `isOut` says so.
local function glint(at: { number }, color: string, size: number, isOut: (number) -> boolean): ShowpieceKit.Air
	local made = halo(at, color, size, 0.15)
	made.name, made.rate, made.lasts, made.isOut = "Glint", 6, { 0.3, 0.3 }, isOut
	return made
end

-- A tongue of flame that shrinks while it flies out of the back.
local function flame(at: { number }, color: string, size: { number }, rate: number, speed: number): ShowpieceKit.Air
	return {
		name = "Flame",
		picture = "Puff",
		color = color,
		clear = 0.1,
		at = at,
		rate = rate,
		lasts = { 0.3, 0.45 },
		size = size,
		speed = { speed * 0.8, speed },
		spread = 4,
		to = "Back",
		shines = true,
		covers = true,
		light = true,
	}
end

-- Nail Gun: a white-hot swirl turns the burning gas in the combustion window into one blue storm around the spark, light running in
-- along its arms. The fan behind it creeps round, and a little exhaust puffs out of the side.
local nail = scene(
	"SalvageMachineGun",
	{ hot = { 236, 248, 255 }, warm = { 120, 190, 255 }, core = { 36, 110, 255 }, smoke = { 168, 182, 204 } },
	function(_, now)
		return 0, 0, 0, 0, 0, turns(now, 4)
	end,
	function(now)
		return 0.92 + 0.06 * wave(now, 40) + 0.04 * wave(now, 131, 1)
	end
)
nail.bones = { HaloA = { at = { 0, 0, 9.7 } } }
nail.meshes = { ["Body_Detail.HaloA"] = "HaloA" }
nail.air = {
	halo({ 2.3, 0, 7.8 }, "hot", 1.1, 0.3),
	halo({ 2.2, 0, 7.8 }, "core", 5.6, 0.76),
	motes({ 2, 0, 7.8 }, "warm", 4, { 0.6, 1.4 }, 180, "Top"),
	puffs("Exhaust", { 2.2, -0.2, 2.3 }, "smoke", 2.6, { 0.5, 2 }, 0.72, { 0.8, 1.4 }, 14, "Top", { 0, 0.2, 0.4 }),
}
nail.lamps = { { at = { 4.4, 0, 7.8 }, color = "core", reach = 9, bright = 2.5, beats = true } }
local swirl: { ShowpieceKit.Band } = {}
nail.bands = swirl
for arm = 0, 3 do
	-- A point on one arm, from its tip (0) to the spark (1).
	local function on(u: number): { number }
		local far = 1.95 - 1.75 * u
		local a = 2 * math.pi * arm / 4 + 3 * (1 - u)
		return { 1.3, far * math.sin(a), 7.8 - far * math.cos(a) }
	end
	-- The one curve that goes through these four points of the arm.
	local p0, p1, p2, p3 = on(0), on(1 / 3), on(2 / 3), on(1)
	local out, into = { 0, 0, 0 }, { 0, 0, 0 }
	for i = 1, 3 do
		out[i] = (-5 * p0[i] + 18 * p1[i] - 9 * p2[i] + 2 * p3[i]) / 6 - p0[i]
		into[i] = p3[i] - (2 * p0[i] - 9 * p1[i] + 18 * p2[i] - 5 * p3[i]) / 6
	end
	table.insert(swirl, {
		name = "Swirl",
		color = "hot",
		from = p0,
		to = p3,
		out = out,
		into = into,
		wide = { 0.15, 0.45 },
		clear = { 0.3, 0 },
		dots = 2,
		runs = 0.45,
		bright = 1.6,
		shines = 0.7,
		light = arm % 2 == 0,
	})
end

-- Crowd Control: the balls turn in their drum, two soft streaks of light lie on its glass, and the muzzle puffs pink pepper.
local riot = scene(
	"RiotMachineGun",
	{ hot = { 255, 232, 244 }, warm = { 255, 136, 196 }, core = { 255, 46, 142 }, haze = { 232, 104, 150 } },
	function(_, now)
		return 0, 0, 0, 0, 0, turns(now, 4)
	end,
	function(now)
		return 0.92 + 0.08 * wave(now, 25)
	end
)
riot.bones = { HaloA = { at = { 0, 0, 7.3 } } }
riot.meshes = { ["Body_Accent.HaloA"] = "HaloA" }
riot.air = {
	halo({ 3.8, 0, 7.3 }, "core", 6.8, 0.84),
	halo({ 3.3, 2.1, 8.6 }, "hot", 1.4, 0.45),
	halo({ 0, 0, -13.6 }, "core", 2.2, 0.35),
	puffs("Pepper", { 0, 0, -14.1 }, "haze", 3.5, { 0.7, 2.8 }, 0.64, { 0.6, 1.1 }, 16, "Front", { 0, 0.3, 0 }),
	motes({ 3.6, -1, 7.3 }, "warm", 3, { 0.4, 1 }, 90, "Top"),
}
riot.lamps = { { at = { 5.2, 0, 5 }, color = "core", reach = 8, bright = 2, beats = true } }
-- The shine of the glass, which the browser draws with a shader: one broad streak high on the drum and a fainter one low on it.
riot.lines = {
	{
		from = { 2.6, 2.6, 10.8 },
		to = { 2.6, 2.6, 3.8 },
		color = "hot",
		wide = 1,
		bright = 1.8,
		clear = { 0.1, 0.1 },
		streaks = 1,
		speed = 0,
		picture = "Puff",
		light = true,
	},
	{
		from = { 3.45, -1.45, 10.4 },
		to = { 3.45, -1.45, 4.2 },
		color = "hot",
		wide = 0.55,
		bright = 1.4,
		clear = { 0.3, 0.3 },
		streaks = 1,
		speed = 0,
		picture = "Puff",
	},
}

-- Hailstorm: the barrel tips flash one after another around the muzzle, smoke drifts off them, and embers leave the hot sleeve.
local hail = scene(
	"SiegeMachineGun",
	{ hot = { 255, 236, 190 }, warm = { 255, 150, 50 }, core = { 255, 84, 20 }, smoke = { 178, 178, 186 } },
	still,
	function(now)
		return 0.93 + 0.07 * wave(now, 24)
	end
)
hail.air = {
	halo({ 3, 0, -1 }, "core", 4, 0.82),
	halo({ 2.4, 0, -1 }, "hot", 2, 0.55),
	puffs("Smoke", { 0, 0.6, -13.9 }, "smoke", 3.5, { 0.7, 2.8 }, 0.62, { 0.5, 1 }, 18, "Front", { 0, 0.7, 0 }),
	motes({ 1.8, 1.4, -1 }, "warm", 3, { 0.6, 1.6 }, 50, "Top", { 0, 0.3, 0 }),
}
for i = 0, 5 do
	local a = math.rad(30 + 60 * i)
	table.insert(
		hail.air,
		glint({ 1.44 * math.cos(a), 1.44 * math.sin(a), -13.05 }, "warm", 1.1, function(now)
			return math.floor(now * 5) % 6 == i
		end)
	)
end
hail.lamps = { { at = { 4.6, 0, -1 }, color = "core", reach = 8, bright = 2, beats = true } }

-- Rivet Gun: the back plate works the bellows, and each push fans the forge, so its amber light swells with it. A few sparks fly out
-- of the mouth and the exhaust stub puffs.
local BREATHS = 32
local rivet = scene(
	"JunkMachineGun",
	{ hot = { 255, 222, 150 }, warm = { 255, 164, 50 }, core = { 255, 116, 24 }, smoke = { 160, 162, 168 } },
	function(_, now)
		return 0, 0, -0.35 * (1 - math.cos(turns(now, BREATHS))), 0, 0, 0
	end,
	function(now)
		return 0.9 - 0.14 * math.cos(turns(now, BREATHS) - 0.6)
	end
)
rivet.bones = { HaloA = { at = { 0, 0, 13 } } }
rivet.meshes = { ["Body_Detail.HaloA"] = "HaloA" }
rivet.air = {
	halo({ 2.9, 0, 5 }, "core", 7.6, 0.58),
	halo({ 2.4, 0, 5 }, "warm", 3.6, 0.6),
	motes({ 2.2, 0, 5 }, "hot", 5, { 1.4, 2.8 }, 60, "Top", { 0, -0.8, 0 }),
	puffs("Exhaust", { 1.3, -2.3, -4.6 }, "smoke", 3.5, { 0.7, 2.8 }, 0.5, { 0.8, 1.4 }, 16, "Bottom", { 0, 0.5, 0 }),
}
rivet.lamps = { { at = { 4.6, 0, 5 }, color = "core", reach = 9, bright = 3, beats = true } }
-- The amber glass around the forge: soft light along the two lips of its mouth and across its middle.
local glass: { ShowpieceKit.Line } = {}
rivet.lines = glass
for i, at in { { 2, 2.3 }, { 2, -2.3 }, { 3.1, 0 } } do
	table.insert(glass, {
		from = { at[1], at[2], 9.2 },
		to = { at[1], at[2], 0.8 },
		color = if i == 3 then "core" else "warm",
		wide = if i == 3 then 3.4 else 1.3,
		bright = 1.2,
		clear = if i == 3 then { 0.7, 0.7 } else { 0.4, 0.4 },
		streaks = 1,
		speed = 0,
		picture = "Puff",
		light = i ~= 3,
	})
end

-- Rush Hour: the two exhausts spit short flames and smoke, their pipes glow red-orange, and the engine turns the drum and the six
-- barrels at an idle.
local rush = scene(
	"StreetMachineGun",
	{
		hot = { 190, 220, 255 },
		warm = { 255, 150, 40 },
		core = { 255, 70, 16 },
		smoke = { 160, 150, 172 },
		lamp = { 255, 30, 30 },
	},
	function(name, now)
		if name == "HaloA" then
			return 0, 0, 0, -turns(now, 3), 0, 0
		end
		return 0, 0, 0, 0, 0, turns(now, 4)
	end,
	-- Below 1, the flat pink of the model's glow turns towards red.
	function(now)
		return 0.78 + 0.07 * wave(now, 80)
	end
)
rush.bones = { HaloA = { at = { 0, 0, 9.3 } }, HaloB = { at = { 0, 0, 0 } } }
rush.meshes = { ["Body_Detail.HaloA"] = "HaloA", ["Body_Detail.HaloB"] = "HaloB" }
rush.air = {
	halo({ 0.4, 0, 14 }, "lamp", 2.4, 0.4),
}
local pipes: { ShowpieceKit.Line } = {}
rush.lines = pipes
for _, side in { 1, -1 } do
	local tip = { 2.3, 2.95 * side, 13.45 }
	table.insert(rush.air, flame(tip, "warm", { 1.7, 0.3 }, 12, 8))
	table.insert(rush.air, flame(tip, "hot", { 0.75, 0.2 }, 8, 3.5))
	table.insert(
		rush.air,
		puffs(
			"Smoke",
			{ 2.3, 2.95 * side, 14.4 },
			"smoke",
			2,
			{ 0.6, 2.2 },
			0.66,
			{ 1.4, 2.2 },
			10,
			"Back",
			{ 0, 0.6, 0 }
		)
	)
	table.insert(rush.air, halo({ 2.4, 2.95 * side, 13.6 }, "core", 2.6, 0.45))
	-- Heat on the pipe, from the cylinder head round to the muffler. It lies just outside the pipe, so that the pipe doesn't hide it.
	local way =
		{ { -0.3, 3.55 * side, 4.4 }, { 0.3, 3.65 * side, 6.3 }, { 2.3, 3.2 * side, 7.5 }, { 3.2, 2.95 * side, 8.8 } }
	for i = 1, #way - 1 do
		table.insert(pipes, {
			from = way[i],
			to = way[i + 1],
			color = "core",
			wide = 1.3,
			bright = 1.5,
			clear = { 0.22, 0.22 },
			streaks = 1,
			speed = 0,
			picture = "Puff",
			light = true,
		})
		-- And back again, so that the whole stretch is covered.
		table.insert(pipes, {
			from = way[i + 1],
			to = way[i],
			color = if i == 1 then "warm" else "core",
			wide = 1,
			bright = 1.4,
			clear = { 0.3, 0.3 },
			streaks = 1,
			speed = 0,
			picture = "Puff",
		})
	end
end
rush.lamps = { { at = { 4.8, 0, 9 }, color = "core", reach = 10, bright = 3, beats = true } }

return { nail, riot, hail, rivet, rush }
