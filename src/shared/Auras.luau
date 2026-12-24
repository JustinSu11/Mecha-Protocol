--!strict
-- The aura that shows how rare a part is, from grade 7 up: flames, sparks and, from grade 10 up, floating shards of armor and
-- a ring on the ground.
-- Parts of one set share their aura, and `Sets.luau` has its colors and movement. This file fits it to each kind of part.
-- Justin approved how strong they are on 2026-12-22, see docs/references/mech-look/README.md. The colors and numbers are
-- Claude's choices, for Danny's agent to judge. `src/client/PartAuras.luau` plays them. Sizes are in studs.
local EffectColor = require("./EffectColor")
local Parts = require("./Parts")
local Sets = require("./Sets")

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
	-- Above 0 it is thin and upright. `spin` is degrees a second.
	tall: number?,
	spin: number?,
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
	-- The seconds between two flares, if it doesn't burn all the time.
	beat: number?,
}
export type Shard = { middle: { number }, size: { number }, lean: number }

-- The most auras at once: on one mech, and on all mechs together. Every other part still has its glowing mesh.
Auras.MOST_ON_MECH, Auras.MOST = 6, 32
Auras.MOST_ON_MECH_LIGHT, Auras.MOST_LIGHT = 2, 10
-- The most particles one part may have in the air.
Auras.LIGHT_RATE = 0.5
Auras.MOST_PUFFS, Auras.MOST_LIGHT_PUFFS = 52, 16

-- Justin, 2026-12-22: "tone down the vfx on the parts a little bit, they are a little too much". He saw a first step and
-- chose "Even calmer". So every aura is this share of what its set says: the size of everything, how many flames and how
-- many other bits there are, how solid they look, how much they shine, and the light on what is nearby.
type Calm = { size: number, flames: number, rate: number, solid: number, shine: number, light: number }
Auras.CALM = { size = 0.66, flames = 0.7, rate = 0.5, solid = 0.7, shine = 0.7, light = 0.4 } :: Calm
-- Grades 7 to 9 have few flames to begin with. With the same cut there were gaps between them in Studio.
local CALM_LIGHT: Calm = { size = 0.74, flames = 0.85, rate = 0.4, solid = 0.8, shine = 0.7, light = 0.4 }
-- A mech burns like this many parts at most. With more rare parts, each of them burns less.
Auras.WHOLE_ON_MECH = 3

-- How much of its aura each part shows on a mech with `count` full auras.
function Auras.share(count: number): number
	return math.min(1, Auras.WHOLE_ON_MECH / count)
end

-- Shards that go on from the tip of a blade and get smaller, as in the approved row.
local function shardsFrom(x: number, y: number, lean: number): { Shard }
	local angle, shards, away = math.rad(lean), {}, 0
	for index, size in { { 3, 5.4, 2.6 }, { 2.2, 4, 1.9 }, { 1.4, 2.6, 1.2 } } do
		-- Air between them, or three shards look like one jagged spike.
		away += if index > 1 then shards[index - 1].size[2] / 2 + size[2] / 2 + 1 else 0
		local middle = { x - math.sin(angle) * away, y + math.cos(angle) * away, 0 }
		table.insert(shards, { middle = middle, size = size, lean = lean })
	end
	return shards
end

type Colors = { body: { number }, hot: { number } }

local WHITE = { 255, 255, 255 }
local function mix(from: { number }, to: { number }, share: number): { number }
	local mixed = {}
	for i = 1, 3 do
		mixed[i] = math.round(from[i] + (to[i] - from[i]) * share)
	end
	return mixed
end

-- A picture of a flame has its root this share of its size below its middle (models/fx/flame.py).
Auras.ROOT = 0.45
-- How high the middle of the flames sits so that their root is just above the middle of a gun. A flame at the height of
-- the gun itself hangs as far below it as it rises above it.
local function overGun(streams: { Stream }): number
	return 1.5 + streams[1].from * Auras.ROOT
end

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
		middle = { 0, overGun(streams), 6 },
		size = { 2.5, 2, 32 },
		lean = 0,
		streams = streams,
		glow = { color = colors.body, reach = if isFull then 32 else 20, bright = if isFull then 2.5 else 1.2 },
		shards = if isFull then GUN_SHARDS else {},
	}
end

