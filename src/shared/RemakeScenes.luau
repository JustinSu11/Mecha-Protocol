--!strict
-- The effects of the first six parts that were remade from the parts guide (docs/models/remakes.md). Justin approved their looks on
-- 2026-12-22, and `src/client/ShowpiecePlayer.luau` plays them. The numbers are Claude's choices, taken from the approved previews.
-- Everything is in studs from the middle of the part, in seconds and in radians. The front of a part is -Z.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, still, wave, turns = SceneTools.scene, SceneTools.still, SceneTools.wave, SceneTools.turns
local halo, motes, puffs, ray = SceneTools.halo, SceneTools.motes, SceneTools.puffs, SceneTools.ray

-- A tongue of flame that shrinks while it flies.
local function flame(
	name: string,
	at: { number },
	color: string,
	size: { number },
	clear: number,
	speed: number,
	to: string
): ShowpieceKit.Air
	return {
		name = name,
		picture = "Puff",
		color = color,
		clear = clear,
		at = at,
		rate = 13,
		lasts = { 0.45, 0.7 },
		size = size,
		speed = { speed * 0.8, speed },
		spread = 4,
		to = to,
		shines = true,
		covers = true,
		light = name == "Flame",
	}
end

-- Water Heater: its burner roars softly out of the back in one long tongue of flame, violet-blue at the root and orange at the end,
-- with thin sparks in it, and the relief valve steams. Boosting adds the big flame of `src/client/ThrusterFlames.luau`.
local heater = scene(
	"JunkThruster",
	{
		hot = { 255, 232, 222 },
		warm = { 255, 98, 14 },
		violet = { 112, 60, 255 },
		core = { 74, 120, 255 },
		steam = { 200, 208, 214 },
	},
	still,
	function(now)
		return 0.9 + 0.07 * wave(now, 97) + 0.05 * wave(now, 211, 1)
	end
)
heater.air = {
	flame("Flame", { 0, 0, 8 }, "violet", { 5.6, 1.6 }, 0.45, 16, "Back"),
	halo({ 0, 0, 8.6 }, "hot", 7, 0.45),
	halo({ 0, 0, 9 }, "violet", 13, 0.5),
	puffs("Steam", { 3.3, 3.4, 3.5 }, "steam", 2.4, { 0.6, 2.4 }, 0.72, { 0.8, 1.4 }, 12, "Back", { 0, 0.5, 0 }),
}
-- One layer of the tongue: a soft ray from the nozzle that thins out to its end.
local function tongue(
	mouth: number,
	finish: number,
	color: string,
	near: number,
	far: number,
	clear: number
): ShowpieceKit.Line
	return {
		from = { 0, 0, finish },
		to = { 0, 0, mouth },
		color = color,
		wide = far,
		spreads = near,
		bright = 2,
		clear = { clear, clear },
		streaks = 0.5,
		speed = 0,
		picture = "Puff",
		light = true,
	}
end
heater.lines = {
	tongue(12, 33, "warm", 5, 2.4, 0),
	tongue(11.5, 26, "warm", 5.4, 2.4, 0),
	tongue(8, 16, "violet", 6.6, 2.2, 0),
	tongue(7.8, 13.5, "core", 5, 1.6, 0),
	tongue(8, 11.5, "hot", 2, 0.8, 0.3),
}
-- Thin sparks: short streaks that light up one after another around the tongue.
local sparks: { ShowpieceKit.Band } = {}
heater.bands = sparks
for i, spark in
	{ { 1.9, 0.6, 12 }, { -1.6, 1.8, 15 }, { 0.4, -2.3, 17 }, { -2.4, -0.8, 20 }, { 1.2, 2.2, 22 }, { -1.3, -1.9, 23 } }
