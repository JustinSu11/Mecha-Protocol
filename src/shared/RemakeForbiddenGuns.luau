--!strict
-- The effects of the Forbidden cannon, machine gun and blade that were remade from the parts guide, in the format of `RemakeScenes`. The numbers are Claude's choices,
-- taken from the approved previews.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave, turns = SceneTools.scene, SceneTools.wave, SceneTools.turns
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs

type Spot = { number }

local TAU = 2 * math.pi

-- World-Breaker: a small dying world burns in the open breech. A tilted ring of the rubble it lost turns around it, with fire and
-- dust between the pieces, blue-white light stands in its cracks, and the muzzle glows.
local WORLD = { 0, 0, 7 }
-- How the ring leans around x and z, as in the preview.
local LEAN_X, LEAN_Z = -0.36, -0.52
local CX, SX, CZ, SZ = math.cos(LEAN_X), math.sin(LEAN_X), math.cos(LEAN_Z), math.sin(LEAN_Z)
-- The axis that the leaning ring turns around.
local NX, NY, NZ = -SZ, CX * CZ, SX * CZ

local function leant(x: number, y: number, z: number): Spot
	local u, v = CZ * x - SZ * y, SZ * x + CZ * y
	return { u, CX * v - SX * z, SX * v + CX * z }
end

-- A spot on the leaning ring, and the way the ring runs there, `long` studs.
local function onRing(a: number, r: number): Spot
	local p = leant(r * math.cos(a), 0, r * math.sin(a))
	return { WORLD[1] + p[1], WORLD[2] + p[2], WORLD[3] + p[3] }
end
local function alongRing(a: number, long: number): Spot
	return leant(-long * math.sin(a), 0, long * math.cos(a))
end

local world = scene("ForbiddenCannon", {
	hot = { 235, 245, 255 },
	blue = { 80, 160, 255 },
	gold = { 255, 196, 96 },
	warm = { 255, 120, 30 },
	fire = { 226, 62, 12 },
}, function(name, now)
	if name == "Rubble" then
		-- One turn around the leaning axis, as the three angles that Roblox takes. The one around x goes a whole turn, so it
		-- is counted on from the turn itself instead of starting over halfway.
		local a = turns(now, 1)
		local c, s = math.cos(a), math.sin(a)
		local x = math.atan2(NX * s - NY * NZ * (1 - c), c + NZ * NZ * (1 - c))
		x = a + (x - a + math.pi) % TAU - math.pi
		local y = math.asin(NX * NZ * (1 - c) + NY * s)
		local z = math.atan2(NZ * s - NX * NY * (1 - c), c + NX * NX * (1 - c))
		return 0, 0, 0, x, y, z
	end
	-- The broken plates of the world's armor breathe.
	return 0, 0.3 * wave(now, 14), 0, 0.025 * wave(now, 9, 1), 0, 0
end, function(now)
	return 0.92 + 0.1 * wave(now, 17) + 0.04 * wave(now, 53, 1)
end)
world.bones = { HaloA = { at = WORLD }, Rubble = { at = WORLD } }
world.meshes = { ["Body_Detail.HaloA"] = "HaloA", ["Body_Detail.HaloB"] = "Rubble" }
world.air = {
	halo(WORLD, "warm", 19, 0.68),
	halo({ 4.4, 0, 7 }, "blue", 10.5, 0.38),
	halo({ -4.4, 0, 7 }, "blue", 10.5, 0.38),
	halo({ 4.6, 0.4, 7.4 }, "hot", 4, 0.45),
	halo({ 0, 0, -16.8 }, "warm", 5.4, 0.45),
	motes(WORLD, "gold", 0.6, { 1.4, 2.6 }, 180, "Top", { 0, 0.3, 0 }),
}
-- Fire and dust stand between the pieces of the ring, and go around with them.
for i = 1, 6 do
	local cloud = puffs(
		"Fire",
		onRing(TAU * i / 6, 7.6),
		if i % 2 == 0 then "warm" else "fire",
		1.5,
		{ 2.6, 4.6 },
		0.5,
		{ 0.3, 0.8 },
		40,
		"Top"
	)
	cloud.on, cloud.shines, cloud.covers, cloud.light = "Rubble", true, true, i % 2 == 0
	table.insert(world.air, cloud)
end

