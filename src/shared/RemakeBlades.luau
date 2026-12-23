--!strict
-- The effects of the blades that were remade from the parts guide, in the format of `RemakeScenes`. The numbers are Claude's choices,
-- taken from the approved previews.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, still, wave, turns = SceneTools.scene, SceneTools.still, SceneTools.wave, SceneTools.turns
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs

-- Motes that live only a short while, such as sparks.
local function sparks(
	at: { number },
	color: string,
	rate: number,
	lasts: number,
	speed: { number },
	spread: number,
	to: string,
	pull: { number }?
): ShowpieceKit.Air
	local made = motes(at, color, rate, speed, spread, to, pull)
	made.lasts = { lasts * 0.7, lasts * 1.3 }
	return made
end

-- A thin streak of light that is out only part of the time, such as an arc or a spark that jumps.
local function arc(
	color: string,
	from: { number },
	to: { number },
	bend: { number },
	wide: number,
	isOut: ((number) -> boolean)?
): ShowpieceKit.Band
	return {
		name = "Arc",
		color = color,
		from = from,
		to = to,
		out = bend,
		into = { -bend[1], -bend[2], -bend[3] },
		wide = { wide, wide },
		clear = { 0.1, 0.25 },
		dots = 3,
		runs = 2,
		bright = 1.8,
		shines = 0.5,
		isOut = isOut,
		light = true,
	}
end

-- A tongue of fire or a jet of a torch, from where it leaves to its tip.
local function jet(
	from: { number },
	to: { number },
	color: string,
	wide: number,
	tip: number,
	clear: number,
	speed: number
): ShowpieceKit.Line
	return {
		from = from,
		to = to,
		color = color,
		wide = wide,
		spreads = tip,
		bright = 1.5,
		clear = { clear, 0.9 },
		streaks = 1.4,
		speed = speed,
		picture = "Puff",
		light = true,
	}
end

-- Sawmill: the two flywheel fans turn, fire rolls in the open engine and glints run along the chain, the way it cuts.
local saw = scene(
	"JunkBlade",
	{ hot = { 255, 224, 150 }, warm = { 255, 142, 40 }, core = { 255, 84, 14 }, smoke = { 96, 90, 88 } },
	function(_, now)
		return 0, 0, 0, -turns(now, 4), 0, 0
	end,
	function(now)
		return 0.95 + 0.1 * wave(now, 131) + 0.07 * wave(now, 307, 1)
	end
)
saw.bones = { Fans = { at = { 0, -2.1, 16 } } }
saw.meshes = { ["Body_Detail.HaloA"] = "Fans" }
-- A soft streak that runs over the teeth.
local function glint(from: { number }, to: { number }): ShowpieceKit.Line
	return {
		from = from,
		to = to,
		color = "hot",
		wide = 0.7,
		bright = 0.8,
		clear = { 0.82, 0.82 },
		streaks = 5,
		speed = 5,
		light = true,
	}