do
	local x, y, z = spark[1], spark[2], spark[3]
	table.insert(sparks, {
		name = "Spark",
		color = if i % 3 == 0 then "hot" else "warm",
		from = { x, y, z },
		to = { x * 1.25, y * 1.25 - 0.3, z + 1.6 },
		out = { x * 0.08, y * 0.08, 0.7 },
		into = { x * 0.08, y * 0.08 - 0.2, 0.7 },
		wide = { 0.13, 0.03 },
		clear = { 0, 0.5 },
		dots = 1,
		runs = 1.5,
		bright = 3,
		shines = 1,
		isOut = function(now: number): boolean
			return math.floor(now * 6 + i * 1.7) % 3 == 0
		end,
		light = i <= 2,
	})
end
heater.lamps = { { at = { 0, 0, 10 }, color = "warm", reach = 16, bright = 4, beats = true } }

-- Turbo Fan: a column of air and light stands under the wheel, and the snout draws air in. The wheel itself is a mesh marked Fan,
-- which `src/client/Walk.luau` spins.
local SNOUT = { 7.4, 0.2, -2 }
-- The wheel stands beside the middle of the block.
local WHEEL = -0.8
local turbo = scene(
	"StreetHoverPad",
	{
		hot = { 214, 246, 255 },
		warm = { 120, 214, 250 },
		core = { 40, 180, 240 },
		steam = { 196, 214, 226 },
	},
	still,
	function(now)
		return 0.93 + 0.07 * wave(now, 38)
	end
)
turbo.air = {
	{
		name = "Wash",
		picture = "Puff",
		color = "warm",
		clear = 0.86,
		at = { WHEEL, -3.6, 0 },
		rate = 7,
		lasts = { 0.8, 1.1 },
		size = { 7, 16 },
		speed = { 11, 14 },
		spread = 12,
		to = "Bottom",
		shines = true,
		covers = true,
		light = true,
	},
	halo({ WHEEL, -3.8, 0 }, "warm", 13, 0.55),
	motes({ WHEEL, -3.6, 0 }, "hot", 1.5, { 6, 10 }, 26, "Bottom"),
	puffs("Mist", { WHEEL, -15, 0 }, "steam", 4, { 5, 10 }, 0.45, { 2, 4 }, 85, "Bottom", { 0, 1, 0 }),
	halo({ SNOUT[1], SNOUT[2], SNOUT[3] }, "core", 6, 0.6),
}
turbo.lines = {
	-- The cone of air: narrow under the wheel and flared towards the ground.
	ray({ WHEEL, -3.4, 0 }, { WHEEL, -19, 0 }, "warm", 17, 0.55),
	ray({ WHEEL, -3.4, 0 }, { WHEEL, -14, 0 }, "hot", 7, 0.62),
	-- What flows into the snout, from wide to narrow.
	ray({ SNOUT[1], SNOUT[2], SNOUT[3] }, { SNOUT[1] + 3.4, SNOUT[2], SNOUT[3] - 7.2 }, "warm", 5, 0.55),
}
-- Three wide, faint bands of air that turn down around the cone.
local swirls: { ShowpieceKit.Band } = {}
turbo.bands = swirls
for i = 0, 2 do
	local a = i * 2 * math.pi / 3
	local b = a + 1.7
	local top, low = 3.4, 7
	table.insert(swirls, {
		name = "Swirl",
		color = "warm",
		from = { WHEEL + math.cos(a) * top, -4.5, math.sin(a) * top },
		to = { WHEEL + math.cos(b) * low, -16, math.sin(b) * low },
		out = { -math.sin(a) * 4, -4, math.cos(a) * 4 },
		into = { -math.sin(b) * 5, -4, math.cos(b) * 5 },
		wide = { 2.6, 6.5 },
		clear = { 0.78, 1 },
		dots = 1,
		runs = 0.8,
		bright = 1,
		shines = 0.8,
		light = true,
	})
end
turbo.lamps = { { at = { WHEEL, -5.5, 0 }, color = "core", reach = 14, bright = 3, beats = true, to = "Bottom" } }

