--!strict
-- The effects of the parts that were made together with them (docs/models/from-scratch.md). Justin approved each look on 2026-12-22
-- and asked for "minimal movement". Their models have no bones: a scene turns or slides whole meshes, hangs another model on the
-- part, or only adds light and dust. `src/client/ShowpiecePlayer.luau` plays them. The numbers are Claude's choices, taken from the
-- approved previews. Everything is in studs from the middle of the part, in seconds and in radians. The front of a part is -Z.
local ShowpieceKit = require("./ShowpieceKit")

type Move = (string, number) -> (number, number, number, number, number, number)

-- Every scene starts over after this long, and everything in it comes out even.
local SECONDS = 120

local function turns(now: number, count: number): number
	return 2 * math.pi * count * now / SECONDS
end

local function wave(now: number, count: number, late: number?): number
	return math.sin(turns(now, count) - (late or 0))
end

local function still(): (number, number, number, number, number, number)
	return 0, 0, 0, 0, 0, 0
end

local function scene(id: string, colors: ShowpieceKit.Colors, move: Move, glow: (number) -> number): ShowpieceKit.Scene
	return {
		ID = id,
		SECONDS = SECONDS,
		colors = ShowpieceKit.colors(colors),
		bones = {},
		move = function(name, now)
			return move(name, now)
		end,
		glow = function(now)
			return glow(now)
		end,
		air = {},
		lamps = {},
		plain = true,
	}
end

-- A soft ball of light. Each dot fades in while another fades out, so it stays the same.
local function halo(at: { number }, color: string, size: number, clear: number, on: string?): ShowpieceKit.Air
	return {
		name = "Halo",
		picture = "Dot",
		color = color,
		clear = clear,
		at = at,
		on = on,
		rate = 2,
		lasts = { 1, 1 },
		size = { size, size },
		speed = { 0, 0 },
		spread = 0,
		shines = true,
		covers = true,
		light = true,
	}
end

-- Small lights that drift out of a spot.
local function motes(
	at: { number },
	color: string,
	rate: number,
	speed: { number },
	spread: number,
	to: string,
	pull: { number }?
): ShowpieceKit.Air
	return {
		name = "Motes",
		picture = "Dot",
		color = color,
		clear = 0.1,
		at = at,
		rate = rate,
		lasts = { 2.6, 4 },
		size = { 0.7, 0.3 },
		speed = speed,
		spread = spread,
		pull = pull,
		to = to,
		shines = true,
	}
end

-- A soft cloud that grows while it fades.
local function puffs(
	name: string,
	at: { number },
	color: string,
	rate: number,
	size: { number },
	clear: number,
	speed: { number },
	spread: number,
	to: string,
	pull: { number }?
): ShowpieceKit.Air
	return {
		name = name,
		picture = "Puff",
		color = color,
		clear = clear,
		at = at,
		rate = rate,
		lasts = { 2.4, 3.4 },
		size = size,
		speed = speed,
		spread = spread,
		pull = pull,
		to = to,
	}
end

-- A soft ray that gets wider and fades out. It runs from its far end back to the light, because the picture of the puff is thickest
-- in its middle, and only the first half of it is on the ray.
local function ray(
	from: { number },
	to: { number },
	color: string,
	wide: number,
	clear: number,
	bright: number?
): ShowpieceKit.Line
	return {
		from = to,
		to = from,
		color = color,
		wide = wide * 1.6,
		spreads = wide * 0.6,
		bright = bright or 1,
		clear = { clear, clear },
		streaks = 0.5,
		speed = 0,
		picture = "Puff",
	}
end