-- Over the housing of a shotgun, which is half as long.
local HOUSING_SHARDS: { Shard } = {
	{ middle = { 0.5, 6.4, 3 }, size = { 1.4, 2.6, 0.9 }, lean = -14 },
	{ middle = { -0.8, 7.4, 6.5 }, size = { 1.1, 2.1, 0.7 }, lean = 18 },
	{ middle = { 0.3, 8.2, 9.5 }, size = { 0.8, 1.6, 0.5 }, lean = -8 },
}

-- The aura of a shotgun: flames over the roof of its housing, behind the barrel. Like a railgun, it has no ring.
local function housing(colors: Colors, streams: { Stream }, isFull: boolean): Aura
	return {
		follow = "Barrel",
		middle = { 0, overGun(streams), 5.5 },
		size = { 6, 1.5, 11 },
		lean = 0,
		streams = streams,
		glow = { color = colors.body, reach = if isFull then 28 else 18, bright = if isFull then 2.5 else 1.2 },
		shards = if isFull then HOUSING_SHARDS else {},
	}
end

-- Behind the grenades on top of a launcher, smaller toward its end.
local LAUNCHER_SHARDS: { Shard } = {
	{ middle = { 0.6, 9.2, 5 }, size = { 1.8, 3.2, 1.1 }, lean = -14 },
	{ middle = { -1, 10.4, 9 }, size = { 1.4, 2.6, 0.9 }, lean = 18 },
	{ middle = { 0.4, 11.4, 12.5 }, size = { 1, 2, 0.6 }, lean = -8 },
}

-- The aura of a launcher: its barrel is much thicker than a gun's, so its flames start higher.
local function launcher(colors: Colors, streams: { Stream }, isFull: boolean): Aura
	return {
		follow = "Barrel",
		middle = { 0, overGun(streams) + 2.5, 3 },
		size = { 6, 1.5, 18 },
		lean = 0,
		streams = streams,
		glow = { color = colors.body, reach = if isFull then 32 else 20, bright = if isFull then 2.5 else 1.2 },
		shards = if isFull then LAUNCHER_SHARDS else {},
	}
end

-- Behind the pipe of a mortar, smaller toward its end.
local MORTAR_SHARDS: { Shard } = {
	{ middle = { 0.6, 12, 5 }, size = { 1.8, 3.2, 1.1 }, lean = -14 },
	{ middle = { -1, 13.6, 6.5 }, size = { 1.4, 2.6, 0.9 }, lean = 18 },
	{ middle = { 0.4, 15, 8 }, size = { 1, 2, 0.6 }, lean = -8 },
}

-- The aura of a mortar: flames up the back of its pipe, behind the mouth, so the mouth stays open and dark.
local function mortar(colors: Colors, streams: { Stream }, isFull: boolean): Aura
	return {
		follow = "Barrel",
		middle = { 0, overGun(streams) + 3, 4.5 },
		size = { 8, 1.5, 4 },
		lean = 0,
		streams = streams,
		glow = { color = colors.body, reach = if isFull then 28 else 18, bright = if isFull then 2.5 else 1.2 },
		shards = if isFull then MORTAR_SHARDS else {},
	}
end

-- The colors that mark friends and enemies, blue and red, and how far the color of a ring stays away from both.
local OUTLINES, APART = { { 70, 150, 255 }, { 255, 60, 50 } }, 105

-- A ring is paler than the flames. If it still looks like the mark of a friend or an enemy, it gets paler until it doesn't.
local function ringColor(body: { number }): { number }
	local color = mix(body, WHITE, 0.4)
	for share = 0.4, 1, 0.05 do
		color = mix(body, WHITE, share)
		local nearest = math.huge
		for _, mark in OUTLINES do
			nearest = math.min(
				nearest,
				math.sqrt((color[1] - mark[1]) ^ 2 + (color[2] - mark[2]) ^ 2 + (color[3] - mark[3]) ^ 2)
			)
		end
		if nearest > APART then
			break
		end
	end
	return color
end