-- Longbow: the barrel slides back half a stud on its two bows and comes forward again, like a breath. The strings slide with it
-- through the eyes at the tips of the bows (models/parts/MilitaryCannon.py), which stand still.
local PULL = 0.5
local bow = scene(
	"MilitaryCannon",
	{ hot = { 255, 232, 200 }, warm = { 255, 176, 96 }, core = { 255, 140, 50 }, smoke = { 150, 152, 156 } },
	function(_, now)
		local back = 0.5 - 0.5 * math.cos(turns(now, 22))
		return 0, 0, PULL * back * back * (3 - 2 * back), 0, 0, 0
	end,
	function(now)
		return 0.8 - 0.2 * math.cos(turns(now, 22))
	end
)
bow.bones = { Slide = { at = { 0, 0, 0 } } }
bow.meshes = { ["Body_Primary.Slide"] = "Slide", ["Body_Detail.Slide"] = "Slide" }
bow.air = {
	puffs("Smoke", { 0, 0.4, -17.8 }, "smoke", 3, { 0.9, 3.4 }, 0.55, { 0.8, 1.4 }, 14, "Top"),
	motes({ 0, 0.3, -17.6 }, "warm", 2.5, { 1.2, 1.8 }, 16, "Top"),
	halo({ 2.95, 0, -5 }, "core", 3.2, 0.35),
	halo({ 0, 0, -18 }, "core", 2.6, 0.6, "Slide"),
}
-- Its reach ends before the mech.
bow.lamps = { { at = { 2.95, 0, -5 }, color = "core", reach = 6, bright = 2, beats = true } }
-- The lens of the sight looks ahead along the barrel.
bow.lines = { ray({ 3.4, 0, -5 }, { 4.6, 0, -20 }, "warm", 1.2, 0.72) }

-- Skullcracker: the cracks of the boss never cool. Their heat swells and sinks like a breath, and a few sparks creep out.
local HIT = { 1.3, 0.8, -3.4 }
local skull = scene(
	"WarlordRamPlate",
	{ hot = { 255, 214, 160 }, warm = { 255, 138, 66 }, core = { 255, 88, 30 }, smoke = { 84, 52, 42 } },
	still,
	function(now)
		return 0.86 + 0.22 * wave(now, 24)
	end
)
skull.air = {
	halo(HIT, "core", 13, 0.55),
	halo(HIT, "warm", 6, 0.4),
	halo(HIT, "hot", 2.6, 0.2),
	motes(HIT, "warm", 7, { 1, 2.4 }, 60, "Top", { 0, 0.4, 0 }),
	puffs("Heat", { 0, 2, -2.5 }, "smoke", 3.5, { 1.4, 4.4 }, 0.74, { 1.2, 1.8 }, 40, "Top"),
}
skull.lamps = { { at = { 1.3, 0.8, -5.8 }, color = "core", reach = 14, bright = 3, beats = true, to = "Front" } }