-- Heaven's Gate shield: two rings turn slowly around a small sun, one each way, and soft light stands in the gate.
local gate = scene(
	"GodShield",
	{ hot = { 255, 232, 190 }, warm = { 255, 178, 72 }, core = { 255, 150, 40 } },
	function(name, now)
		if name == "HaloA" then
			return 0, 0.15 * wave(now, 15), 0, 0.05 * wave(now, 11), turns(now, 2), 0.05 * wave(now, 9, 1)
		end
		return 0, 0.22 * wave(now, 15, 0.7), 0, 0.08 * wave(now, 9, 2), -turns(now, 3), 0.08 * wave(now, 13)
	end,
	function(now)
		return 0.92 + 0.08 * wave(now, 17)
	end
)
gate.bones = { HaloA = { at = { 0, -1.7, 0 } }, HaloB = { at = { 0, -0.9, 0 } } }
gate.meshes = { ["Body_Primary.HaloA"] = "HaloA", ["Body_Primary.HaloB"] = "HaloB" }
gate.air = {
	halo({ 0, -3.3, 0 }, "core", 11, 0.55),
	halo({ 0, 0.6, 0 }, "hot", 8, 0.78),
	motes({ 0, -1, 0 }, "hot", 7, { 2.4, 5 }, 50, "Top"),
}
gate.lamps = { { at = { 0, 5, 0 }, color = "core", reach = 10, bright = 3, beats = true } }
local shafts = { ray({ 0, -2.8, 0 }, { 0, 18, 0 }, "warm", 4.6, 0.3) }
gate.lines = shafts
for i = 1, 5 do
	local a = 2 * math.pi * i / 5
	local x, z = math.cos(a), math.sin(a)
	table.insert(shafts, ray({ x * 0.3, -2.2, z * 0.3 }, { x * 7, 14, z * 7 }, "warm", 4.4, 0.42))
end

-- Thunderhead flak gun: a storm in a glass ball, and a small spark that climbs between the two barrels.
local JAR = { 0, 0, 8.4 }
-- The spark climbs from 5.5 to 13.5 studs in front of the middle, and then it is dark for a while.
local CLIMB, CLIMB_UP, BARREL = 2.5, 1.4, 2.35
-- The storm lights up when one of these is close: how often, how late, and how long.
local FLASHES = { { 6, 1.2, 0.5 }, { 10, 6.7, 0.35 }, { 7.5, 3.1, 0.3 } }
local function flash(now: number): number
	local most = 0
	for _, each in FLASHES do
		local since = (now - each[2]) % each[1]
		if since < each[3] then
			most = math.max(most, 1 - since / each[3])
		end
	end
	return most
