--!strict
-- The effects of the flak guns from Siege up that were remade from the parts guide, in the format of `RemakeScenes`. The numbers are Claude's choices,
-- taken from the approved previews.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave, turns = SceneTools.scene, SceneTools.wave, SceneTools.turns
local halo, motes, puffs, ray = SceneTools.halo, SceneTools.motes, SceneTools.puffs, SceneTools.ray

-- Vulture's Bane: the oil in the lantern rolls inside its turning cage, small flames rise through the bars, sparks fall from it
-- and thin smoke climbs.
local LAMP = -4.1
local vulture = scene(
	"WarlordFlak",
	{ hot = { 255, 214, 140 }, warm = { 255, 138, 50 }, core = { 255, 96, 24 }, smoke = { 70, 52, 46 } },
	function(name, now)
		return 0, 0, 0, 0, 0, if name == "Cage" then turns(now, 4) else -turns(now, 3)
	end,
	function(now)
		return 0.95 + 0.09 * wave(now, 25) + 0.05 * wave(now, 113, 1)
	end
)
vulture.bones = { Cage = { at = { 0, 0, LAMP } }, Oil = { at = { 0, 0, LAMP } } }
vulture.meshes = { ["Body_Accent.HaloA"] = "Cage", ["Body_Glow.HaloA"] = "Oil" }
vulture.air = {
	halo({ 0.6, 0, LAMP }, "core", 7, 0.62),
	halo({ 1.9, 0, LAMP }, "warm", 3.6, 0.6),
	{
		name = "Flames",
		picture = "Puff",
		color = "warm",
		clear = 0.45,
		at = { 0.6, 1.9, LAMP },
		rate = 8,
		lasts = { 0.9, 1.3 },
		size = { 1.8, 0.5 },
		speed = { 1.4, 2.4 },
		spread = 22,
		to = "Top",
		shines = true,
		covers = true,
		light = true,
	},
	-- The sparks that fall out of the bottom of the cage.
	{
		name = "Sparks",
		picture = "Dot",
		color = "warm",
		clear = 0,
		at = { 1.2, -1.9, LAMP },
		rate = 9,
		lasts = { 1.2, 1.8 },
		size = { 0.85, 0.35 },
		speed = { 0.6, 1.4 },
		spread = 40,
		pull = { 0, -3.4, 0 },
		to = "Bottom",
		shines = true,
	},
	puffs("Smoke", { 0, 2.8, LAMP }, "smoke", 2.2, { 1.2, 3.4 }, 0.72, { 1, 1.6 }, 14, "Top"),
}
vulture.lamps = { { at = { 4, 0, LAMP }, color = "warm", reach = 13, bright = 3, beats = true } }

-- Meteor Shower: six white-hot shells ride two tilted brass rings around a layered knot of fire, each with a short tail.
-- Ribbons of fire wind round the knot.
local KNOT = { 2.1, 0, 6 }
-- Each ring: two directions that span it, its radius, where its first shell is, which way they go, how often in 120 s, and
-- the one angle that leans the x axis onto the axle of the ring (around z for the first ring, around y for the second).
local ORBITS = {
	{
		u = { 0, 0, -1 },
		v = { 0.695, 0.719, 0 },
		out = { 0.719, -0.695, 0 },
		radius = 4.65,
		first = 0.5,
		way = 1,
		count = 3,
	},
	{
		u = { 0.766, 0, -0.643 },
		v = { 0, 1, 0 },
		out = { 0.643, 0, 0.766 },
		radius = 3.95,
		first = 1.25,
		way = -1,
		count = 4,
	},
}
local LEAN_A, LEAN_B = -math.rad(44), -math.rad(50)

