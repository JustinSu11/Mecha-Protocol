--!strict
-- How a crate opens, without any Roblox objects: it slams down, strains, bursts and shows the real part. The grade of the
-- best part decides which of four strengths it gets, and how long it takes. `src/client/CrateBurst.luau`, `CrateLight.luau`
-- and `CratePrize.luau` play it. Justin approved the design on 2026-12-21, and asked for quick openings with more effects
-- on 2026-12-26. "Make the animation more satisfying", also from Justin that day: so it has a beat now. The crate knocks from
-- inside, harder and faster, holds its breath, and bursts, and the part slams into place. Sizes are in studs and times in
-- seconds.
local Vfx = require("./Vfx")

local Celebration = {}

-- When it lands, when the first and the last knock come from inside, when it bursts, when the part slams into place, turns from a
-- bright shape into itself and gets its name, and when the show ends.
export type Times = { land: number, rattle: number, last: number, burst: number, show: number, ends: number }
-- By strength. Claude's choices, after measured openings: Overwatch 2 takes 2.5 seconds from the landing to the flash, and
-- Clash Royale 0.7 to 3.4 for a chest.
Celebration.times = {
	{ land = 0.22, rattle = 0.3, last = 0.3, burst = 0.5, show = 0.6, ends = 1.4 },
	{ land = 0.28, rattle = 0.4, last = 0.66, burst = 1, show = 1.25, ends = 2.6 },
	{ land = 0.3, rattle = 0.45, last = 1.02, burst = 1.4, show = 1.9, ends = 3.8 },
	{ land = 0.32, rattle = 0.55, last = 1.35, burst = 1.75, show = 2.5, ends = 5 },
} :: { Times }
-- Thanking for a purchase has no crate, so nothing lands or rattles, and it takes the same time for everything.
Celebration.thanks = { land = -0.6, rattle = -0.25, last = 0.7, burst = 1, show = 1, ends = 3.2 } :: Times
-- How long the light takes to fade, and how long before the end it is gone.
local FADES, DARK = 0.7, 0.1
-- Once the crate stands again after the last knock, it holds its breath: everything stands still and goes dark. That takes
-- this long to begin.
local HUSH = 0.07
-- The knocks: how much faster they get, how weak the first one of several is next to the last, how long the crate is in the
-- air, how high it jumps, how far the lid pops up, as a share of its way, and how fast the light fades that gets out.
local FASTER, WEAKEST = 0.75, 0.25
local JUMPS, JUMP, POPS, FLASHES = 0.17, 1.5, 0.15, 0.11
-- How far it tips over at a knock, in radians, how fast it rocks and how fast that ends.
local TIPS, ROCKS, STEADIES = 0.13, 26, 8
-- How far the pad gives way under the crate when it lands, at a knock and while it holds its breath.
local GIVES, GIVES_KNOCK, CROUCH = 0.55, 0.3, 0.4
-- At the burst the scene stands still for this long, by strength, and catches up until the part shows. Fighting games do that
-- at each hard hit, and it is what makes a hit feel heavy.
local STOPS, STOP_AFTER = { 0.03, 0.05, 0.07, 0.09 }, 0.02
-- The part turns this many times a second before it slams into place, and draws back for this long first. Then it goes on
-- turning by this many radians a second, slowly enough that its best side stays in view.
local TURNS, DRAWS, TURNS_ON = 2.6, 0.13, 0.2
-- How long the slam itself takes, and how long the part stays at its closest.
local SLAMS, STAYS = 0.05, 0.05
-- The light stays white until the last knock and takes this long to turn into the color of the grade. It changes only once
-- and goes straight to the true grade, so it never looks like a better part than it is.
local COLORS = 0.07
-- How long and how high the crate hops after it lands.
local HOPS, HOP = 0.16, 0.8
-- How long the light of the hangar takes to go down after the landing, and to come back at the end.
local DOWN, BACK = 0.3, 0.35
-- How much more of it goes while the crate holds its breath, and for the first moment after the burst.
local DARKER = 0.15
-- From this strength on, the view goes darker while the crate holds its breath, flashes once at the burst, and has richer
-- colors for a moment.
Celebration.LOUD = 3
local HUSHED = 0.25
local FLASH, FLASH_LASTS, RICH, RICH_LASTS = 0.12, 0.1, 0.35, 1.1