end
saw.air = {
	halo({ 2.4, 3.3, 11.8 }, "core", 7.4, 0.45),
	halo({ -2.4, 3.3, 11.8 }, "core", 7.4, 0.45),
	halo({ 2.3, 3.2, 11.6 }, "warm", 3.4, 0.3),
	halo({ -2.3, 3.2, 11.6 }, "warm", 3.4, 0.3),
	halo({ 2.4, 3.4, 12 }, "hot", 3, 0.5),
	halo({ -2.4, 3.4, 12 }, "hot", 3, 0.5),
	sparks({ 2.2, 3.2, 11.8 }, "warm", 5, 1.2, { 2, 4 }, 70, "Top", { 0, -3, 0 }),
	sparks({ -2.2, 3.2, 11.8 }, "warm", 5, 1.2, { 2, 4 }, 70, "Top", { 0, -3, 0 }),
	puffs("Smoke", { 0, 6.1, 20.6 }, "smoke", 4, { 0.9, 3 }, 0.6, { 1.2, 1.8 }, 14, "Back", { 0, 1.2, 0 }),
}
saw.lines = {
	glint({ 0, 4.05, 7.6 }, { 0, 3.55, -18.5 }),
	glint({ 0, -3.55, -18.5 }, { 0, -4.05, 7.6 }),
	jet({ 1.4, 5.8, 20.3 }, { 1.4, 7.4, 21.8 }, "warm", 0.9, 0.3, 0.15, 5),
	jet({ -1.4, 5.8, 20.3 }, { -1.4, 7.4, 21.8 }, "warm", 0.9, 0.3, 0.15, 5),
	-- Little tongues lick out of both ports.
	jet({ 2.05, 3.6, 11.0 }, { 2.6, 6.4, 11.8 }, "warm", 1.8, 0.3, 0.2, 3),
	jet({ -2.05, 3.6, 11.0 }, { -2.6, 6.4, 11.8 }, "warm", 1.8, 0.3, 0.2, 3),
}
saw.lamps = {
	{ at = { 3.6, 3.2, 11.6 }, color = "core", reach = 10, bright = 3, beats = true },
	{ at = { -3.6, 3.2, 11.6 }, color = "core", reach = 10, bright = 3, beats = true },
}

-- Table Saw: the big saws turn slowly, the motor glows behind its windings, its brushes spit small arcs and the middle saw sparks.
local table_ = scene(
	"SalvageBlade",
	{ hot = { 255, 230, 160 }, warm = { 255, 172, 36 }, core = { 255, 110, 10 } },
	function(name, now)
		return 0, 0, 0, turns(now, if name == "First" then 3 else 4), 0, 0
	end,
	function(now)
		return 0.92 + 0.08 * wave(now, 173) + 0.05 * wave(now, 281, 2)
	end
)
table_.bones = { First = { at = { 0, 0, 3.4 } }, Second = { at = { 0, 0, -7.6 } } }
table_.meshes = { ["Body_Detail.HaloA"] = "First", ["Body_Detail.HaloB"] = "Second" }
table_.air = {
	halo({ 2.3, 0, 14.6 }, "core", 7, 0.72),
	halo({ -2.3, 0, 14.6 }, "core", 7, 0.72),
	sparks({ 0.4, -4.8, -8.2 }, "warm", 22, 0.8, { 6, 11 }, 16, "Front", { 0, -8, 0 }),
	sparks({ -0.4, -4.8, -8.2 }, "hot", 10, 0.7, { 5, 9 }, 22, "Front", { 0, -10, 0 }),
	sparks({ 2.1, 0, 14.6 }, "warm", 3, 1.5, { 0.6, 1.6 }, 180, "Top"),
	sparks({ -2.1, 0, 14.6 }, "warm", 3, 1.5, { 0.6, 1.6 }, 180, "Top"),
}
local brushes: { ShowpieceKit.Band } = {}
table_.bands = brushes
for i, spot in { { 1, 1 }, { 1, -1 }, { -1, 1 }, { -1, -1 } } do
	local side, up = spot[1], spot[2]
	table.insert(
		brushes,
		arc(
			"hot",
			{ side * 2.1, up * 1.5, 14.6 },
			{ side * 2.1, up * 2.0, 13.3 },
			{ 0, up * 0.7, -0.3 },
			0.22,
			function(now)
				return math.sin(turns(now, 331) + i * 2.3) + math.sin(turns(now, 197) + i) > 0.7
			end
		)
	)
end
table_.lamps = {
	{ at = { 3.6, 0, 14.6 }, color = "warm", reach = 10, bright = 2, beats = true },
	{ at = { -3.6, 0, 14.6 }, color = "warm", reach = 10, bright = 2, beats = true },
}