local meteor = scene(
	"CataclysmFlak",
	{ hot = { 255, 232, 150 }, warm = { 255, 138, 36 }, core = { 255, 84, 60 } },
	-- A turn around a leaning axle is: lean the axle onto x, turn around x, and lean it back.
	function(name, now)
		if name == "Knot" then
			return 0, 0, 0, -turns(now, 3), 0, 0
		elseif name == "LeanA" or name == "BackA" then
			return 0, 0, 0, 0, 0, if name == "LeanA" then LEAN_A else -LEAN_A
		elseif name == "LeanB" or name == "BackB" then
			return 0, 0, 0, 0, if name == "LeanB" then LEAN_B else -LEAN_B, 0
		end
		local orbit = ORBITS[if name == "SpinA" then 1 else 2]
		return 0, 0, 0, orbit.way * turns(now, orbit.count), 0, 0
	end,
	function(now)
		return 0.95 + 0.09 * wave(now, 23) + 0.04 * wave(now, 101, 1)
	end
)
meteor.bones = {
	Knot = { at = KNOT },
	LeanA = { at = KNOT },
	SpinA = { at = KNOT, on = "LeanA" },
	BackA = { at = KNOT, on = "SpinA" },
	LeanB = { at = KNOT },
	SpinB = { at = KNOT, on = "LeanB" },
	BackB = { at = KNOT, on = "SpinB" },
}
meteor.meshes = { ["Body_Glow.HaloA"] = "BackA", ["Body_Glow.HaloB"] = "BackB" }
meteor.air = {
	halo({ 2.4, 0, 6 }, "core", 8.4, 0.9),
	halo({ 3.5, 0, 6 }, "hot", 2.8, 0.66),
	{
		name = "Licks",
		picture = "Puff",
		color = "warm",
		clear = 0.8,
		at = { 2.4, 0.8, 6 },
		rate = 5,
		lasts = { 0.8, 1.3 },
		size = { 2.2, 0.7 },
		speed = { 0.8, 1.6 },
		spread = 50,
		to = "Top",
		shines = true,
		covers = true,
		light = true,
	},
	motes({ 2.6, 0, 6 }, "hot", 4, { 2, 3.4 }, 180, "Top"),
}
meteor.lamps = { { at = { 5.2, 0, 6 }, color = "warm", reach = 13, bright = 2.5, beats = true } }
local flames: { ShowpieceKit.Band } = {}
meteor.bands = flames

-- A band of fire along a circle around the knot, in the plane of `u` and `v`, from the angle `from` to the angle `to`.
local function arc(
	u: { number },
	v: { number },
	radius: number,
	from: number,
	to: number,
	color: string,
	wide: { number },
	clear: { number }
): ShowpieceKit.Band
	local function at(a: number): { number }
		local point = {}
		for i = 1, 3 do
			point[i] = KNOT[i] + radius * (u[i] * math.cos(a) + v[i] * math.sin(a))
		end
		return point
	end
	local reach = 4 / 3 * math.tan(math.abs(to - from) / 4) * radius * (if to > from then 1 else -1)
	local function along(a: number): { number }
		local way = {}
		for i = 1, 3 do
			way[i] = reach * (v[i] * math.cos(a) - u[i] * math.sin(a))
		end
		return way
	end
	return {
		name = "Flames",
		color = color,
		from = at(from),
		to = at(to),
		out = along(from),
		into = along(to),
		wide = wide,
		clear = clear,
		dots = 6,
		runs = 0.6,
		bright = 1.4,
		shines = 0.5,
		light = true,
	}
end

for k, orbit in ORBITS do
	for i = 0, 2 do
		-- The tail of each shell: orange and wide, with a short yellow middle.
		local a = 2 * math.pi * i / 3 + orbit.first
		local start = a - orbit.way * 1.1 / orbit.radius
		local function back(length: number): number
			return start - orbit.way * length / orbit.radius
		end
		local tail = arc(orbit.u, orbit.v, orbit.radius, start, back(3.8), "warm", { 1.5, 0.2 }, { 0.05, 0.8 })
		local inside = arc(orbit.u, orbit.v, orbit.radius, start, back(2), "hot", { 0.75, 0.15 }, { 0, 0.6 })
		for _, band in { tail, inside } do
			band.on = if k == 1 then "BackA" else "BackB"
			-- Off the brass, on the side that looks away from the mech, or the ring hides the bright middle.
			for axis = 1, 3 do
				band.from[axis] += 0.55 * orbit.out[axis]
				band.to[axis] += 0.55 * orbit.out[axis]
			end
			-- One dot that stays is a soft streak. More of them look like beads on a bend this short.
			band.dots, band.runs, band.bright = 1, 0, 1.5
			table.insert(flames, band)
		end
	end
end
for i = 0, 2 do
	local a = 2 * math.pi * i / 3
	local ribbon = arc(
		{ 0, 0, -1 },
		{ 0, 1, 0 },
		2.2 + 0.2 * i,
		a,
		a + 1.8,
		if i == 1 then "hot" else "warm",
		{ 0.3, 0.06 },
		{ 0.3, 0.8 }
	)
	ribbon.on = "Knot"
	table.insert(flames, ribbon)
end