-- The aura of a leg that goes on the side of a mech: flames along the back of its longest blade, and a ring around its foot.
type Blade = { follow: string, middle: { number }, size: { number }, lean: number, shards: { Shard }, ring: number }
local function legWith(foot: { number }, blade: Blade): (Colors, { Stream }, boolean) -> Aura
	return function(colors: Colors, streams: { Stream }, isFull: boolean): Aura
		return {
			follow = blade.follow,
			middle = blade.middle,
			size = blade.size,
			lean = blade.lean,
			streams = streams,
			glow = { color = colors.body, reach = if isFull then 40 else 24, bright = if isFull then 3 else 1.5 },
			ring = if isFull then { color = ringColor(colors.body), wide = blade.ring, middle = foot } else nil,
			shards = if isFull then blade.shards else {},
		}
	end
end
local quadLeg = legWith({ 14.9, -21, 0 }, {
	follow = "Shin",
	middle = { 7.5, 6.5, 0 },
	size = { 5, 34, 6 },
	lean = 35,
	shards = shardsFrom(-10.4, 22.9, 44),
	ring = 18,
})
local hookedLeg = legWith({ 14, -19.5, 0 }, {
	follow = "Shin",
	middle = { 7.5, 6.5, 0 },
	size = { 4, 33, 5 },
	lean = 32,
	shards = shardsFrom(-8.8, 22.6, 44),
	ring = 16,
})
-- The arched leg burns over the whole top of its arch, which moves with its thigh.
local archedLeg = legWith({ 14.2, -19.5, 0 }, {
	follow = "Thigh",
	middle = { 0, 12, 0 },
	size = { 22, 9, 5 },
	lean = 0,
	shards = shardsFrom(9.8, 19.6, -56),
	ring = 16,
})

-- In front of the thigh of a plain leg, smaller toward the top.
local WALK_SHARDS: { Shard } = {
	{ middle = { 0, 17.2, -9.6 }, size = { 2.4, 3.6, 1.2 }, lean = 8 },
	{ middle = { 0.3, 20.6, -10.1 }, size = { 1.8, 2.8, 0.9 }, lean = -6 },
	{ middle = { -0.2, 23.4, -10.6 }, size = { 1.2, 2, 0.6 }, lean = 10 },
}

-- The aura of a plain leg: flames up the front of the shin and past the knee.
local function walkLeg(colors: Colors, streams: { Stream }, isFull: boolean): Aura
	return {
		follow = "Shin",
		middle = { 0, -1, -5 },
		size = { 6, 26, 4 },
		lean = 0,
		streams = streams,
		glow = { color = colors.body, reach = if isFull then 40 else 24, bright = if isFull then 3 else 1.5 },
		ring = if isFull then { color = ringColor(colors.body), wide = 22, middle = { 0, -24.6, 0 } } else nil,
		shards = if isFull then WALK_SHARDS else {},
	}
end

-- Behind the forearm of an arm that hangs, smaller toward its elbow.
local FOREARM_SHARDS: { Shard } = {
	{ middle = { 0, -12, 17 }, size = { 2.2, 4, 1.3 }, lean = 10 },
	{ middle = { 0.5, -6, 19.5 }, size = { 1.7, 3.2, 1 }, lean = -8 },
	{ middle = { -0.4, -0.5, 21 }, size = { 1.2, 2.4, 0.8 }, lean = 12 },
}

-- The aura of a punching arm: flames up the forearm from the wrist to the elbow, so they trail behind a punch.
local function forearm(colors: Colors, streams: { Stream }, isFull: boolean): Aura
	return {
		follow = "Fore",
		middle = { 0, -5, 5 },
		size = { 10, 24, 8 },
		lean = 0,
		streams = streams,
		glow = { color = colors.body, reach = if isFull then 40 else 24, bright = if isFull then 3 else 1.5 },
		shards = if isFull then FOREARM_SHARDS else {},
	}
end

local function stream(layer: number, color: { number }, move: Sets.Move, scale: number, calm: Calm): Stream
	return {
		layer = layer,
		puff = move.puff,
		color = color,
		rate = move.rate * (if layer == 2 then calm.flames else calm.rate),
		lasts = move.lasts,
		from = move.from * scale * calm.size,
		to = move.to * scale * calm.size,
		rise = move.rise * scale * calm.size,
		fall = move.fall * scale * calm.size,
		shine = move.shine * calm.shine,
		clear = 1 - (1 - move.clear) * calm.solid,
		light = if layer == 2 then true else nil,
		tall = move.tall,
		spin = move.spin,
	}
end