-- Chop Shop: the upper jaw closes and opens slowly on its hinge, under two rings of neon.
local chop = scene(
	"StreetBlade",
	{ hot = { 214, 248, 255 }, warm = { 255, 40, 150 }, core = { 24, 214, 255 } },
	function(_, now)
		return 0, 0, 0, 0.012 - 0.046 * (0.5 - 0.5 * math.cos(turns(now, 24))), 0, 0
	end,
	function(now)
		return 0.94 + 0.06 * wave(now, 24) + 0.03 * wave(now, 439)
	end
)
chop.bones = { Jaw = { at = { 0, -0.33, 6 } } }
chop.meshes = { ["Body_Primary.HaloA"] = "Jaw", ["Body_Glow.HaloA"] = "Jaw" }
chop.air = {
	halo({ 2.5, -0.33, 6 }, "core", 9, 0.72),
	halo({ -2.5, -0.33, 6 }, "core", 9, 0.72),
	halo({ 2.6, -0.33, 6 }, "warm", 3.6, 0.7),
	halo({ -2.6, -0.33, 6 }, "warm", 3.6, 0.7),
	puffs("Under", { 0, -5.6, 0 }, "warm", 3, { 2, 4 }, 0.8, { 0.3, 0.7 }, 40, "Bottom"),
	puffs("Ahead", { 0, -5, -12 }, "core", 3, { 2, 4 }, 0.88, { 0.3, 0.7 }, 40, "Bottom"),
	sparks({ 1.9, 3.6, -8 }, "hot", 3, 1.3, { 0.2, 0.6 }, 180, "Top"),
	sparks({ -1.9, -1.2, -2 }, "hot", 3, 1.3, { 0.2, 0.6 }, 180, "Top"),
}
local bites: { ShowpieceKit.Band } = {}
chop.bands = bites
-- Thin live arcs jump between the two edges near the hinge, one after the other.
for i = 0, 3 do
	local z = -0.3 - i * 3.6
	table.insert(
		bites,
		arc(
			"hot",
			{ 0, -0.9 - 0.06 * i * 3.6, z },
			{ 0, 0.7 + 0.11 * i * 3.6, z - 0.9 },
			{ 0.3, 0.6, -1 },
			0.16,
			function(now)
				return math.sin(turns(now, 167) + i * 1.9) + math.sin(turns(now, 71) + i * 4) > 1.1
			end
		)
	)
end
chop.lamps = {
	{ at = { 4, -0.33, 6 }, color = "core", reach = 10, bright = 2, beats = true },
	{ at = { -4, -0.33, 6 }, color = "warm", reach = 10, bright = 2, beats = true },
}

-- Crowd Cutter: arcs churn between the two electrodes, a current walks along the live edge and the two lamps blink in turn.
-- Nothing solid on it moves.
local riot = scene(
	"RiotBlade",
	{ hot = { 210, 236, 255 }, warm = { 255, 176, 40 }, core = { 40, 130, 255 } },
	still,
	function(now)
		return 0.92 + 0.1 * wave(now, 263) + 0.07 * wave(now, 401, 1)
	end
)
local function isLeft(now: number): boolean
	return math.sin(turns(now, 57)) > 0
end
local function isRight(now: number): boolean
	return not isLeft(now)
end
local left, right = halo({ 0, 4.9, 19 }, "warm", 3, 0.3), halo({ 0, 4.9, 9.2 }, "warm", 3, 0.3)
left.isOut, left.lasts, left.rate = isLeft, { 0.3, 0.3 }, 10
right.isOut, right.lasts, right.rate = isRight, { 0.3, 0.3 }, 10
riot.air = {
	halo({ 2.4, 0, 14.1 }, "core", 7.5, 0.7),
	halo({ -2.4, 0, 14.1 }, "core", 7.5, 0.7),
	left,
	right,
	sparks({ 0, -5.4, -4 }, "hot", 8, 1, { 1.5, 3.5 }, 70, "Bottom", { 0, -5, 0 }),
	sparks({ 0, -4.6, -14 }, "hot", 8, 1, { 1.5, 3.5 }, 70, "Bottom", { 0, -5, 0 }),
}
local arcs: { ShowpieceKit.Band } = {}
riot.bands = arcs
-- Where the wire along the edge jumps over.
local LIVE = { 1.5, -6, -13.5 }
for _, z in LIVE do
	table.insert(riot.air, halo({ 0, -5.2, z }, "core", 3.4, 0.25))