-- `beam` is how high the light reaches and `beamWidth` how wide it is. `sparks` and `chunks` are thrown out and bounce.
-- `embers` drift up after the burst. While the crate falls, `streaks` of light follow it. Then it `knocks`: `shafts` of light
-- shoot out of its seam, `ribbons` circle it, it draws in `motes` of light, and `floats` of scrap lift off. Then a `curtain` of rays shoots up around the pad. `back` is how much light is behind the part, which `glints`. The hangar is
-- bright, so its light goes down by the share `dim` meanwhile, or nobody could see all this.
export type Look = {
	beam: number,
	beamWidth: number,
	rings: number,
	sparks: number,
	chunks: number,
	bolts: number,
	embers: number,
	smoke: number,
	light: number,
	streaks: number,
	shafts: number,
	ribbons: number,
	motes: number,
	knocks: number,
	floats: number,
	curtain: number,
	back: number,
	glints: number,
	dim: number,
}
-- Junk to Street, Riot to Siege, Warlord to Meltdown, Extinction to Calamity.
Celebration.looks = {
	{
		beam = 0,
		beamWidth = 0,
		rings = 1,
		sparks = 18,
		chunks = 5,
		bolts = 0,
		embers = 0,
		smoke = 8,
		light = 1.5,
		streaks = 3,
		shafts = 4,
		ribbons = 0,
		motes = 16,
		knocks = 1,
		floats = 0,
		curtain = 0,
		back = 0,
		glints = 0,
		dim = 0.2,
	},
	{
		beam = 12,
		beamWidth = 3,
		rings = 1,
		sparks = 34,
		chunks = 10,
		bolts = 0,
		embers = 12,
		smoke = 12,
		light = 2.5,
		streaks = 4,
		shafts = 6,
		ribbons = 1,
		motes = 40,
		knocks = 2,
		floats = 0,
		curtain = 10,
		back = 0.7,
		glints = 5,
		dim = 0.4,
	},
	{
		beam = 28,
		beamWidth = 5,
		rings = 2,
		sparks = 56,
		chunks = 18,
		bolts = 0,
		embers = 28,
		smoke = 16,
		light = 4.5,
		streaks = 6,
		shafts = 9,
		ribbons = 2,
		motes = 70,
		knocks = 3,
		floats = 7,
		curtain = 18,
		back = 0.85,
		glints = 9,
		dim = 0.6,
	},
	{
		beam = 60,
		beamWidth = 7,
		rings = 3,
		sparks = 84,
		chunks = 26,
		bolts = 6,
		embers = 50,
		smoke = 20,
		light = 6,
		streaks = 8,
		shafts = 12,
		ribbons = 3,
		motes = 110,
		knocks = 4,
		floats = 11,
		curtain = 26,
		back = 1,
		glints = 14,
		dim = 0.7,
	},
} :: { Look }

function Celebration.strength(grade: number): number
	return math.ceil(grade / 3)
end

function Celebration.look(grade: number): Look
	return Celebration.looks[Celebration.strength(grade)]
end

function Celebration.time(grade: number): Times
	return Celebration.times[Celebration.strength(grade)]
end

-- How much of the light a crate gets. The Contraband's lid is nearly white, so the full light turns it into one white
-- patch. The other crates are dark enough for all of it.
local LIGHT_SHARES: { [string]: number } = { Contraband = 0.2 }

function Celebration.lightShare(crate: string?): number
	return if crate then LIGHT_SHARES[crate] or 1 else 1
end