-- Lightkeeper: the lens and its cage turn around the lamp between the barrels, two long soft beams go around with them, and gold
-- dust rises in the warm air.
local LENS = 0.6
local keeper = scene(
	"GodFlak",
	{ hot = { 255, 246, 214 }, warm = { 255, 206, 110 }, core = { 255, 176, 52 } },
	function(_, now)
		return 0, 0, 0, 0, turns(now, 4), 0
	end,
	function(now)
		return 0.93 + 0.08 * wave(now, 18) + 0.03 * wave(now, 97, 1)
	end
)
keeper.bones = { Glass = { at = { 0.5, 0, LENS } }, Cage = { at = { 0.5, 0, LENS } } }
keeper.meshes = { ["Body_Glow.HaloA"] = "Glass", ["Body_Accent.HaloA"] = "Cage" }
keeper.air = {
	halo({ 4, 0, LENS }, "core", 10, 0.82),
	halo({ 4.2, 0, LENS }, "hot", 2.4, 0.78),
	{
		name = "Dust",
		picture = "Dot",
		color = "warm",
		clear = 0.05,
		at = { 2.4, -1.6, LENS },
		rate = 6,
		lasts = { 3, 4.4 },
		size = { 0.45, 0.15 },
		speed = { 0.7, 1.6 },
		spread = 75,
		pull = { 0, 0.35, 0 },
		to = "Top",
		shines = true,
		covers = true,
		light = true,
	},
}
keeper.lamps = { { at = { 5, 0, LENS }, color = "warm", reach = 13, bright = 2, beats = true } }
local beams: { ShowpieceKit.Band } = {}
keeper.bands = beams
for _, side in { 1, -1 } do
	table.insert(beams, {
		name = "Beam",
		color = "warm",
		from = { 0.5 + 2.8 * side, 0, LENS },
		to = { 0.5 + 11 * side, 0, LENS },
		out = { 2 * side, 0, 0 },
		into = { 2 * side, 0, 0 },
		wide = { 1, 3 },
		clear = { 0.66, 1 },
		dots = 1,
		runs = 0,
		bright = 1.3,
		shines = 0.8,
		on = "Glass",
		light = true,
	})
end
-- The points of the two flash cones catch the light.
table.insert(keeper.air, halo({ 0, 4.55, -15 }, "hot", 1.8, 0.45))
table.insert(keeper.air, halo({ 0, -4.55, -15 }, "hot", 1.8, 0.45))

-- Icarus: a blue-white star boils between two charred wings and turns slowly inside its two rings. Loops of plasma stand on it,
-- it draws threads of molten light out of the feathers, and the feather edges burn, drip and throw sparks.
local STAR = 2.2
local AT = 0.9
local icarus = scene("ForbiddenFlak", {
	hot = { 236, 244, 255 },
	warm = { 255, 104, 24 },
	core = { 58, 116, 255 },
	haze = { 150, 120, 255 },
	red = { 255, 48, 10 },
}, function(name, now)
	if name == "Rings" or name == "Loops" then
		return 0, 0, 0, turns(now, if name == "Rings" then 4 else 3), 0, 0
	end
	return 0, 0, 0, 0, turns(now, 3), 0
end, function(now)
	return 0.98 + 0.1 * wave(now, 17) + 0.04 * wave(now, 97, 1)
end)
local HEART = { AT, 0, STAR }
icarus.bones = { Star = { at = HEART }, Rings = { at = HEART }, Loops = { at = HEART } }
icarus.meshes = { ["Body_Glow.HaloA"] = "Star", ["Body_Accent.HaloA"] = "Rings" }
icarus.air = {
	halo({ AT + 3, 0, STAR }, "hot", 5.6, 0.45),
	halo({ AT + 3.2, 0, STAR }, "core", 11.5, 0.38),
	halo({ AT + 3.1, 0, STAR }, "haze", 16, 0.62),
}
-- The tips of the upper wing as the feathers end: how far to the side, how high and how far back. The lower wing mirrors it.
local TIPS = { { 0.5, 1.7, 11.2 }, { 1.5, 3.8, 13.4 }, { 2.5, 5.7, 14.6 }, { 3.5, 6.9, 14.6 } }
for _, side in { 1, -1 } do
	for _, tip in { TIPS[2], TIPS[4] } do
		table.insert(icarus.air, {
			name = "Burn",
			picture = "Puff",
			color = "warm",
			clear = 0.35,
			at = { tip[1], side * tip[2], tip[3] - 0.6 },
			rate = 4,
			lasts = { 0.6, 0.9 },
			size = { 1.5, 0.4 },
			speed = { 1.2, 2.2 },
			spread = 25,
			to = "Back",
			shines = true,
			covers = true,
			light = true,
		})
	end
	-- Molten metal drips from the feathers.
	table.insert(icarus.air, {
		name = "Drips",
		picture = "Dot",
		color = "warm",
		clear = 0,
		at = { 1.2, side * 2.4, 11 },
		rate = 2.2,
		lasts = { 1.6, 2.2 },
		size = { 0.7, 0.35 },
		speed = { 0.3, 0.9 },
		spread = 60,
		pull = { 0, -2.6, 0 },
		to = "Bottom",
		shines = true,
		covers = true,
	})