local fire: { ShowpieceKit.Band } = {}
world.bands = fire
-- Pieces of circles in the leaning plane: how many, how far out, how much of a turn each one is, where the first one starts, how
-- wide at each end, how clear, and its color.
for _, set in
	{
		{ 4, 7.9, 0.25, 0, 3.6, 3.6, 0.55, "fire" },
		{ 4, 7.2, 0.25, 0.12, 1.5, 1.5, 0.6, "warm" },
		{ 3, 6.7, 0.26, 0.1, 1.3, 0.3, 0.2, "gold" },
		{ 3, 8.7, 0.22, 0.3, 0.9, 0.15, 0.25, "warm" },
		{ 2, 9.6, 0.2, 0.05, 0.4, 0.1, 0.35, "gold" },
		{ 2, 5.6, 0.3, 0.55, 0.8, 0.2, 0.35, "warm" },
	} :: { { any } }
do
	local count, r, share, first = set[1] :: number, set[2] :: number, set[3] :: number, set[4] :: number
	local wide, thin, clear, color = set[5] :: number, set[6] :: number, set[7] :: number, set[8] :: string
	local long = 4 / 3 * math.tan(TAU * share / 4) * r
	for i = 1, count do
		local from = TAU * (i / count + first)
		local to = from + TAU * share
		table.insert(fire, {
			name = "Fire",
			color = color,
			from = onRing(from, r),
			to = onRing(to, r),
			out = alongRing(from, long),
			into = alongRing(to, long),
			wide = { wide, thin },
			clear = { clear, if wide == thin then clear else 0.85 },
			dots = if wide == thin then 1 else 2,
			runs = if wide == thin then 0 else -0.4,
			bright = 1.3,
			shines = 0.6,
			on = "Rubble",
			light = wide == thin or r < 7,
		})
	end
end
-- Soft lightning runs over both faces of the world, from crack to crack.
for _, x in { 4.5, -4.5 } do
	for i, line in { { 1.9, 2.4, -1.2, -0.3 }, { 0.3, 3, -0.6, -2.6 }, { -1.4, -2.2, 2.6, 0.6 } } do
		local y1, z1, y2, z2 = line[1], line[2], line[3], line[4]
		local bend = if i == 2 then -1.6 else 1.6
		for layer, wide in { 2.6, 0.8 } do
			table.insert(fire, {
				name = "Seam",
				color = if layer == 1 then "blue" else "hot",
				from = { x, y1, WORLD[3] + z1 },
				to = { x, y2, WORLD[3] + z2 },
				out = { 0, bend, (z2 - z1) / 3 },
				into = { 0, -bend, (z2 - z1) / 3 },
				wide = { wide, wide * 0.6 },
				clear = { if layer == 1 then 0.74 else 0.82, 0.9 },
				dots = 1.5,
				runs = 0.3,
				bright = 1.3,
				shines = 0.7,
				light = layer == 1,
			})
		end
	end
end
world.lamps = {
	{ at = WORLD, color = "warm", reach = 14, bright = 2, beats = true },
	{ at = { 6.5, 0, 7 }, color = "blue", reach = 11, bright = 3, beats = true },
}

-- Endless Scream: the choir of masks sways around the heart, a green maelstrom winds into it, what the mouths scream is drawn
-- back into it, and soft wisps wind along the turning barrels.
local HEART = { 0, 0, 5 }
local choir = scene(
	"ForbiddenMachineGun",
	{ hot = { 232, 255, 214 }, warm = { 160, 240, 110 }, core = { 110, 230, 80 }, deep = { 50, 150, 44 } },
	function(name, now)
		if name == "Barrels" then
			return 0, 0, 0, 0, 0, turns(now, 4)
		elseif name == "Swirl" then
			return 0, 0, 0, turns(now, 4), 0, 0
		elseif name == "Wisps" then
			return 0, 0, 0, 0, 0, -turns(now, 3)
		end
		return 0, 0, 0, 0, 0, 0.04 * wave(now, 11)
	end,
	function(now)
		return 0.92 + 0.08 * wave(now, 19) + 0.05 * wave(now, 67, 1)
	end
)
choir.bones = {
	Barrels = { at = { 0, 0, 0 } },
	Masks = { at = HEART },
	Swirl = { at = HEART },
	Wisps = { at = { 0, 0, 0 } },
}
choir.meshes = { ["Body_Detail.HaloA"] = "Barrels", ["Body_Detail.HaloB"] = "Masks" }
choir.air = {
	halo(HEART, "core", 14, 0.7),
	halo({ 2.7, 0, 5 }, "hot", 2, 0.4),
	halo({ -2.7, 0, 5 }, "hot", 2, 0.4),
	halo({ 0, 0, -13.4 }, "core", 2.4, 0.65),
	motes(HEART, "warm", 1.8, { 1.2, 2.4 }, 180, "Top"),
	motes({ 0, 0, -13.6 }, "warm", 0.6, { 1, 2 }, 30, "Front"),
	puffs("Breath", { 0, 0, -13.4 }, "deep", 2.4, { 1.2, 3.6 }, 0.62, { 0.6, 1.4 }, 25, "Front"),
}
local song: { ShowpieceKit.Band } = {}
choir.bands = song

