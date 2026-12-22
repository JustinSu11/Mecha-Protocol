--!strict
-- The aura that shows how rare a part is, from grade 7 up: flames, sparks and, from grade 10 up, floating shards of armor and
-- a ring on the ground.
-- Justin approved how strong they are on 2026-12-22, see docs/references/mech-look/README.md. The colors and numbers are
-- Claude's choices, for Danny's agent to judge. `src/client/PartAuras.luau` plays them. Sizes are in studs.
local Parts = require("./Parts")

local Auras = {}

-- One stream of particles that never stops. `layer` is its number in the eight layers of AGENTS.md. The core and the
-- light on nearby things aren't here: the core is the part's own glowing mesh, and the light is `glow` below.
export type Stream = {
	layer: number,
	puff: "Fire" | "Smoke" | "Spark",
	color: { number },
	-- How many each second, how long one lasts in seconds, and how wide it starts and ends.
	rate: number,
	lasts: number,
	from: number,
	to: number,
	-- Studs a second upward, and how much it is pulled down.
	rise: number,
	fall: number,
	-- How much it shines, from 0 to 1, and how see-through it starts.
	shine: number,
	clear: number,
	-- What is left on phones and further away, at `LIGHT_RATE` of its particles.
	light: boolean?,
}
export type Aura = {
	-- The piece it follows, and the box it comes out of: its middle and size, seen from the part's middle. A part whose
	-- model has no such piece, such as a gun, is followed as a whole.
	follow: string,
	middle: { number },
	size: { number },
	-- How far that box leans over, in degrees.
	lean: number,
	streams: { Stream },
	glow: { color: { number }, reach: number, bright: number },
	-- The ring around the foot of a leg: its color, how wide it is, and where its middle is.
	ring: { color: { number }, wide: number, middle: { number } }?,
	-- Shards of the part's own armor that hang in the air past its tip: the middle and the size of each.
	shards: { Shard },
}
export type Shard = { middle: { number }, size: { number }, lean: number }

-- The most auras at once: on one mech, and on all mechs together. Every other part still has its glowing mesh.
Auras.MOST_ON_MECH, Auras.MOST = 6, 32
Auras.MOST_ON_MECH_LIGHT, Auras.MOST_LIGHT = 2, 10
-- The most particles one part may have in the air.
Auras.LIGHT_RATE = 0.5
Auras.MOST_PUFFS, Auras.MOST_LIGHT_PUFFS = 90, 16

-- They get smaller along the line of the blade, as in the approved row.
local SHARDS: { Shard } = {
	{ middle = { -9.4, 24.4, 0 }, size = { 3, 5, 1.6 }, lean = 38 },
	{ middle = { -11.6, 28.6, 0.4 }, size = { 2.3, 3.8, 1.2 }, lean = 30 },
	{ middle = { -13, 32.2, -0.3 }, size = { 1.5, 2.8, 0.8 }, lean = 24 },
}

type Colors = { body: { number }, hot: { number }, dark: { number }, spark: { number } }

-- Over the tail of a long gun, smaller toward its end.
local GUN_SHARDS: { Shard } = {
	{ middle = { 0.4, 7.6, 12 }, size = { 1.6, 3.2, 1 }, lean = -14 },
	{ middle = { -0.7, 8.8, 17 }, size = { 1.3, 2.6, 0.8 }, lean = 18 },
	{ middle = { 0.3, 9.8, 21.5 }, size = { 1, 2, 0.6 }, lean = -8 },
}