end
for _, side in { 1, -1 } do
	-- The big arc stays and only shivers between two shapes. Two thin ones come and go beside it.
	for bend, turn in { 1, -1 } do
		table.insert(
			arcs,
			arc(
				"core",
				{ side * 0.8, -1.8, 14.1 },
				{ side * 0.8, 1.8, 14.1 },
				{ side * 0.5, 1, turn * 1.5 },
				0.7,
				function(now)
					return (math.sin(turns(now, 379) + side) > 0) == (bend == 1)
				end
			)
		)
		table.insert(
			arcs,
			arc(
				"hot",
				{ side * 1, -1.8, 14.1 + turn },
				{ side * 1, 1.8, 14.1 + turn * 1.4 },
				{ side * 0.4, 1, -turn },
				0.22,
				function(now)
					return math.sin(turns(now, 293) + bend * 2.4 + side) > 0.2
				end
			)
		)
	end
	table.insert(arcs, arc("hot", { side * 1, -1.8, 14.1 }, { side * 1, 1.8, 14.1 }, { side * 0.6, 1, 0.8 }, 0.3, nil))
	-- The spark that climbs the two rods on top.
	table.insert(
		arcs,
		arc("core", { 0, 5.6, 11.3 }, { 0, 5.6, 10.8 }, { side * 0.2, 0.4, 0 }, 0.25, function(now)
			return math.sin(turns(now, 113) + side) > 0
		end)
	)
	-- Three jagged arcs jump from the live wire to the edge. Each one flips between two shapes and never goes out.
	for spot, z in LIVE do
		for shape, turn in { 1, -1 } do
			local function here(now: number): boolean
				return (math.sin(turns(now, 431) + spot * 2 + side) > 0) == (shape == 1)
			end
			local way = {
				{ side * 1.2, -2.6, z },
				{ side * 1.5, -3.5, z + 0.9 * turn },
				{ side * 1.3, -4.3, z - 0.7 * turn },
				{ side * 0.6, -5.4, z + 0.5 * turn },
			}
			for i = 1, 3 do
				table.insert(arcs, arc("core", way[i], way[i + 1], { 0, 0, 0 }, 1.1, here))
				table.insert(arcs, arc("hot", way[i], way[i + 1], { 0, 0, 0 }, 0.28, here))
			end
		end
	end
end
riot.lamps = {
	{ at = { 3.6, 0, 14.1 }, color = "core", reach = 11, bright = 3, beats = true },
	{ at = { -3.6, 0, 14.1 }, color = "core", reach = 11, bright = 3, beats = true },
}

-- Bayonet: guard and blade slide a little on their sprung rods, as Longbow does, while the thermite in the cell boils.
local function pushed(now: number): number
	local way = 0.5 - 0.5 * math.cos(turns(now, 26))
	return 0.45 * way * way * (3 - 2 * way)
end
local bayonet = scene(
	"MilitaryBlade",
	{ hot = { 255, 222, 150 }, warm = { 255, 140, 40 }, core = { 255, 96, 20 }, smoke = { 150, 142, 134 } },
	function(_, now)
		return 0, 0, -pushed(now), 0, 0, 0
	end,
	function(now)
		return 0.9 + 0.1 * wave(now, 26) + 0.06 * wave(now, 211, 1)
	end
)
bayonet.bones = { Slide = { at = { 0, 0, 0 } } }
bayonet.meshes = { ["Body_Secondary.HaloA"] = "Slide", ["Body_Primary.HaloA"] = "Slide", ["Body_Glow.HaloA"] = "Slide" }
local seam, tip =
	halo({ 0.9, -1.6, -3 }, "core", 4.2, 0.74, "Slide"), halo({ 0.9, -1.6, -13 }, "core", 4.2, 0.74, "Slide")