-- A spot beside the heart, `r` out, at angle `a` in the plane that players look at from the side.
local function beside(x: number, a: number, r: number): Spot
	return { x, r * math.sin(a), HEART[3] - r * math.cos(a) }
end

-- The arms of the maelstrom wind from the rim into the middle, a wide colored one with a thin bright one in it, on both sides.
for _, x in { 2.45, -2.45 } do
	for i = 1, 3 do
		local a = TAU * i / 3
		for layer, look in { { "core", 1.15, 0.25, 0.3 }, { "hot", 0.38, 0.1, 0.1 } } :: { { any } } do
			local color, wide, clear, thin = look[1] :: string, look[2] :: number, look[3] :: number, look[4] :: number
			local from, to = a - 2.4, a
			table.insert(song, {
				name = "Swirl",
				color = color,
				from = beside(x, from, 2.5),
				to = beside(x, to, 0.45),
				out = { 0, 2.3 * math.cos(from), 2.3 * math.sin(from) },
				into = { 0, 1.1 * math.cos(to) - 0.6 * math.sin(to), 1.1 * math.sin(to) + 0.6 * math.cos(to) },
				wide = { thin, wide },
				clear = { 0.55, clear },
				dots = 1,
				runs = 0,
				bright = 1.4,
				shines = 0.5,
				on = "Swirl",
				light = layer == 1,
			})
		end
	end
end

-- From each open mouth a ghostly stream bends back into the heart. The mouths are where models/parts/ForbiddenMachineGun.py puts
-- them: how far around the gun each mask stands, in degrees, and how big it is.
for _, mask in { { 43, 1 }, { 94, 1.08 }, { 146, 0.98 }, { -43, 1 }, { -94, 1.08 }, { -146, 0.98 } } do
	local a, size = math.rad(mask[1]), mask[2]
	local r = 4.55 - 0.82 * size
	local mouth = beside(1.95, a, r)
	table.insert(song, {
		name = "Song",
		color = "warm",
		from = mouth,
		to = beside(2.3, a + 0.9, 0.9),
		out = { 1.6, 0.5 * math.cos(a), 0.5 * math.sin(a) },
		into = { -0.4, -2 * math.sin(a), 2 * math.cos(a) },
		wide = { 0.5, 0.1 },
		clear = { 0.3, 0.7 },
		dots = 2,
		runs = 0.45,
		bright = 1.2,
		shines = 0.5,
		on = "Masks",
	})
	local aura = halo(beside(0.2, a, 4.7), "core", 4.6, 0.62, "Masks")
	aura.light = false
	table.insert(choir.air, aura)
end

-- Far out, a few faint streams are on their way in, and go around the choir.
for i = 1, 5 do
	local from = TAU * i / 5
	local to = from + 1.9
	table.insert(song, {
		name = "Far",
		color = "warm",
		from = beside(0.6, from, 8.2),
		to = beside(0.6, to, 5.6),
		out = { 0, 6 * math.cos(from), 6 * math.sin(from) },
		into = { 0, 3.6 * math.cos(to) - 1.4 * math.sin(to), 3.6 * math.sin(to) + 1.4 * math.cos(to) },
		wide = { 0.25, 1.2 },
		clear = { 0.9, 0.65 },
		dots = 1,
		runs = 0.3,
		bright = 1.1,
		shines = 0.5,
		on = "Swirl",
	})
end