-- The aura of a railgun: flames along the ridge of its long upper shell, from the tail to over the hub. It has no ring on
-- the ground, because a gun can sit anywhere on a mech (Claude's choice).
local function gun(colors: Colors, streams: { Stream }, isFull: boolean): Aura
	return {
		follow = "Barrel",
		middle = { 0, 3.5, 6 },
		size = { 2.5, 2, 32 },
		lean = 0,
		streams = streams,
		glow = { color = colors.body, reach = if isFull then 32 else 20, bright = if isFull then 2.5 else 1.2 },
		shards = if isFull then GUN_SHARDS else {},
	}
end

-- The aura of a quadruped leg: flames along the back of the long shin.
local function leg(colors: Colors, streams: { Stream }, ring: boolean): Aura
	return {
		follow = "Shin",
		middle = { 2, 6, 0 },
		size = { 5, 27, 5 },
		lean = 15,
		streams = streams,
		glow = { color = colors.body, reach = if ring then 40 else 24, bright = if ring then 3 else 1.5 },
		ring = if ring then { color = colors.hot, wide = 24, middle = { 7, -21.4, 0 } } else nil,
		shards = if ring then SHARDS else {},
	}
end

local function stream(
	layer: number,
	puff: "Fire" | "Smoke" | "Spark",
	color: { number },
	rate: number,
	lasts: number,
	size: { number },
	pace: { number },
	shine: number,
	clear: number,
	light: boolean?
): Stream
	return {
		layer = layer,
		puff = puff,
		color = color,
		rate = rate,
		lasts = lasts,
		from = size[1],
		to = size[2],
		rise = pace[1],
		fall = pace[2],
		shine = shine,
		clear = clear,
		light = light,
	}
end

local ELEPHANT: Colors =
	{ body = { 255, 120, 45 }, hot = { 255, 205, 130 }, dark = { 70, 24, 12 }, spark = { 255, 190, 90 } }
local MOUNTAIN: Colors =
	{ body = { 60, 220, 190 }, hot = { 190, 255, 240 }, dark = { 14, 58, 52 }, spark = { 150, 255, 225 } }
local TECTONIC: Colors =
	{ body = { 255, 85, 20 }, hot = { 255, 180, 70 }, dark = { 38, 22, 20 }, spark = { 255, 140, 40 } }
local MAMMOTH: Colors =
	{ body = { 175, 225, 250 }, hot = { 235, 250, 255 }, dark = { 58, 82, 102 }, spark = { 245, 252, 255 } }
local TEMPLE: Colors =
	{ body = { 80, 190, 255 }, hot = { 190, 245, 255 }, dark = { 16, 44, 110 }, spark = { 255, 215, 120 } }
local HORSEMAN: Colors =
	{ body = { 205, 245, 165 }, hot = { 240, 255, 225 }, dark = { 24, 20, 28 }, spark = { 215, 235, 190 } }

local DECREE: Colors =
	{ body = { 255, 70, 50 }, hot = { 255, 170, 130 }, dark = { 60, 14, 20 }, spark = { 255, 150, 90 } }
local ENGINE: Colors =
	{ body = { 235, 225, 205 }, hot = { 255, 205, 110 }, dark = { 44, 46, 46 }, spark = { 255, 190, 70 } }
local STORM: Colors =
	{ body = { 95, 230, 255 }, hot = { 225, 250, 255 }, dark = { 16, 48, 60 }, spark = { 190, 245, 255 } }
local LIGHT: Colors =
	{ body = { 255, 205, 110 }, hot = { 255, 240, 200 }, dark = { 72, 44, 18 }, spark = { 255, 225, 150 } }
local ORGAN: Colors =
	{ body = { 140, 225, 255 }, hot = { 225, 248, 255 }, dark = { 24, 56, 120 }, spark = { 255, 210, 105 } }
local NOTHING: Colors =
	{ body = { 175, 120, 255 }, hot = { 230, 210, 255 }, dark = { 18, 12, 30 }, spark = { 205, 160, 255 } }

Auras.list = {
	-- A light flame with embers that rise off the seams.
	WarlordQuadLeg = leg(ELEPHANT, {
		stream(2, "Fire", ELEPHANT.body, 12, 0.8, { 4.5, 1 }, { 16, 0 }, 0.9, 0.35, true),
		stream(3, "Fire", ELEPHANT.dark, 6, 0.9, { 6, 2 }, { 14, 0 }, 0, 0.6),
		stream(4, "Fire", ELEPHANT.hot, 4, 0.6, { 2, 0.3 }, { 30, 0 }, 1, 0.3),
		stream(6, "Spark", ELEPHANT.spark, 7, 1.4, { 0.7, 0 }, { 13, 0 }, 1, 0),
		stream(7, "Smoke", ELEPHANT.dark, 2, 1.8, { 3, 7 }, { 10, 0 }, 0, 0.75),
	}, false),
	-- A cold green flame that hangs in the air, and grains that hardly rise.
	ColossusQuadLeg = leg(MOUNTAIN, {
		stream(2, "Fire", MOUNTAIN.body, 9, 1.4, { 5, 1.5 }, { 7, 0 }, 0.8, 0.45, true),
		stream(3, "Smoke", MOUNTAIN.dark, 4, 1.6, { 6, 4 }, { 6, 0 }, 0, 0.65),
		stream(4, "Fire", MOUNTAIN.hot, 3, 1, { 1.6, 0.3 }, { 18, 0 }, 1, 0.35),
		stream(6, "Spark", MOUNTAIN.spark, 6, 2.4, { 0.8, 0.2 }, { 3, 0 }, 1, 0),
		stream(7, "Smoke", MOUNTAIN.body, 2, 2.2, { 3, 8 }, { 4, 0 }, 0.3, 0.8),
	}, false),
	-- Short, violent flames, and drops of lava that jump out and fall.
	CataclysmQuadLeg = leg(TECTONIC, {
		stream(2, "Fire", TECTONIC.body, 18, 0.5, { 5.5, 1 }, { 22, 0 }, 0.9, 0.3, true),
		stream(3, "Smoke", TECTONIC.dark, 6, 1.2, { 5, 8 }, { 14, 0 }, 0, 0.55),
		stream(4, "Fire", TECTONIC.hot, 6, 0.4, { 2.2, 0.3 }, { 42, 0 }, 1, 0.25),
		stream(6, "Spark", TECTONIC.spark, 10, 1.1, { 1, 0.2 }, { 26, 60 }, 1, 0),
		stream(7, "Smoke", TECTONIC.dark, 3, 2, { 4, 10 }, { 9, 0 }, 0, 0.7),
	}, false),
	-- Freezing mist that rolls down to the ground, with snow in it.
	ExtinctionQuadLeg = leg(MAMMOTH, {
		stream(2, "Smoke", MAMMOTH.body, 14, 1.8, { 5, 9 }, { 1, 7 }, 0.6, 0.6, true),
		stream(3, "Smoke", MAMMOTH.dark, 6, 1.8, { 7, 11 }, { 1, 6 }, 0, 0.72),
		stream(4, "Fire", MAMMOTH.hot, 9, 0.9, { 3.5, 0.6 }, { 24, 0 }, 1, 0.4),
		stream(6, "Spark", MAMMOTH.spark, 14, 2.2, { 0.8, 0.3 }, { 4, 6 }, 1, 0),
		stream(7, "Smoke", MAMMOTH.body, 4, 2.6, { 6, 13 }, { 0, 5 }, 0.2, 0.8),
	}, true),
	-- The full blue flame of the approved row, with golden sparks.
	GodQuadLeg = leg(TEMPLE, {
		stream(2, "Fire", TEMPLE.body, 26, 1, { 7, 1.5 }, { 24, 0 }, 0.9, 0.3, true),
		stream(3, "Fire", TEMPLE.dark, 12, 1.1, { 9, 3 }, { 21, 0 }, 0, 0.5),
		stream(4, "Fire", TEMPLE.hot, 10, 0.8, { 3, 0.4 }, { 44, 0 }, 1, 0.25),
		stream(6, "Spark", TEMPLE.spark, 14, 1.8, { 1, 0 }, { 14, 0 }, 1, 0),
		stream(7, "Smoke", TEMPLE.body, 3, 1.8, { 4, 9 }, { 18, 0 }, 0.4, 0.8),
	}, true),
	-- A pale corpse light inside black smoke, and ash that drifts.
	ForbiddenQuadLeg = leg(HORSEMAN, {
		stream(2, "Fire", HORSEMAN.body, 20, 0.9, { 6, 1 }, { 20, 0 }, 0.8, 0.35, true),
		stream(3, "Smoke", HORSEMAN.dark, 14, 1.6, { 7, 12 }, { 13, 0 }, 0, 0.4),
		stream(4, "Fire", HORSEMAN.hot, 9, 0.6, { 2.4, 0.2 }, { 50, 0 }, 1, 0.3),
		stream(6, "Smoke", HORSEMAN.spark, 10, 2, { 0.6, 0.4 }, { 6, 2 }, 0.3, 0.2),
		stream(7, "Smoke", HORSEMAN.dark, 3, 2.6, { 6, 14 }, { 8, 0 }, 0, 0.65),
	}, true),
	-- Decree: a low red flame, and embers like burning scraps of paper that tumble up.
	WarlordRailgun = gun(DECREE, {
		stream(2, "Fire", DECREE.body, 12, 0.7, { 3.6, 0.8 }, { 12, 0 }, 0.9, 0.35, true),
		stream(3, "Fire", DECREE.dark, 6, 0.8, { 4.8, 1.6 }, { 11, 0 }, 0, 0.6),
		stream(4, "Fire", DECREE.hot, 4, 0.5, { 1.6, 0.3 }, { 24, 0 }, 1, 0.3),
		stream(6, "Spark", DECREE.spark, 7, 1.7, { 0.9, 0.2 }, { 9, 0 }, 1, 0),
		stream(7, "Smoke", DECREE.dark, 2, 1.8, { 2.5, 6 }, { 9, 0 }, 0, 0.75),
	}, false),
	-- Spine of the Mountain: white steam in puffs, and sparks out of the firebox.
	ColossusRailgun = gun(ENGINE, {
		stream(2, "Smoke", ENGINE.body, 9, 1.5, { 2.5, 6 }, { 12, 0 }, 0.35, 0.5, true),
		stream(3, "Smoke", ENGINE.dark, 5, 1.6, { 3.5, 7 }, { 11, 0 }, 0, 0.6),
		stream(4, "Fire", ENGINE.hot, 5, 0.5, { 1.8, 0.3 }, { 20, 0 }, 1, 0.3),
		stream(6, "Spark", ENGINE.spark, 7, 1.2, { 0.7, 0.1 }, { 16, 14 }, 1, 0),
		stream(7, "Smoke", ENGINE.body, 2, 2.4, { 4, 9 }, { 9, 0 }, 0.2, 0.8),
	}, false),
	-- Stormline: short cold flashes, and spray that the storm throws up and that falls back.
	CataclysmRailgun = gun(STORM, {
		stream(2, "Fire", STORM.body, 18, 0.45, { 4, 0.8 }, { 18, 0 }, 0.9, 0.35, true),
		stream(3, "Smoke", STORM.dark, 7, 1.3, { 4, 8 }, { 8, 0 }, 0, 0.55),
		stream(4, "Fire", STORM.hot, 8, 0.25, { 1.8, 0.2 }, { 40, 0 }, 1, 0.2),
		stream(6, "Spark", STORM.spark, 11, 1, { 0.7, 0.2 }, { 22, 52 }, 1, 0),
		stream(7, "Smoke", STORM.dark, 3, 1.9, { 4, 9 }, { 6, 0 }, 0, 0.7),
	}, false),
	-- Last Light: a slow golden glow that hangs over the plates, with motes that take long to go out.
	ExtinctionRailgun = gun(LIGHT, {
		stream(2, "Fire", LIGHT.body, 15, 1.4, { 4.5, 1.2 }, { 10, 0 }, 0.9, 0.4, true),
		stream(3, "Smoke", LIGHT.dark, 8, 1.6, { 5, 8 }, { 8, 0 }, 0, 0.6),
		stream(4, "Fire", LIGHT.hot, 8, 0.9, { 2, 0.3 }, { 26, 0 }, 1, 0.35),
		stream(6, "Spark", LIGHT.spark, 13, 2.4, { 0.9, 0 }, { 6, 0 }, 1, 0),
		stream(7, "Smoke", LIGHT.body, 3, 2.2, { 3, 8 }, { 8, 0 }, 0.3, 0.8),
	}, true),
	-- Judgment Bolt: a pale blue flame that stands straight like organ pipes, with golden sparks.
	GodRailgun = gun(ORGAN, {
		stream(2, "Fire", ORGAN.body, 24, 0.9, { 5, 1 }, { 20, 0 }, 0.9, 0.3, true),
		stream(3, "Fire", ORGAN.dark, 12, 1, { 6.5, 2 }, { 18, 0 }, 0, 0.5),
		stream(4, "Fire", ORGAN.hot, 12, 0.7, { 2, 0.3 }, { 42, 0 }, 1, 0.25),
		stream(6, "Spark", ORGAN.spark, 14, 1.8, { 0.9, 0 }, { 12, 0 }, 1, 0),
		stream(7, "Smoke", ORGAN.body, 3, 1.8, { 3, 8 }, { 15, 0 }, 0.4, 0.8),
	}, true),
	-- Null Lance: violet fire inside black smoke, and specks that sink into nothing.
	ForbiddenRailgun = gun(NOTHING, {
		stream(2, "Fire", NOTHING.body, 20, 0.8, { 4.5, 0.6 }, { 16, 0 }, 0.8, 0.35, true),
		stream(3, "Smoke", NOTHING.dark, 14, 1.5, { 5, 9 }, { 9, 0 }, 0, 0.35),
		stream(4, "Fire", NOTHING.hot, 9, 0.5, { 1.8, 0.2 }, { 40, 0 }, 1, 0.3),
		stream(6, "Spark", NOTHING.spark, 12, 1.9, { 1, 0 }, { 2, 9 }, 1, 0),
		stream(7, "Smoke", NOTHING.dark, 3, 2.4, { 5, 11 }, { 7, 0 }, 0, 0.65),
	}, true),
} :: { [string]: Aura }

-- How many particles an aura has in the air at most.
function Auras.puffs(aura: Aura, isLight: boolean): number
	local total = 0
	for _, each in aura.streams do
		if each.light or not isLight then
			total += each.rate * (if isLight then Auras.LIGHT_RATE else 1) * each.lasts
		end
	end
	return math.ceil(total)
end

export type Candidate = { id: string, mech: any, block: any, distance: number, isLight: boolean, shown: boolean }

-- Which parts get to show their aura: the rarest first, then the closest mech, and only so many. One that already
-- shows wins a tie, so equal parts don't take turns.
function Auras.pick(candidates: { Candidate }): { Candidate }
	local sorted: { Candidate } = table.clone(candidates)
	table.sort(sorted, function(a: Candidate, b: Candidate): boolean
		if a.isLight ~= b.isLight then
			return b.isLight
		end
		local gradeA, gradeB = Parts.list[a.id].grade, Parts.list[b.id].grade
		if gradeA ~= gradeB then
			return gradeA > gradeB
		end
		if a.mech ~= b.mech and a.distance ~= b.distance then
			return a.distance < b.distance
		end
		return a.shown and not b.shown
	end)
	local picked: { Candidate } = {}
	local onMech: { [any]: number } = {}
	local full, light = 0, 0
	for _, each in sorted do
		local on = onMech[each.mech] or 0
		if each.isLight then
			if on < Auras.MOST_ON_MECH_LIGHT and light < Auras.MOST_LIGHT then
				light += 1
				onMech[each.mech] = on + 1
				table.insert(picked, each)
			end
		elseif on < Auras.MOST_ON_MECH and full < Auras.MOST then
			full += 1
			onMech[each.mech] = on + 1
			table.insert(picked, each)
		end
	end
	return picked
end

return Auras