local function smooth(from: number, to: number, at: number): number
	local share = math.clamp((at - from) / (to - from), 0, 1)
	return share * share * (3 - 2 * share)
end

-- How far above the deck the crate still is, as a share of the way it falls.
function Celebration.height(times: Times, now: number): number
	local fallen = math.min(now / times.land, 1)
	return 1 - fallen * fallen
end

-- How high the crate hops off the pad after it landed, in studs.
function Celebration.hop(times: Times, now: number): number
	local share = (now - times.land) / HOPS
	return if share > 0 and share < 1 then HOP * 4 * share * (1 - share) else 0
end

-- How much the crate strains to open, from 0 to 1. Nothing is left of it once it burst.
function Celebration.charge(times: Times, now: number): number
	return if now < times.burst then smooth(times.rattle, times.burst, now) else 0
end

-- How much of the grade's color the light has, from 0 to 1. Until the last knock it is white.
function Celebration.tint(times: Times, now: number): number
	return smooth(times.last, times.last + COLORS, now)
end

-- When it knocks from inside. The knocks come faster and faster, and then it holds its breath.
function Celebration.beats(times: Times, count: number): { number }
	local beats = {}
	for at = 1, count do
		local share = if count == 1 then 0 else ((at - 1) / (count - 1)) ^ FASTER
		table.insert(beats, times.rattle + (times.last - times.rattle) * share)
	end
	return beats
end

-- How hard each knock is, up to 1 for the last one.
function Celebration.force(at: number, count: number): number
	return if count == 1 then 1 else WEAKEST + (1 - WEAKEST) * (at - 1) / (count - 1)
end

-- What the last knock does to the crate right now. How high it jumps, in studs, how far it tips over, in radians, how far the
-- lid pops up, as a share of its way, how bright the light is that gets out, from 0 to 1, and how far the view has moved in.
export type Knocked = { up: number, tips: number, lid: number, light: number, near: number }
function Celebration.knocked(times: Times, count: number, now: number): Knocked
	local result: Knocked = { up = 0, tips = 0, lid = 0, light = 0, near = 0 }
	if now >= times.burst then
		result.near = 1
		return result
	end
	for at, beat in Celebration.beats(times, count) do
		local since = now - beat
		if since < 0 then
			break
		end
		local force = Celebration.force(at, count)
		local share = math.min(since / JUMPS, 1)
		result.up = JUMP * force * 4 * share * (1 - share)
		result.lid = POPS * force * math.sin(math.pi * share ^ 0.6)
		-- Over the other edge each time.
		local side = if at % 2 == 0 then -1 else 1
		result.tips = side * TIPS * force * math.sin(ROCKS * since) * math.exp(-STEADIES * since)
		result.light = force * math.exp(-since / FLASHES)
		result.near += smooth(0, 0.18, since) / count
	end
	-- Nothing moves any more while it holds its breath.
	local still = 1 - Celebration.breath(times, now)
	result.tips *= still
	result.light *= still
	return result
end

-- How far everything holds its breath before the burst, from 0 to 1.
function Celebration.breath(times: Times, now: number): number
	local from = math.min(times.last + JUMPS, times.burst - 0.02 - HUSH / 2)
	return if now < times.burst then smooth(from, math.min(from + HUSH, times.burst - 0.02), now) else 0
end

-- How far the pad is pressed down, in studs.
function Celebration.dip(times: Times, count: number, now: number): number
	local function gives(since: number): number
		return if since < 0 then 0 else math.exp(-9 * since) * math.cos(16 * since) * math.min(since / 0.02, 1)
	end
	local dip = GIVES * gives(now - times.land)
	for at, beat in Celebration.beats(times, count) do
		dip += GIVES_KNOCK * Celebration.force(at, count) * gives(now - beat - JUMPS)
	end
	dip += CROUCH * Celebration.breath(times, now)
	-- The burst kicks it down once more.
	dip += 2 * GIVES * gives(now - times.burst)
	-- The pad is 1 stud high. Deeper, it goes under the white circle that is painted on the deck.
	return math.clamp(dip, -0.2, 0.45)