end
table.insert(icarus.air, motes({ AT + 1, 0, STAR }, "hot", 1.8, { 1.8, 3 }, 180, "Top"))
table.insert(icarus.air, motes({ 1.5, 0, 11 }, "red", 1.8, { 2.5, 4 }, 70, "Back", { 0, 0.6, 0 }))
icarus.lamps = {
	{ at = { 4.8, 0, STAR }, color = "core", reach = 15, bright = 5, beats = true },
	{ at = { 3.6, 0, 11 }, color = "red", reach = 9, bright = 2 },
}
local light: { ShowpieceKit.Band } = {}
icarus.bands = light

-- A thread of molten light that the star draws out of a feather tip. It bows outwards and pulses on its way in.
for _, side in { 1, -1 } do
	for i, tip in TIPS do
		local from = { tip[1], side * tip[2], tip[3] }
		local high = side * (if i == 1 then 1.5 else 2.3)
		table.insert(light, {
			name = "Feed",
			color = if i % 2 == 0 then "warm" else "red",
			from = from,
			to = { AT + 1.2, high * 0.8, STAR + 1.6 },
			out = { 0.6, side * 1.4, -4 },
			into = { -0.6, -side * 1.4, -2.4 },
			wide = { 0.22, 0.5 },
			clear = { 0.45, 0.1 },
			dots = 3,
			runs = 0.5,
			bright = 1.5,
			shines = 0.5,
			light = i == 2,
		})
	end
end

-- Loops of plasma that stand on the star and turn around it.
for i = 0, 4 do
	local a = 2 * math.pi * i / 5
	local function at(angle: number, out: number): { number }
		return { AT + out, 2.5 * math.sin(angle), STAR - 2.5 * math.cos(angle) }
	end
	local tall = 1.8 + 0.6 * (i % 3)
	table.insert(light, {
		name = "Loop",
		color = if i % 2 == 0 then "hot" else "core",
		from = at(a, 0.5),
		to = at(a + 0.8, 0.5),
		out = { 0.8, tall * math.sin(a), -tall * math.cos(a) },
		into = { -0.8, -tall * math.sin(a + 0.8), tall * math.cos(a + 0.8) },
		wide = { 0.45, 0.45 },
		clear = { 0.15, 0.15 },
		dots = 3,
		runs = 0.35,
		bright = 1.5,
		shines = 0.5,
		on = "Loops",
		light = true,
	})
end

-- The long thin streaks of light that the star throws along the barrels, to the front and to the back.
icarus.lines = {
	ray({ AT + 3.4, 0, STAR }, { AT + 3.4, 0, STAR - 8.5 }, "hot", 1.1, 0.3, 1.3),
	ray({ AT + 3.4, 0, STAR }, { AT + 3.4, 0, STAR + 7 }, "haze", 1.1, 0.35, 1.3),
}

-- Arrow Storm: the two spoked wheels turn, light runs along the chain with its darts, and the forge behind them boils, throws
-- sparks and smokes a little.
local ROUND = 3.55
local FRONT, REAR = 1.9, 10.4
local storm = scene(
	"SiegeFlak",
	{ hot = { 255, 232, 160 }, warm = { 255, 150, 40 }, core = { 255, 104, 16 }, smoke = { 76, 66, 62 } },
	function(_, now)
		return 0, 0, 0, turns(now, 4), 0, 0
	end,
	function(now)
		return 0.95 + 0.1 * wave(now, 27) + 0.06 * wave(now, 131, 1)
	end
)
storm.bones = { WheelA = { at = { 2.75, 0, REAR } }, WheelB = { at = { 2.75, 0, FRONT } } }
storm.meshes = { ["Body_Detail.HaloA"] = "WheelA", ["Body_Detail.HaloB"] = "WheelB" }
storm.air = {
	halo({ 4.4, -0.3, 6.1 }, "core", 8.5, 0.62),
	halo({ 4.2, -0.6, 6.1 }, "hot", 3.4, 0.45),
	{
		name = "Embers",
		picture = "Dot",
		color = "warm",
		clear = 0,
		at = { 2.6, -0.6, 6.1 },
		rate = 8,
		lasts = { 1.4, 2.4 },
		size = { 0.55, 0.15 },
		speed = { 1.4, 2.8 },
		spread = 40,
		pull = { 0.3, 0.6, 0 },
		to = "Top",
		shines = true,
		covers = true,
		light = true,
	},
	puffs("Smoke", { -1.2, 4.6, 1.5 }, "smoke", 2, { 0.9, 2.8 }, 0.72, { 1, 1.6 }, 14, "Top"),
}
storm.lamps = { { at = { 5.4, 0, 6 }, color = "warm", reach = 12, bright = 3, beats = true } }

