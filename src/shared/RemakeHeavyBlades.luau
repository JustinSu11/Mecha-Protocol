--!strict
-- The effects of the blades from Warlord up that were remade from the parts guide, in the format of `RemakeScenes`. The numbers are Claude's choices,
-- taken from the approved previews.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave, turns = SceneTools.scene, SceneTools.wave, SceneTools.turns
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs

-- A soft streak of light that lies on an edge or in a channel. `out` and `into` bend it.
local function streak(
	from: { number },
	to: { number },
	out: { number },
	into: { number },
	color: string,
	wide: number,
	clear: number,
	bright: number,
	dots: number,
	runs: number
): ShowpieceKit.Band
	return {
		name = "Streak",
		color = color,
		from = from,
		to = to,
		out = out,
		into = into,
		wide = { wide, wide },
		clear = { clear, clear },
		dots = dots,
		runs = runs,
		bright = bright,
		shines = 0.5,
		light = true,
	}
end

-- A soft ball of light that comes and goes.
local function glint(
	at: { number },
	color: string,
	size: number,
	clear: number,
	isOut: (number) -> boolean
): ShowpieceKit.Air
	local made = halo(at, color, size, clear)
	made.name, made.lasts, made.isOut = "Glint", { 0.7, 0.7 }, isOut
	return made
end

-- Divine Verdict: white-hot light runs round its edge, the sun in the drum burns, its wheels turn and the tablets of law sway
-- round the root of the blade.
local verdict = scene(
	"GodBlade",
	{ hot = { 255, 244, 205 }, warm = { 255, 210, 100 }, core = { 255, 170, 36 } },
	function(name, now)
		if name == "HaloA" then
			return 0, 0, 0, turns(now, 4), 0, 0
		end
		return 0, 0, 0.25 * wave(now, 15, 1), 0, 0, 0.22 * wave(now, 11)
	end,
	function(now)
		return 0.93 + 0.08 * wave(now, 19)
	end
)
verdict.bones = { HaloA = { at = { 0, 0, 15 } }, HaloB = { at = { 0, 0, 5.6 } } }
verdict.meshes = {
	["Body_Accent.HaloA"] = "HaloA",
	["Body_Detail.HaloB"] = "HaloB",
	["Body_Glow.HaloB"] = "HaloB",
}
verdict.air = {
	halo({ 2, 0, 15 }, "core", 9, 0.68),
	halo({ -2, 0, 15 }, "core", 9, 0.68),
	halo({ 2, 0, 15 }, "hot", 3, 0.5),
	halo({ -2, 0, 15 }, "hot", 3, 0.5),
	motes({ 0, 4.6, -1 }, "hot", 2.5, { 0.6, 1.4 }, 70, "Top"),
	motes({ 0, -4.6, -6 }, "warm", 2, { 0.6, 1.4 }, 70, "Bottom"),
}
verdict.bands = {
	-- The glow that lies on the sharp line of the edge, and across its hollow end.
	streak({ 0, 4.6, 6 }, { 0, 6.1, -21.6 }, { 0, -0.4, -9 }, { 0, -0.5, -9 }, "warm", 1.2, 0.68, 1.2, 1, 0),
	streak({ 0, -4.6, 6 }, { 0, -6.1, -21.6 }, { 0, 0.4, -9 }, { 0, 0.5, -9 }, "warm", 1.2, 0.68, 1.2, 1, 0),
	streak({ 0, 5.6, -21.4 }, { 0, -5.6, -21.4 }, { 0, -2, 0.6 }, { 0, 2, 0.6 }, "warm", 0.9, 0.7, 1.2, 1, 0),
	-- The light that flows from the drum to the tip.
	streak({ 1, 0, 11 }, { 1, 0, -17 }, { 0, 0, -9 }, { 0, 0, -9 }, "warm", 1.6, 0.68, 1.3, 3, -0.4),
	streak({ -1, 0, 11 }, { -1, 0, -17 }, { 0, 0, -9 }, { 0, 0, -9 }, "warm", 1.6, 0.68, 1.3, 3, -0.4),
	-- The thread that the tablets hang on.
	streak({ 0, 5.6, 5.6 }, { 0, -5.6, 5.6 }, { 2.7, 0, 0 }, { -2.7, 0, 0 }, "hot", 0.3, 0.3, 1.3, 3, 0.3),
	streak({ 0, -5.6, 5.6 }, { 0, 5.6, 5.6 }, { -2.7, 0, 0 }, { 2.7, 0, 0 }, "hot", 0.3, 0.3, 1.3, 3, 0.3),
}
verdict.lamps = { { at = { 3.5, 0, 5 }, color = "warm", reach = 16, bright = 2.5, beats = true } }