-- Solar Flare: loops of plasma stand on a small sun, and burnt wall tiles circle in its field.
local SUN = 2.7
local flare = scene(
	"CataclysmEmp",
	{ hot = { 255, 226, 140 }, warm = { 255, 170, 40 }, core = { 255, 40, 70 } },
	function(name, now)
		if name == "Loops" then
			return 0, 0, 0, 0, turns(now, 2), 0
		end
		return 0, 0.15 * wave(now, 15), 0, 0, turns(now, 3), 0
	end,
	function(now)
		return 0.9 + 0.12 * wave(now, 19)
	end
)
flare.bones = { HaloA = { at = { 0, 0, 0 } }, Loops = { at = { 0, 0, 0 } } }
flare.meshes = { ["Body_Secondary.HaloA"] = "HaloA" }
flare.air = {
	-- The wide red glow around the whole part.
	halo({ 0, 0, 0 }, "core", 30, 0.5),
	halo({ 0, 0, 0 }, "core", 18, 0.3),
	halo({ 0, 0, 0 }, "warm", 7.6, 0.55),
	motes({ 0, 0, 0 }, "hot", 6, { 1.8, 3 }, 180, "Top"),
}
-- Warm, because its pink light looked like another part's on the block beside it.
flare.lamps = { { at = { 0, 0, 0 }, color = "warm", reach = 14, bright = 3, beats = true } }
local loops: { ShowpieceKit.Band } = {}
flare.bands = loops
-- Where each loop stands around the sun, how high up on it, how it leans, and how far its feet are apart. All in radians.
for i, stand in
	{
		{ 0.2, 0.35, 0.5, 0.42 },
		{ 1.5, -0.3, -0.7, 0.36 },
		{ 2.7, 0.1, 1.1, 0.5 },
		{ 3.9, 0.5, -0.3, 0.38 },
		{ 5.1, -0.45, 0.8, 0.46 },
	}
do
	local around, high, lean, apart = stand[1], stand[2], stand[3], stand[4]
	local function foot(side: number): { number }
		local a, h = around + side * apart * math.cos(lean), high + side * apart * 0.8 * math.sin(lean)
		return { math.cos(a) * math.cos(h), math.sin(h), math.sin(a) * math.cos(h) }
	end
	local from, to = foot(-1), foot(1)
	local tall = 3.4 + 1.4 * (i % 3)
	for layer, wide in { 0.35, 1 } do
		local reach = tall * (if layer == 1 then 1 else 1.12)
		table.insert(loops, {
			name = "Loop",
			color = if layer == 1 then "warm" else "core",
			from = { from[1] * SUN, from[2] * SUN, from[3] * SUN },
			to = { to[1] * SUN, to[2] * SUN, to[3] * SUN },
			out = { from[1] * reach, from[2] * reach, from[3] * reach },
			into = { -to[1] * reach, -to[2] * reach, -to[3] * reach },
			wide = { wide, wide },
			clear = { 0.15, 0.15 },
			dots = 3,
			runs = 0.35,
			bright = 1.6,
			-- Any more light than this and the loops vanish in front of the bright sky.
			shines = 0.1,
			on = "Loops",
			light = layer == 1,
		})
	end
end

-- Sun Disc: light stands in the gaps between its stones and rolls with them, and the gold blades in front of the gaps breathe.
local MIDDLE = 0.85
local disc = scene(
	"GodWheel",
	{ hot = { 255, 240, 200 }, warm = { 255, 208, 120 }, core = { 255, 190, 70 } },
	function(_, now)
		return 0.15 * wave(now, 21), 0, 0, 0, 0, 0
	end,
	function(now)
		return 0.92 + 0.08 * wave(now, 19)
	end
)
disc.bones = { HaloA = { at = { MIDDLE, 0, 0 } } }
disc.meshes = { ["Body_Accent.HaloA"] = "HaloA" }
disc.air = {
	halo({ MIDDLE + 2.5, 0, 0 }, "core", 19, 0.6),
	halo({ MIDDLE + 2.8, 0, 0 }, "hot", 6, 0.62),
	motes({ MIDDLE + 2, 0, 0 }, "warm", 5, { 2, 3.4 }, 180, "Top"),
}
disc.lamps = { { at = { 5.5, 0, 0 }, color = "warm", reach = 14, bright = 2, beats = true } }
local beams: { ShowpieceKit.Line } = {}
disc.lines = beams
for i = 1, 12 do
	local a = 2 * math.pi * (i - 0.5) / 12
	local y, z = math.sin(a), math.cos(a)
	table.insert(beams, ray({ MIDDLE, y * 8, z * 8 }, { MIDDLE, y * 16.5, z * 17 }, "warm", 2.6, 0.25))
end

return { heater, turbo, bow, skull, flare, disc }