end

-- What time it is in the show, when it has run for `real` seconds: it stands still for a moment right after the burst, and
-- has caught up when the part shows.
function Celebration.clock(times: Times, strength: number, real: number): number
	local from, stop = times.burst + STOP_AFTER, STOPS[strength]
	if real <= from or real >= times.show then
		return real
	end
	return math.max(from, times.show - (times.show - real) * (times.show - from) / (times.show - from - stop))
end

-- Where the lid that flies off is `since` seconds after the burst: how high, how far to the left, so it never hides the
-- part, how far back, and how far it turned, in radians.
function Celebration.blown(since: number): (number, number, number, number)
	return 48 * since - 12 * since * since, 74 * since, 6 * since, 11 * since
end

-- How much of the light is left after the burst.
function Celebration.glow(times: Times, now: number): number
	return if now < times.burst then 0 else 1 - smooth(times.ends - DARK - FADES, times.ends - DARK, now)
end

-- How far the part came out of the crate, from 0 to 1. It shoots a little too far and settles.
function Celebration.rise(since: number): number
	return if since <= 0 then 0 else 1 - math.exp(-4.5 * since) * math.cos(2.6 * since)
end

-- How far the part has turned, in radians. It spins fast, stops at 0 when it slams into place, and then turns slowly on.
function Celebration.spin(times: Times, now: number): number
	local flies = times.show - times.burst
	local left = math.clamp((times.show - now) / flies, 0, 1)
	return -2 * math.pi * TURNS * flies * left ^ 1.6 + TURNS_ON * math.max(now - times.show, 0)
end

-- How far the part is toward the player: it draws back to -1, slams forward to 1, stays there a moment and settles at 0.
function Celebration.punch(times: Times, now: number): number
	local since = now - times.show
	if since < 0 then
		return -smooth(-math.min(DRAWS, (times.show - times.burst) / 2), 0, since)
	end
	local settles = math.max(since - SLAMS - STAYS, 0)
	return if since < SLAMS then 2 * since / SLAMS - 1 else math.exp(-7 * settles) * math.cos(13 * settles)
end

-- How much the part still glows, from 1, a shape in the color of the grade, to 0, the part itself, and how much of the white
-- edge around it is left. The white has to be gone in about three pictures: with 0.12 seconds, a blind critic saw a gun that
-- dissolves into light instead of a hit.
function Celebration.shape(times: Times, now: number): (number, number)
	return 1 - smooth(times.show, times.show + 0.05, now), 1 - smooth(times.show, times.show + 0.25, now)
end

-- How bright the beam still is, as a share. It steps back when the part slams into place in front of it.
function Celebration.column(times: Times, now: number): number
	return if times.show > times.burst then 1 - 0.6 * smooth(times.show - 0.06, times.show, now) else 1
end

-- How far the view has moved on from the crate to the part, from 0 to 1. It keeps up with the part, which would leave the
-- top of the screen otherwise.
function Celebration.follow(times: Times, now: number): number
	return smooth(times.burst - 0.04, times.burst + 0.46, now)
end

-- How far the light of the hangar is down, from 0 to 1.
function Celebration.dim(grade: number, times: Times, now: number): number
	local down = smooth(times.land, times.land + DOWN, now) * (1 - smooth(times.ends - BACK, times.ends, now))
	local after = if now >= times.burst then 1 - smooth(times.burst, times.show, now) else 0
	return down * (Celebration.look(grade).dim + DARKER * math.max(Celebration.breath(times, now), after))
end

-- How much brighter or darker the whole view is, and how much richer its colors are. Both are over in a moment.
function Celebration.tone(times: Times, now: number): (number, number)
	local since = now - times.burst
	if since < 0 then
		return -HUSHED * Celebration.breath(times, now), 0
	end
	return FLASH * math.max(0, 1 - since / FLASH_LASTS), RICH * (1 - smooth(0, RICH_LASTS, since))