local seam2, tip2 =
	halo({ -0.9, -1.6, -3 }, "core", 4.2, 0.74, "Slide"), halo({ -0.9, -1.6, -13 }, "core", 4.2, 0.74, "Slide")
bayonet.air = {
	halo({ 2.3, 0, 14.1 }, "core", 6, 0.62),
	halo({ -2.3, 0, 14.1 }, "core", 6, 0.62),
	seam,
	tip,
	seam2,
	tip2,
	sparks({ 1.9, 0, 14 }, "hot", 4, 1.4, { 1.4, 2.8 }, 40, "Top", { 0, -3, 0 }),
	sparks({ -1.9, 0, 14 }, "hot", 4, 1.4, { 1.4, 2.8 }, 40, "Top", { 0, -3, 0 }),
	sparks({ 0, -3.4, -8 }, "warm", 4, 1.6, { 0.2, 0.8 }, 30, "Bottom", { 0, -3, 0 }),
	puffs("Smoke", { 0, 4.4, 10 }, "smoke", 2.5, { 0.7, 2.2 }, 0.72, { 0.8, 1.4 }, 14, "Top"),
}
bayonet.lamps = {
	{ at = { 3.6, 0, 14.1 }, color = "core", reach = 11, bright = 3, beats = true },
	{ at = { -3.6, 0, 14.1 }, color = "core", reach = 11, bright = 3, beats = true },
}

-- Gate Cutter: six torches burn down onto the edge, the steel glows under each one, and the hand wheel rocks.
local gate = scene(
	"SiegeBlade",
	{ hot = { 220, 242, 255 }, warm = { 255, 150, 44 }, core = { 46, 140, 255 } },
	function(_, now)
		return 0, 0, 0, 0.4 * wave(now, 11), 0, 0
	end,
	function(now)
		return 0.94 + 0.07 * wave(now, 251) + 0.05 * wave(now, 367, 2)
	end
)
gate.bones = { Wheel = { at = { 0, 0, 13.4 } } }
gate.meshes = { ["Body_Detail.HaloA"] = "Wheel" }
local flames: { ShowpieceKit.Line } = {}
gate.lines = flames
gate.air = {
	halo({ 2.3, 0, 13.4 }, "core", 5.4, 0.62),
	halo({ -2.3, 0, 13.4 }, "core", 5.4, 0.62),
}
for i = 0, 5 do
	local z = 4.4 - 3.9 * i
	table.insert(flames, jet({ 0, -0.15, z }, { 0, -3.2, z }, "core", 1.7, 0.6, 0, 9))
	table.insert(flames, jet({ 0, -0.15, z }, { 0, -2, z }, "hot", 0.95, 0.25, 0, 9))
	local hit = halo({ 0, -2.9, z }, "warm", 2.3, 0.35)
	hit.rate = 1.5
	table.insert(gate.air, hit)
	local tongue = halo({ 0, -0.9, z }, "hot", 1.7, 0.4)
	tongue.rate = 1.5
	table.insert(gate.air, tongue)
end
for _, i in { 0, 2, 4 } do
	local z = 4.4 - 3.9 * i
	table.insert(gate.air, sparks({ 0.9, -2.8, z }, "warm", 2.5, 0.9, { 2, 4 }, 45, "Bottom", { 0, -8, 0 }))
	table.insert(gate.air, sparks({ -0.9, -2.8, z - 3.9 }, "warm", 2.5, 0.9, { 2, 4 }, 45, "Bottom", { 0, -8, 0 }))
end
gate.lamps = {
	{ at = { 3.6, -1.5, -3 }, color = "warm", reach = 11, bright = 2, beats = true },
	{ at = { -3.6, 0, 13.4 }, color = "core", reach = 10, bright = 2, beats = true },
}

local scenes: { ShowpieceKit.Scene } = { saw, table_, chop, riot, bayonet, gate }

return scenes