-- Light runs along the two straight runs and around the two ends of the chain.
local chain: { ShowpieceKit.Band } = {}
storm.bands = chain
local KAPPA = 4 / 3 * ROUND
for _, run in
	{
		{ { ROUND, REAR }, { ROUND, FRONT }, { 0, -2.8 }, { 0, -2.8 } },
		{ { ROUND, FRONT }, { -ROUND, FRONT }, { 0, -KAPPA }, { 0, KAPPA } },
		{ { -ROUND, FRONT }, { -ROUND, REAR }, { 0, 2.8 }, { 0, 2.8 } },
		{ { -ROUND, REAR }, { ROUND, REAR }, { 0, KAPPA }, { 0, -KAPPA } },
	}
do
	local from, to, out, into = run[1], run[2], run[3], run[4]
	table.insert(chain, {
		name = "Chain",
		color = "hot",
		from = { 4.3, from[1], from[2] },
		to = { 4.3, to[1], to[2] },
		out = { 0, out[1], out[2] },
		into = { 0, into[1], into[2] },
		wide = { 0.3, 0.3 },
		clear = { 0.72, 0.72 },
		dots = 3,
		runs = 0.4,
		bright = 1.2,
		shines = 0.8,
	})
end

-- Empty Sky: the burnt heart turns inside the peeling globe, the beaded ring turns round its waist, sparks leave it through the
-- torn side and grey ash lifts off.
local GLOBE = 5.0
local sky = scene("ExtinctionFlak", {
	hot = { 255, 214, 140 },
	warm = { 255, 132, 40 },
	core = { 255, 86, 18 },
	ash = { 168, 162, 158 },
	smoke = { 126, 120, 118 },
}, function(name, now)
	return 0, 0, 0, 0, turns(now, if name == "Heart" then 3 else -3), 0
end, function(now)
	return 0.95 + 0.11 * wave(now, 19) + 0.04 * wave(now, 89, 1)
end)
sky.bones = { Heart = { at = { 0.7, 0, GLOBE } }, Ring = { at = { 0.7, -1.1, GLOBE } } }
sky.meshes = { ["Body_Glow.HaloA"] = "Heart", ["Body_Accent.HaloA"] = "Ring" }

-- A flake of ash that lifts off and drifts away.
local function flakes(at: { number }, rate: number): ShowpieceKit.Air
	return {
		name = "Ash",
		picture = "Dot",
		color = "ash",
		clear = 0.1,
		at = at,
		rate = rate,
		lasts = { 3, 4.4 },
		size = { 0.6, 0.4 },
		speed = { 0.6, 1.3 },
		spread = 70,
		pull = { 0.1, 0.25, 0.15 },
		to = "Top",
		light = true,
	}
end

sky.air = {
	halo({ 4.4, 0, GLOBE }, "core", 9.5, 0.62),
	halo({ 4.2, -0.6, GLOBE }, "hot", 3.6, 0.52),
	{
		name = "Sparks",
		picture = "Dot",
		color = "warm",
		clear = 0,
		at = { 3.6, 0.6, GLOBE },
		rate = 5,
		lasts = { 2, 3 },
		size = { 0.6, 0.15 },
		speed = { 1.2, 2.4 },
		spread = 70,
		pull = { 0, 0.5, 0 },
		to = "Top",
		shines = true,
		covers = true,
		light = true,
	},
	flakes({ 1.8, 2.6, GLOBE }, 2),
	flakes({ 0.6, 5.2, -9 }, 1.1),
	flakes({ 0.6, -3.4, -9 }, 1.1),
	puffs("Smoke", { 0, 4.6, -14.6 }, "smoke", 1.1, { 0.9, 2.8 }, 0.74, { 0.7, 1.2 }, 14, "Top"),
	puffs("Smoke", { 0, -4.1, -14.6 }, "smoke", 1.1, { 0.9, 2.8 }, 0.74, { 0.7, 1.2 }, 14, "Top"),
}
sky.lamps = { { at = { 5.6, 0.5, GLOBE }, color = "warm", reach = 14, bright = 3, beats = true } }

return { vulture, meteor, keeper, icarus, storm, sky }