-- A flame's picture shows one whole tongue that grows and burns out by itself. It fills only the middle of the picture, so
-- it is this much bigger than a round puff, stays that big, and climbs less.
local TONGUE, TONGUE_CLIMB = 4, 0.5
local function asTongue(move: Sets.Move): Sets.Move
	if move.puff ~= "Fire" then
		return move
	end
	local tongue = table.clone(move)
	tongue.from, tongue.to = move.from * TONGUE * 0.8, move.from * TONGUE
	tongue.rise = move.rise * TONGUE_CLIMB
	return tongue
end

-- The layers of a set's aura. Behind the body are a deeper, bigger copy of it, which keeps the flame readable against a
-- bright sky or wall, and the smoke that it ends in.
local function streamsOf(set: Sets.Set, scale: number, calm: Calm): { Stream }
	local body, dark = asTongue(set.body), mix({ 0, 0, 0 }, set.color, 0.45)
	body = table.clone(body)
	body.shine = math.min(body.shine, 0.6)
	local copy = table.clone(body)
	copy.rate, copy.from, copy.to = body.rate * 0.5, body.from * 1.3, body.to * 1.35
	copy.shine, copy.clear = 0.1, 0.4
	local tail: Sets.Move = {
		puff = "Smoke",
		rate = 2,
		lasts = 2,
		from = set.body.from * 0.7,
		to = set.body.from * 1.8,
		rise = 9,
		fall = 0,
		shine = 0.2,
		clear = 0.8,
	}
	return {
		stream(2, set.color, body, scale, calm),
		stream(3, dark, copy, scale, calm),
		stream(4, mix(set.color, WHITE, 0.55), asTongue(set.streak), scale, calm),
		stream(6, set.spark, set.bits, scale, calm),
		stream(7, dark, tail, scale, calm),
	}
end

-- Only kinds of parts that have a model in the approved look. Add a kind here when its models are in. The second number is
-- how big its flames are next to those of a leg.
local SHAPES: { [string]: { fit: (Colors, { Stream }, boolean) -> Aura, scale: number } } = {
	Leg = { fit = walkLeg, scale = 0.9 },
	QuadLeg = { fit = quadLeg, scale = 1 },
	SpiderLeg = { fit = hookedLeg, scale = 0.85 },
	ArchSpiderLeg = { fit = archedLeg, scale = 0.85 },
	Railgun = { fit = gun, scale = 0.72 },
	Scattergun = { fit = housing, scale = 0.6 },
	Launcher = { fit = launcher, scale = 0.75 },
	Fist = { fit = forearm, scale = 0.9 },
	Mortar = { fit = mortar, scale = 0.6 },
}

local function calmer(shards: { Shard }): { Shard }
	local smaller: { Shard } = {}
	for _, each in shards do
		local size = { each.size[1] * Auras.CALM.size, each.size[2] * Auras.CALM.size, each.size[3] * Auras.CALM.size }
		table.insert(smaller, { middle = each.middle, size = size, lean = each.lean })
	end
	return smaller
end

-- The aura that a set gives a part, or nothing if this kind of part has none yet.
local function auraOf(id: string, set: Sets.Set): Aura?
	local shape = SHAPES[Parts.jobs[id]]
	if not shape then
		return nil
	end
	local colors = { body = set.color, hot = mix(set.color, WHITE, 0.55) }
	local isFull = set.grade >= 10
	local calm = if isFull then Auras.CALM else CALM_LIGHT
	local aura = shape.fit(colors, streamsOf(set, shape.scale, calm), isFull)
	aura.beat = set.beat
	aura.glow.bright *= calm.light
	aura.glow.reach *= calm.size
	aura.shards = calmer(aura.shards)
	return aura
end

-- Every aura in the colors of its set.
Auras.list = {} :: { [string]: Aura }
for id, set in Sets.of do
	Auras.list[id] = auraOf(id, set)
end

-- The aura of a part whose effects have the palette color `paint`. It moves like the one of its set. Without a color it is
-- that one.
local painted: { [string]: Aura } = {}
function Auras.of(id: string, paint: unknown): Aura?
	local color, usual = EffectColor.of(paint), Auras.list[id]
	if not color or not usual then
		return usual
	end
	local key = `{id} {paint}`
	if not painted[key] then
		local set = table.clone(Sets.of[id])
		set.color, set.spark = color, mix(color, WHITE, 0.5)
		painted[key] = assert(auraOf(id, set), "A part with an aura lost it")
	end
	return painted[key]
end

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