-- Three wisps wind along the barrels, from the mouths of the gun back to the heart.
local OUT, LONG = 2.5, 5
local bend = 4 / 3 * math.tan(TAU / 12) * OUT
for strand = 1, 3 do
	for piece = 1, 3 do
		local a = TAU * strand / 3 + TAU / 3 * piece
		local b = a + TAU / 3
		local z = -13.5 + LONG * (piece - 1)
		table.insert(song, {
			name = "Wisp",
			color = if piece == 1 then "warm" else "core",
			from = { OUT * math.cos(a), OUT * math.sin(a), z },
			to = { OUT * math.cos(b), OUT * math.sin(b), z + LONG },
			out = { -bend * math.sin(a), bend * math.cos(a), LONG / 3 },
			into = { -bend * math.sin(b), bend * math.cos(b), LONG / 3 },
			wide = { 0.2 + 0.18 * piece, 0.38 + 0.18 * piece },
			clear = { 0.55, 0.55 },
			dots = 1.4,
			runs = 0.5,
			bright = 1.1,
			shines = 0.4,
			on = "Wisps",
			light = strand == 1,
		})
	end
end
choir.lamps = {
	{ at = { 3.6, 0, 5 }, color = "core", reach = 13, bright = 3, beats = true },
	{ at = { -3.6, 0, 5 }, color = "core", reach = 8, bright = 2, beats = true },
}

-- Reality Cutter: a sword at the moment it breaks. The light of the blow stands still in the middle, with two waves around it, and the
-- splinters hang in the air. Everything flares up once a second, like the clock at the root, which can't reach the next tick.
local BLOW, CLOCK = { 0, -0.5, -4.6 }, 14.4
local cutter = scene(
	"ForbiddenBlade",
	{ hot = { 255, 214, 208 }, core = { 255, 40, 66 }, deep = { 170, 6, 26 } },
	function(_, now)
		return 0, 0.12 * wave(now, 13), 0, 0.05 * wave(now, 9), 0, 0
	end,
	function(now)
		return 0.86 + 0.38 * math.exp(-(now % 1) * 5)
	end
)
cutter.bones = { Splinters = { at = BLOW } }
cutter.meshes = { ["Body_Detail.HaloA"] = "Splinters" }
cutter.air = {
	halo(BLOW, "core", 13, 0.72),
	halo({ 2, -0.5, -4.6 }, "hot", 5, 0.4),
	halo({ -2, -0.5, -4.6 }, "hot", 5, 0.4),
	halo({ 1.9, 0, CLOCK }, "deep", 8, 0.86),
	halo({ -1.9, 0, CLOCK }, "deep", 8, 0.86),
	puffs("Haze", BLOW, "deep", 1.4, { 2.4, 5 }, 0.72, { 0.2, 0.5 }, 180, "Top"),
}
-- Sparks that stopped on their way out.
for _, x in { 1.6, -1.6 } do
	for i = 0, 3 do
		local angle = TAU * (i + 0.4) / 4
		local spark = motes(
			{ x, BLOW[2] + 2.6 * math.sin(angle), BLOW[3] + 4 * math.cos(angle) },
			"hot",
			0.6,
			{ 0.05, 0.25 },
			180,
			"Top"
		)
		table.insert(cutter.air, spark)
	end
end
-- The two waves of the blow, frozen around it. The blade stands in front of them, so only what is above and below it shows. The
-- picture of a ring is a soft dot, `streaks` times around it. Two long ones leaned like this are brightest above and below the blade,
-- and many short ones were hardly visible by day in Studio.
local waves: { ShowpieceKit.Ring } = {}
cutter.rings = waves
for i, radius in { 7.2, 7.4 } do
	table.insert(waves, {
		at = BLOW,
		lean = { math.pi / 2, math.pi / 2 },
		color = "core",
		radius = radius,
		wide = if i == 1 then 1.6 else 4,
		streaks = 2,
		turns = 0,
		bright = 2,
		clear = if i == 1 then 0 else 0.1,
		light = i == 2,
	})
end
cutter.lamps = {
	{ at = { 3.6, 1.5, -4.6 }, color = "core", reach = 14, bright = 2.2, beats = true },
	{ at = { -3.6, 1.5, -4.6 }, color = "core", reach = 14, bright = 2.2, beats = true },
}

local scenes: { ShowpieceKit.Scene } = { world, choir, cutter }

return scenes