-- Last Harvest: ghost light stands between the spine and the edge plates, which breathe off it, and trails back in ribbons.
local harvest = scene(
	"ExtinctionBlade",
	{ hot = { 200, 255, 226 }, warm = { 60, 245, 150 }, core = { 8, 200, 105 } },
	function(name, now)
		if name == "HaloA" then
			return 0, -0.42 * (1 - math.cos(turns(now, 16))), 0, 0, 0, 0
		end
		return 0, 0, 0, -turns(now, 3), 0, 0
	end,
	function(now)
		return 0.9 + 0.12 * wave(now, 19)
	end
)
harvest.bones = { HaloA = { at = { 0, 0, 0 } }, HaloB = { at = { 0, 0, 17.6 } } }
harvest.meshes = {
	["Body_Primary.HaloA"] = "HaloA",
	["Body_Glow.HaloA"] = "HaloA",
	["Body_Detail.HaloB"] = "HaloB",
}
harvest.air = {
	halo({ 1.9, 0, 13 }, "core", 7.5, 0.66),
	halo({ -1.9, 0, 13 }, "core", 7.5, 0.66),
	halo({ 0, 0.1, 5 }, "core", 4.4, 0.62),
	halo({ 0, 1.6, -4 }, "core", 4.4, 0.62),
	halo({ 0, 0.8, -12 }, "core", 4, 0.62),
	motes({ 0, 0.6, 1 }, "hot", 3, { 1.4, 2.4 }, 40, "Back", { 0, -0.6, 0 }),
	motes({ 0, 1, -10 }, "warm", 3, { 1.4, 2.4 }, 40, "Back", { 0, -0.6, 0 }),
	puffs("Wisp", { 0, 0.8, -6 }, "core", 2, { 1.2, 3 }, 0.72, { 1.4, 2 }, 24, "Back", { 0, 0.3, 0 }),
}
harvest.air[#harvest.air].shines = true
harvest.bands = {
	-- The pale sheet of light over the gap to the edge plates.
	streak({ 0, -1.2, 8 }, { 0, -1.2, -15 }, { 0, 2.4, -7 }, { 0, 1.4, -8 }, "core", 2.8, 0.66, 1.2, 2, 0.3),
	streak({ 0, -1.4, -17.5 }, { 0, 0, 8 }, { 0, 3.6, 8 }, { 0, -2.6, 8 }, "warm", 1.6, 0.45, 1.2, 2, 0.45),
	streak({ 1.1, 0.4, -16 }, { 1.9, -2.6, 9 }, { 0, 2.6, 8 }, { 0, 2.2, 7 }, "core", 1.5, 0.5, 1.3, 3, 0.55),
	streak({ -1.1, 0.4, -16 }, { -1.9, -2.6, 9 }, { 0, 2.6, 8 }, { 0, 2.2, 7 }, "core", 1.5, 0.5, 1.3, 3, 0.55),
	streak({ 0.9, 1.4, -8 }, { 1.7, 0.4, 11 }, { 0, -2.4, 6 }, { 0, 2, 6 }, "hot", 0.9, 0.62, 1.2, 2, 0.4),
	streak({ -0.9, 1.4, -8 }, { -1.7, 0.4, 11 }, { 0, -2.4, 6 }, { 0, 2, 6 }, "hot", 0.9, 0.62, 1.2, 2, 0.4),
}
harvest.lamps = { { at = { 3.5, 0, -4 }, color = "warm", reach = 16, bright = 2.5, beats = true } }

-- Faultcutter: its two halves slide past each other, lava creeps in the break, small arcs jump the gap and embers rise.
local fault = scene(
	"CataclysmBlade",
	{ hot = { 255, 228, 140 }, warm = { 255, 134, 24 }, core = { 255, 80, 8 } },
	function(name, now)
		local off = 0.38 * wave(now, 10)
		return 0, 0, if name == "HaloA" then -off else off, 0, 0, 0
	end,
	function(now)
		return 0.92 + 0.08 * wave(now, 21) + 0.04 * wave(now, 67, 1)
	end
)
fault.bones = { HaloA = { at = { 0, 0, 0 } }, HaloB = { at = { 0, 0, 0 } } }
fault.meshes = { ["Body_Primary.HaloA"] = "HaloA", ["Body_Secondary.HaloB"] = "HaloB" }
local burning: { ShowpieceKit.Air } = {}
fault.air = burning
-- Where the break runs: forward along the blade, and how high.
for _, spot in { { -5, 0.7 }, { 3, -0.2 }, { 9, 0.6 }, { 16, 0.4 } } do
	for _, side in { -1.4, 1.4 } do
		table.insert(burning, halo({ side, spot[2], -spot[1] }, "core", 4.8, 0.82))
	end
end
table.insert(burning, motes({ 0, 0.6, 2 }, "warm", 3, { 1.2, 2.6 }, 50, "Top", { 0, 0.4, 0 }))
table.insert(burning, motes({ 0, 0.4, -11 }, "hot", 3, { 1.2, 2.6 }, 50, "Top", { 0, 0.4, 0 }))
local arcs: { ShowpieceKit.Band } = {}
fault.bands = arcs
-- The heat that stands over the whole break.
for _, side in { -1.25, 1.25 } do
	table.insert(
		arcs,
		streak({ side, 0, 8 }, { side, 0.4, -19 }, { 0, 0, -9 }, { 0, 0, -9 }, "core", 3, 0.86, 1.2, 1, 0)
	)
end
for i, spot in { { -3.4, 0.4 }, { 5.6, 0.4 }, { 11.6, -0.2 } } do
	local y, z = spot[2], -spot[1]
	for _, side in { -1.45, 1.45 } do
		local arc = streak(
			{ side, y - 1.5, z },
			{ side, y + 1.5, z - 0.5 },
			{ 0, 0.3, -0.8 },
			{ 0, -0.3, -0.8 },
			"hot",
			0.26,
			0.25,
			1.3,
			2,
			1.6
		)
		arc.isOut = function(now)
			return math.sin(turns(now, 41) + i * 2.3) + math.sin(turns(now, 97) + i) > 0.9
		end
		table.insert(arcs, arc)
	end
end
fault.lamps = { { at = { 3.5, 0, -3 }, color = "warm", reach = 16, bright = 3.5, beats = true } }

-- Mountain Cleaver: the flywheels turn, its crystals glint one after another, teal motes drift off and grit falls.
local cleaver = scene(
	"ColossusBlade",
	{ hot = { 228, 255, 246 }, warm = { 110, 245, 214 }, core = { 30, 200, 170 }, grit = { 74, 70, 82 } },
	function(_, now)
		return 0, 0, 0, turns(now, 4), 0, 0
	end,
	function(now)
		return 0.9 + 0.12 * wave(now, 20)
	end
)
cleaver.bones = { HaloA = { at = { 0, 0, 13.4 } } }
cleaver.meshes = { ["Body_Primary.HaloA"] = "HaloA" }
local shine: { ShowpieceKit.Air } = {}
cleaver.air = shine
for i, spot in { { -2.6, 3.6 }, { -0.2, -0.9 }, { 3.6, 4 }, { 6.6, -1 }, { 9.6, 4.4 }, { 12.6, -0.9 }, { 15.2, 4 } } do
	local side = if i % 2 == 0 then -1 else 1
	if i % 2 == 1 then
		table.insert(shine, halo({ 1.9, spot[2], -spot[1] }, "core", 5.4, 0.72))
		table.insert(shine, halo({ -1.9, spot[2], -spot[1] }, "core", 5.4, 0.72))
	end
	table.insert(
		shine,
		glint({ 1.9 * side, spot[2], -spot[1] }, "hot", 1.5, 0.3, function(now)
			return math.sin(turns(now, 28) - i * 0.9) > 0.8
		end)
	)
end
table.insert(shine, motes({ 0, 3, -5 }, "warm", 2.5, { 0.8, 1.6 }, 80, "Top", { 0, 0.2, 0.4 }))
table.insert(
	shine,
	puffs("Grit", { 0, -5.6, -7 }, "grit", 2, { 0.6, 1.8 }, 0.55, { 0.8, 1.4 }, 30, "Bottom", { 0, -1, 0 })
)
cleaver.lamps = { { at = { 3.5, 2, -5 }, color = "warm", reach = 16, bright = 2.5, beats = true } }

-- Headhunter: its turbines turn, black smoke rolls out of the indigo channel and the notches of its tally light in a slow wave.
local hunter = scene(
	"WarlordBlade",
	{ hot = { 205, 210, 255 }, warm = { 255, 164, 36 }, core = { 80, 74, 255 }, smoke = { 40, 30, 104 } },
	function(_, now)
		return 0, 0, 0, turns(now, 4), 0, 0
	end,
	function(now)
		return 0.92 + 0.1 * wave(now, 22)
	end
)
hunter.bones = { HaloA = { at = { 0, 0, 11.6 } } }
hunter.meshes = { ["Body_Accent.HaloA"] = "HaloA" }
local hunt: { ShowpieceKit.Air } = {
	halo({ 2.2, 0, 11.6 }, "core", 7, 0.66),
	halo({ -2.2, 0, 11.6 }, "core", 7, 0.66),
	halo({ 1.3, 0.3, -4 }, "core", 4.6, 0.68),
	halo({ -1.3, 0.3, -4 }, "core", 4.6, 0.68),
	puffs("Smoke", { 0, 1.8, -4 }, "smoke", 2.4, { 1.6, 3.8 }, 0.4, { 1.4, 2.2 }, 24, "Back", { 0, 0.6, 0 }),
	puffs("Smoke", { 0, 3, -12 }, "smoke", 2.4, { 1.6, 3.8 }, 0.4, { 1.4, 2.2 }, 24, "Back", { 0, 0.6, 0 }),
}
hunter.air = hunt
for i = 1, 8 do
	local y = -4.7 + 1.62 * (i - 1)
	local high = 1.75 + math.max(0, y + 6) * 0.012 + math.max(0, y - 2) * 0.1
	for _, side in { -1.1, 1.1 } do
		local lamp = glint({ side, high - 0.4, -y }, "warm", 2.8, 0.3, function(now)
			return math.sin(turns(now, 30) - i * 0.7) > -0.1
		end)
		lamp.rate = 1.5
		table.insert(hunt, lamp)
	end
end
hunter.bands = {
	-- The warm haze over the tally.
	streak({ 0, 2, 6 }, { 0, 2.7, -8 }, { 0, 0, -4.5 }, { 0, 0.2, -4.5 }, "warm", 1.8, 0.66, 1.2, 1, 0),
	streak({ 0, -2.3, 5 }, { 0, -6.1, -13 }, { 0, -0.5, -7 }, { 0, -0.6, -6 }, "hot", 0.9, 0.55, 1.2, 1, 0),
	streak({ 0, -6.1, -13 }, { 0, 4.7, -22 }, { 0, 0.6, -6 }, { 0, 4, -1.5 }, "hot", 0.9, 0.55, 1.2, 1, 0),
}
hunter.lamps = { { at = { 3.5, 1, -4 }, color = "core", reach = 16, bright = 3, beats = true } }

local scenes: { ShowpieceKit.Scene } = { verdict, harvest, fault, cleaver, hunter }

return scenes