end
local storm = scene(
	"ColossusFlak",
	{ hot = { 236, 244, 255 }, warm = { 168, 200, 255 }, core = { 96, 140, 230 }, cloud = { 74, 86, 104 } },
	function(name, now)
		local up = math.min((now % CLIMB) / CLIMB_UP, 1)
		return 0, 0, if name == "Climb" then -8 * up else 0, 0, 0, 0
	end,
	function(now)
		return 0.7 + 0.6 * flash(now)
	end
)
storm.bones = { Climb = { at = { 0, 0, -5.5 } } }
storm.glass = { at = JAR, radius = 4.15, color = "core", clear = 0.88 }
storm.air = {
	puffs("Storm", JAR, "cloud", 4, { 2.4, 3.6 }, 0.6, { 0, 0.5 }, 180, "Top"),
	halo(JAR, "core", 8.5, 0.72),
	{
		name = "Flash",
		picture = "Dot",
		color = "warm",
		clear = 0.35,
		at = JAR,
		rate = 14,
		lasts = { 0.15, 0.25 },
		size = { 5, 6.5 },
		speed = { 0, 0 },
		spread = 0,
		shines = true,
		isOut = function(now: number): boolean
			return flash(now) > 0.35
		end,
	},
}
storm.lamps = { { at = JAR, color = "core", reach = 9, bright = 3, beats = true } }
local sparks: { ShowpieceKit.Band } = {}
storm.bands = sparks
-- The spark is one of two crooked lines, by turns.
local ZIGZAGS = { { 0.35, -0.4, 0.45, -0.25 }, { -0.4, 0.3, -0.35, 0.4 } }
for shape, line in ZIGZAGS do
	local points: { { number } } = {}
	for i = 0, #line + 1 do
		local off = line[i] or 0
		local x = BARREL * (2 * i / (#line + 1) - 1)
		points[i + 1] = { x, off + 0.5 * math.cos(x / BARREL * math.pi / 2), -5.5 - off * 0.8 }
	end
	for i = 1, #points - 1 do
		local a, b = points[i], points[i + 1]
		local way = { b[1] - a[1], b[2] - a[2], b[3] - a[3] }
		-- Each piece fades at its ends, so it reaches into the next one.
		local from = { a[1] - way[1] * 0.3, a[2] - way[2] * 0.3, a[3] - way[3] * 0.3 }
		local to = { b[1] + way[1] * 0.3, b[2] + way[2] * 0.3, b[3] + way[3] * 0.3 }
		table.insert(sparks, {
			name = "Spark",
			color = "hot",
			from = from,
			to = to,
			-- Hardly any pull, so that it stays straight.
			out = { way[1] * 0.05, way[2] * 0.05, way[3] * 0.05 },
			into = { way[1] * 0.05, way[2] * 0.05, way[3] * 0.05 },
			wide = { 0.5, 0.5 },
			clear = { 0, 0 },
			dots = 1,
			runs = 0,
			bright = 2.5,
			shines = 1,
			on = "Climb",
			isOut = function(now: number): boolean
				return now % CLIMB < CLIMB_UP and math.floor(now * 12) % 2 == shape - 1
			end,
		})
	end
end

-- Final Judgment cannon: the two bands of the law turn around the barrel, one each way, and light simmers around the loaded shell.
local law = scene(
	"GodCannon",
	{ hot = { 255, 236, 196 }, warm = { 255, 200, 100 }, core = { 255, 146, 44 } },
	function(name, now)
		return 0, 0, 0, 0, 0, if name == "LawA" then turns(now, 2) else -turns(now, 3)
	end,
	function(now)
		return 0.9 + 0.1 * wave(now, 17)
	end
)
law.bones = { LawA = { at = { 0, 0, 0 } }, LawB = { at = { 0, 0, 0 } } }
law.meshes = { ["Body_Glow.LawA"] = "LawA", ["Body_Glow.LawB"] = "LawB" }
law.air = {
	halo({ 0, 0, -0.8 }, "core", 10, 0.6),
	halo({ 0, 0, -0.8 }, "hot", 5, 0.55),
	halo({ 0, 0, -14.7 }, "core", 7, 0.86),
	motes({ 0, 0, -0.8 }, "warm", 4, { 0.9, 1.6 }, 180, "Top"),
}
-- It ends before the mech, which is 6 studs away.
law.lamps = { { at = { 0, 0, -0.8 }, color = "core", reach = 6, bright = 4, beats = true } }

-- Red Banner launcher: four torn banners stream back from the poles around the breech and sway a little.
local banner = scene(
	"WarlordLauncher",
	{ hot = { 255, 190, 180 }, warm = { 255, 98, 104 }, core = { 255, 59, 78 } },
	function(name, now)
		local i = assert(tonumber(name:sub(-1)))
		local a = math.rad(90 * i - 45)
		local sway = 0.09 * wave(now, 21, i * 1.1) + 0.03 * wave(now, 34, i * 2.3)
		return 0, 0, 0, sway * math.cos(a), sway * math.sin(a), 0
	end,
	function(now)
		return 0.9 + 0.1 * wave(now, 15)
	end
)
local cloths: { ShowpieceKit.Prop } = {}
banner.props = cloths
for i = 1, 4 do
	local a = math.rad(90 * i - 45)
	-- The pole is above the breech, seen from a launcher that is turned by this angle.
	local pole = { -6.2 * math.sin(a), 6.2 * math.cos(a), 13.2 }
	banner.bones[`Banner{i}`] = { at = pole }
	table.insert(cloths, { model = "WarBanner", at = pole, lean = { 0, 0, a }, on = `Banner{i}` })
end
banner.air = { halo({ 0, 0, -13 }, "core", 5, 0.6) }
-- The loaded shell glows deep inside the barrel.
banner.lamps = { { at = { 0, 0, -11.5 }, color = "core", reach = 9, bright = 0.35, beats = true } }

-- Elephant Guard leg: an oil lamp swings on each side. Its flame stays with the leg, so it only swings as far as its bowl is wide.
local elephant = scene(
	"WarlordReverseLeg2",
	{ hot = { 255, 228, 180 }, warm = { 255, 150, 60 }, core = { 255, 122, 30 } },
	function(name, now)
		local late = if name == "LampA" then 0 else 0.9
		return 0, 0, 0, 0.08 * wave(now, 28, late), 0, 0.03 * wave(now, 21, late)
	end,
	function(now)
		return 0.9 + 0.06 * wave(now, 113) + 0.04 * wave(now, 247, 1)
	end
)
elephant.bones = { LampA = { at = { 5, 11.4, -5.7 } }, LampB = { at = { -5, 11.4, -5.7 } } }
elephant.meshes = { ["Body_Accent.LampA"] = "LampA", ["Body_Accent.LampB"] = "LampB" }
elephant.air = { halo({ 5, 7.5, -5.7 }, "core", 4.6, 0.4, "LampA"), halo({ -5, 7.5, -5.7 }, "core", 4.6, 0.4, "LampB") }
elephant.lamps = { { at = { 7, 8, -6.5 }, color = "warm", reach = 13, bright = 1.8, beats = true } }

-- Living Mountain leg: water runs down both sides of the rock, and mist stands where it lands.
local falls = scene(
	"ColossusQuadLeg",
	{ hot = { 208, 234, 255 }, warm = { 190, 238, 246 }, core = { 164, 236, 245 } },
	still,
	function()
		return 1
	end
)
falls.hangs = "Shin"
local water: { ShowpieceKit.Band } = {}
falls.bands = water
-- Where the water runs on one side, from the spring to the point, and how wide it is there.
local WATER = {
	{ 4.7, 10.2, 5.8, 0.9 },
	{ 5.7, 7.4, 7.2, 1.5 },
	{ 5.9, 1.3, 7.3, 1.9 },
	{ 8.4, -1.2, 6.9, 1.6 },
	{ 8.7, -6.2, 6.7, 1.9 },
	{ 10.7, -8.2, 5.4, 1.4 },
	{ 11, -11.6, 4.9, 1.6 },
}
for _, side in { 1, -1 } do
	for i = 1, #WATER - 1 do
		local a, b = WATER[i], WATER[i + 1]
		local from, to = { a[1], a[2], -side * a[3] }, { b[1], b[2], -side * b[3] }
		local way = { to[1] - from[1], to[2] - from[2], to[3] - from[3] }
		local long = math.sqrt(way[1] ^ 2 + way[2] ^ 2 + way[3] ^ 2)
		local pull = { way[1] / 3, way[2] / 3, way[3] / 3 }
		table.insert(water, {
			name = "Water",
			color = "hot",
			from = from,
			to = to,
			out = pull,
			into = pull,
			wide = { a[4], b[4] },
			clear = { 0.6, 0.6 },
			dots = long / 2.2,
			-- Six studs a second everywhere.
			runs = 6 / 2.2,
			bright = 1,
			shines = 0.1,
			light = i == 2 or i == 4,
		})
	end
	for _, land in { WATER[3], WATER[5], WATER[7] } do
		local at = { land[1] + 0.8, land[2] + 0.4, -side * land[3] }
		table.insert(falls.air, puffs("Mist", at, "hot", 1.6, { 1, 2.8 }, 0.72, { 0.2, 0.8 }, 60, "Top"))
	end
end

-- Clouds hang around the peak.
table.insert(
	falls.air,
	puffs("Clouds", { 3.6, 13.6, 0 }, "hot", 3, { 3.4, 5 }, 0.62, { 1.2, 2 }, 90, "Top", { 0, -0.2, 0 })
)

-- Faultline leg: the two halves of the rock slide past each other along the fault, and the light between them comes and goes.
-- How much each fault slants, and how late it slides.
local FAULTS: { [string]: { number } } = { Up = { 0.42, 0 }, Low = { -0.46, 1.4 } }
-- models/parts/CataclysmSkateLeg.py builds the halves this far apart.
local GAP, SLID = 0.39, 0.125
local function half(slant: number, slid: number, gap: number): (number, number)
	local long = math.sqrt(1 + slant * slant)
	return slid / long * 0.5 - slant * gap * 0.3, -(slant * slid / long * 0.5 + gap)
end
local function slide(now: number, late: number): number
	return 0.5 + 0.5 * wave(now, 10, late)
end
local fault = scene(
	"CataclysmSkateLeg",
	{ hot = { 240, 255, 200 }, warm = { 220, 255, 140 }, core = { 184, 240, 58 }, dust = { 141, 115, 88 } },
	function(name, now)
		local own = FAULTS[name:match("^%a+") :: string]
		local side = if name:sub(-1) == "1" then 1 else -1
		local open = slide(now, own[2])
		local eased = open * open * (3 - 2 * open)
		local y, z = half(own[1], -0.5 + 1.25 * eased, 0.28 + 0.22 * open)
		local restY, restZ = half(own[1], SLID, GAP)
		return 0, side * (y - restY), side * (z - restZ), 0, 0, 0
	end,
	function(now)
		return 0.65 + 0.4 * slide(now, 0)
	end
)
fault.meshes = {
	["Body_Secondary.Thigh"] = "Up1",
	["Body_Primary.Thigh"] = "Up2",
	["Body_Secondary.Shin"] = "Low1",
	["Body_Primary.Shin"] = "Low2",
}
for _, name in { "Up1", "Up2", "Low1", "Low2" } do
	fault.bones[name] = { at = { 0, 0, 0 } }
end
fault.air = {}
for _, side in { 1, -1 } do
	local out = side * 5
	table.insert(
		fault.air,
		puffs("Dust", { out, 13, -0.2 }, "dust", 1.6, { 0.6, 2.2 }, 0.75, { 0.1, 0.5 }, 90, "Bottom", { 0, -0.6, 0 })
	)
	table.insert(fault.air, motes({ out, 11, -0.2 }, "warm", 1.5, { 0.3, 0.8 }, 60, "Top"))
end
fault.lamps = { { at = { 6.5, 12, -2 }, color = "core", reach = 16, bright = 1.4, beats = true } }

-- Sunrise leg: the sun stands behind the rose window, and soft rays fall through it on both sides.
local ROSE = { 1.5, 13.6, 0 }
local rose = scene(
	"GodArchSpiderLeg",
	{ hot = { 255, 236, 220 }, warm = { 255, 176, 140 }, core = { 255, 88, 52 } },
	still,
	function(now)
		return 0.9 + 0.1 * wave(now, 15)
	end
)
rose.hangs = "Shin"
rose.lamps = { { at = { 1.5, 13.6, -6 }, color = "warm", reach = 13, bright = 2.5, beats = true } }
local rays: { ShowpieceKit.Line } = {}
rose.lines = rays
for _, side in { 1, -1 } do
	table.insert(rose.air, halo({ ROSE[1], ROSE[2], side * 1.6 }, "core", 9, 0.66))
	table.insert(rose.air, halo({ ROSE[1], ROSE[2], side * 1.7 }, "hot", 2.4, 0.6))
	table.insert(
		rose.air,
		motes(
			{ ROSE[1], ROSE[2], side * 1.8 },
			"warm",
			2.5,
			{ 1, 1.8 },
			40,
			if side > 0 then "Back" else "Front",
			{ 0, -0.2, 0 }
		)
	)
	for i = 0, 4 do
		local a = 2 * math.pi * (i + 0.5) / 5
		local x, y = math.cos(a), math.sin(a)
		local from = { ROSE[1] + 2.6 * x, ROSE[2] + 2.6 * y, side * 1.5 }
		local to = { ROSE[1] + 6.6 * x, ROSE[2] + 6.6 * y - 4, side * 16 }
		table.insert(rays, ray(from, to, "core", 4, 0.1, 2.5))
	end
end

-- World's End leg: a small world hangs in the claws, and a belt of rubble with a moon turns slowly around it.
local WORLD = { 0.4, 8.6, 0 }
local world = scene(
	"ForbiddenSpiderLeg2",
	{ hot = { 255, 200, 150 }, warm = { 255, 128, 62 }, core = { 255, 78, 30 } },
	function(name, now)
		if name == "Tilt" then
			return 0, 0, 0, 0.42, 0, -0.36
		end
		if name == "Trail" then
			return 0.12 * wave(now, 9), 0.3 * wave(now, 13), 0.12 * wave(now, 11, 1), 0, 0, 0
		end
		return 0, 0, 0, 0, turns(now, 1), 0
	end,
	function(now)
		return 0.92 + 0.08 * wave(now, 15)
	end
)
world.bones = { Tilt = { at = WORLD }, Ring = { at = WORLD, on = "Tilt" }, Trail = { at = { 0, 0, 0 } } }
world.props = {
	{ model = "WorldRing", at = WORLD, lean = { 0, 0, 0 }, on = "Ring" },
	{ model = "WorldTrail", at = { 0, 0, 0 }, lean = { 0, 0, 0 }, on = "Trail" },
}
-- The dust between the rubble.
local dust: { ShowpieceKit.Ring } = {}
world.rings = dust
for i, radius in { 7.5, 8.6, 9.6 } do
	table.insert(dust, {
		at = WORLD,
		lean = { 0.42, -0.36 },
		color = if i == 2 then "warm" else "core",
		radius = radius,
		wide = if i == 2 then 2.4 else 1.4,
		streaks = 3 + i,
		turns = 0.02,
		bright = 1,
		clear = 0.25,
		flat = true,
		light = i == 2,
	})
end
-- The glass over the world, and two veils of dust that follow the pieces down the blade.
world.glass = { at = WORLD, radius = 6.6, color = "core", clear = 0.94 }
local veils: { ShowpieceKit.Band } = {}
world.bands = veils
for i, out in { 14.6, 16.4 } do
	table.insert(veils, {
		name = "Veil",
		color = "core",
		from = { 6, 13.5, i - 1.5 },
		to = { out, -15, i - 1.5 },
		out = { out - 4, 1, 0 },
		into = { 0.4, -13, 0 },
		wide = { 2.4, 1.6 },
		clear = { 0.5, 0.85 },
		dots = 1,
		runs = 0,
		bright = 1,
		shines = 0.1,
	})
end
world.air = {
	-- The haze around the world. Its middle is behind the world, so only the soft edge shows.
	{
		name = "Haze",
		picture = "Puff",
		color = "core",
		clear = 0.68,
		at = WORLD,
		rate = 4,
		lasts = { 2, 2 },
		size = { 14, 14 },
		speed = { 0, 0 },
		spread = 0,
		shines = true,
		covers = true,
		light = true,
	},
	-- Embers that sink along the blade.
	motes({ 7.5, 6.5, 0 }, "warm", 5, { 0.4, 1.2 }, 70, "Bottom", { 0.9, -1.6, 0 }),
}
world.lamps = { { at = { 7, 12, -6 }, color = "core", reach = 13, bright = 2.5, beats = true } }

return { gate, storm, law, banner, elephant, falls, fault, rose, world }