end

-- Where something thrown is after `age` seconds. It starts `height` above the floor, flies `up` studs a second, falls
-- with `gravity`, and keeps `keep` of its speed up and `slide` of its speed along at each bounce. Returns its height,
-- its speed up, and how many seconds of its first speed along it has covered.
function Celebration.thrown(
	height: number,
	up: number,
	gravity: number,
	keep: number,
	slide: number,
	age: number
): (number, number, number)
	local along, pace, left = 0, 1, age
	for _ = 1, 4 do
		local hit = (up + math.sqrt(up * up + 2 * gravity * height)) / gravity
		if left < hit then
			return height + up * left - gravity * left * left / 2, up - gravity * left, along + pace * left
		end
		along += pace * hit
		left -= hit
		height, up, pace = 0, (gravity * hit - up) * keep, pace * slide
	end
	return 0, 0, along
end

local WHITE, SOOT, DUST, GOLD = { 255, 250, 240 }, { 40, 42, 46 }, { 125, 118, 108 }, { 255, 190, 70 }
-- Sparks of steel on steel, hot and cooling down.
local HOT, COOL = { 255, 226, 170 }, { 255, 120, 40 }

-- The crate slams onto the deck: a flash along its edge, two waves, dust and sparks that skid away.
function Celebration.landing(grade: number): Vfx.Effect
	local strength = Celebration.strength(grade)
	local size = 0.85 + 0.15 * strength
	return {
		layers = {
			{
				layer = 1,
				kind = "Puffs",
				puff = "Flare",
				at = 0,
				lasts = 0.16,
				color = WHITE,
				from = 20 * size,
				to = 30 * size,
				count = 1,
				speed = 0,
				light = true,
			},
			{
				layer = 4,
				kind = "Puffs",
				puff = "Needle",
				at = 0,
				lasts = 0.45,
				color = HOT,
				cools = COOL,
				from = 3.4,
				to = 0.8,
				count = 8 + 5 * strength,
				speed = 58 * size,
				spread = 84,
				drag = 3,
				fall = 40,
			},
			{
				layer = 5,
				kind = "Ring",
				at = 0,
				lasts = 0.4,
				color = WHITE,
				from = 12,
				to = 46 * size,
				light = true,
			},
			{
				layer = 5,
				kind = "Ring",
				at = 0,
				lasts = 0.7,
				color = DUST,
				from = 16,
				to = 58 * size,
				soft = true,
			},
			{
				layer = 7,
				kind = "Puffs",
				puff = "Haze",
				at = 0,
				lasts = 0.8,
				color = DUST,
				from = 3,
				to = 9 * size,
				count = 10 + 3 * strength,
				speed = 40 * size,
				spread = 88,
				drag = 4,
				-- It stays low, and the crate shows through it.
				fall = 30,
				clear = 0.5,
				light = true,
			},
			{
				layer = 8,
				kind = "Light",
				at = 0,
				lasts = 0.3,
				color = WHITE,
				from = 2 + strength,
				to = 40,
				light = true,
			},
		},
		skipped = {
			[2] = "The crate itself is the body of this.",
			[3] = "The dust is darker than the flash already.",
			[6] = "Nothing breaks. The scrap flies at the burst.",
		},
	}
end

-- One knock from inside: a flash around the crate, a wave over the deck, sparks and a little dust. `force` goes up to 1.
function Celebration.knock(color: { number }, force: number): Vfx.Effect
	return {
		layers = {
			{
				layer = 1,
				kind = "Puffs",
				puff = "Flare",
				at = 0,
				lasts = 0.14,
				color = color,
				from = 10 * force,
				to = 20 * force,
				count = 1,
				speed = 0,
				clear = 0.45,
				light = true,
			},
			{
				layer = 4,
				kind = "Puffs",
				puff = "Needle",
				at = 0,
				lasts = 0.4,
				color = HOT,
				cools = COOL,
				from = 3 * force,
				to = 0.5,
				count = math.round(16 * force),
				speed = 52 * force,
				spread = 88,
				drag = 3,
				fall = 40,
			},
			{
				layer = 5,
				kind = "Ring",
				at = 0,
				lasts = 0.35,
				color = color,
				from = 12,
				to = 20 + 26 * force,
				light = true,
			},
			{
				layer = 7,
				kind = "Puffs",
				puff = "Haze",
				at = 0,
				-- Gone before the crate holds its breath.
				lasts = 0.3,
				color = DUST,
				from = 2,
				to = 6 * force,
				count = math.round(7 * force),
				speed = 28 * force,
				spread = 88,
				drag = 4,
				fall = 20,
				clear = 0.6,
			},
			{
				layer = 8,
				kind = "Light",
				at = 0,
				lasts = 0.2,
				color = color,
				-- The floor of the hangar is white. More than this turns it and the crate into one white patch.
				from = 2 * force,
				to = 44,
				light = true,
			},
		},
		skipped = {
			[2] = "The shafts of light are the body, in CrateLight.",
			[3] = "It is over in a moment.",
			[6] = "The scrap floats up in CrateLight.",
		},
	}
end

-- The crate pulls all light in over the deck and holds its breath.
function Celebration.pulse(color: { number }): Vfx.Effect
	return {
		layers = {
			{ layer = 5, kind = "Ring", at = 0, lasts = 0.22, color = color, from = 44, to = 12, light = true },
		},
		skipped = {
			[1] = "The seam of the crate is the core, in CrateLight.",
			[2] = "The shafts of light are the body, in CrateLight.",
			[3] = "It is over in a moment.",
			[4] = "The ribbons and motes are the motion, in CrateLight.",
			[6] = "The scrap floats up in CrateLight.",
			[7] = "The burst ends it.",
			[8] = "The lamp in the crate is the light, in CrateBurst.",
		},
	}
end

-- The moment the part slams into place and turns from light into itself: a second burst around it, that looks at the player.
-- The view is only about 15 studs away then, and Bursts draws puffs up to 11 studs closer than they are. So all of them
-- start behind the part, or they would be behind the player.
function Celebration.shine(grade: number, color: { number }): Vfx.Effect
	local strength = Celebration.strength(grade)
	return {
		layers = {
			{
				layer = 1,
				kind = "Puffs",
				puff = "Heart",
				at = 0,
				lasts = 0.2,
				-- A small white core right behind the part, in front of the light there, with spikes that reach past it. Farther
				-- back it drowned in that light, and one that filled the view hid the part.
				color = WHITE,
				from = 10 + 4 * strength,
				to = 14 + 5 * strength,
				count = 1,
				speed = 0,
				ahead = -9,
				light = true,
			},
			-- A wave toward the player, around the part: a thin white line, and a soft, torn one in the color of the grade that
			-- follows it. A thick even one looked drawn, and the torn one alone looked like red fog.
			{
				layer = 5,
				kind = "Ring",
				line = 3,
				at = 0,
				lasts = 0.25,
				color = WHITE,
				from = 8,
				to = 28 + 9 * strength,
				light = true,
			},
			{
				layer = 5,
				kind = "Ring",
				soft = true,
				at = 0,
				lasts = 0.35,
				color = color,
				from = 8,
				to = 26 + 9 * strength,
				light = true,
			},
			-- Splinters that fly off it.
			{
				layer = 6,
				kind = "Puffs",
				puff = "Shard",
				at = 0,
				lasts = 0.8,
				color = GOLD,
				from = 1.5,
				to = 0.5,
				count = 5 * strength,
				speed = 34 + 6 * strength,
				spread = 180,
				drag = 1.5,
				fall = 26,
				ahead = -9,
			},
			{
				layer = 4,
				kind = "Puffs",
				puff = "Needle",
				at = 0,
				lasts = 0.5,
				color = WHITE,
				cools = color,
				from = 3.6,
				to = 0.6,
				count = 10 * strength,
				speed = 60 + 12 * strength,
				spread = 180,
				drag = 2.5,
				ahead = -9,
			},
			{
				layer = 7,
				kind = "Puffs",
				puff = "Ember",
				at = 0.05,
				lasts = 1.2,
				color = color,
				from = 1.1,
				to = 0.1,
				count = 6 * strength,
				speed = 18,
				spread = 180,
				drag = 1.5,
				fall = 8,
				ahead = -9,
			},
			{
				layer = 8,
				kind = "Light",
				at = 0,
				lasts = 0.5,
				color = color,
				from = 2 + strength,
				to = 50,
				light = true,
			},
		},
		skipped = {
			[2] = "The part itself is the body, as a white shape.",
			[3] = "CratePrize puts a dark patch behind the part.",
		},
	}
end

-- The burst itself, in the color of the grade. The beam, the lightning, the bouncing sparks and the scrap are parts of
-- their own in CrateBurst.
function Celebration.burst(grade: number, color: { number }, lightShare: number): Vfx.Effect
	local look = Celebration.look(grade)
	local strength = Celebration.strength(grade)
	local size = 1 + 0.35 * (strength - 1)
	-- The bolts and the red light come first. When the scene moves again, the white heart and the sparks go off, and the part
	-- shoots out with them.
	local moves = STOP_AFTER + STOPS[strength]
	local layers: { Vfx.Layer } = {
		{
			layer = 1,
			kind = "Puffs",
			puff = "Heart",
			at = moves,
			lasts = 0.13,
			color = WHITE,
			from = 7 * size,
			to = 11 * size,
			count = 1,
			speed = 0,
			light = true,
		},
		{
			layer = 2,
			kind = "Puffs",
			at = 0,
			lasts = 0.6,
			color = color,
			from = 4 * size,
			to = 9 * size,
			count = 8,
			speed = 8,
			spread = 60,
			drag = 3,
			glow = 1,
			-- Eight glowing puffs add up, and the open lid has to show through them.
			clear = 0.65,
			light = true,
		},
		{
			layer = 3,
			kind = "Puffs",
			at = 0,
			-- Gone before the part shows, or it would stand in smoke.
			lasts = 1.1,
			color = SOOT,
			from = 5 * size,
			to = 12 * size,
			count = look.smoke,
			speed = 14 * size,
			spread = 80,
			drag = 2.5,
		},
		{
			layer = 4,
			kind = "Puffs",
			puff = "Spark",
			at = moves,
			lasts = 1.1,
			color = color,
			from = 0.9,
			to = 0.1,
			count = 8 + look.sparks // 2,
			speed = 34 * size,
			spread = 65,
			fall = 30,
			glow = 1,
			streak = true,
		},
		{
			layer = 8,
			kind = "Light",
			at = 0,
			lasts = 0.9,
			color = color,
			from = (1.5 + look.light / 2) * lightShare,
			to = 60,
			light = true,
		},
	}
	if strength >= Celebration.LOUD then
		local fire: Vfx.Layer = {
			layer = 2,
			kind = "Puffs",
			puff = "Blaze",
			at = moves,
			lasts = 0.5,
			color = color,
			from = 8,
			to = 13 * size,
			count = 3,
			speed = 16,
			spread = 50,
			drag = 3,
			clear = 0.5,
		}
		table.insert(layers, fire)
	end
	for at = 1, look.rings do
		local ring: Vfx.Layer = {
			layer = 5,
			kind = "Ring",
			at = (at - 1) * 0.12,
			lasts = 0.9 + at * 0.15,
			color = if at == 1 then WHITE else color,
			from = 6,
			to = 34 * size + at * 14,
			light = at == 1,
		}
		table.insert(layers, ring)
	end
	return { layers = layers, skipped = { [6] = "CrateBurst throws the scrap", [7] = "embers and the fading beam" } }
end

return Celebration
