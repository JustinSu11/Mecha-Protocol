--!strict
-- How a crate opens, without any Roblox objects: it slams down, strains, bursts and shows the real part. The grade of the
-- best part decides which of four strengths it gets, and how long it takes. `src/client/CrateBurst.luau`, `CrateLight.luau`
-- and `CratePrize.luau` play it. Justin approved the design on 2026-12-21, and asked for quick openings with more effects
-- on 2026-12-26. Sizes are in studs and times in seconds.
local Vfx = require("./Vfx")

local Celebration = {}

-- When it lands, starts to rattle and bursts, when the part turns from a bright shape into itself and its name shows, and
-- when the show ends.
export type Times = { land: number, rattle: number, burst: number, show: number, ends: number }
-- By strength. Claude's choices, after measured openings: Overwatch 2 takes 2.5 seconds from the landing to the flash, and
-- Clash Royale 0.7 to 3.4 for a chest. The last one waits a second from the burst to the name, as its sound does.
Celebration.times = {
	{ land = 0.22, rattle = 0.27, burst = 0.5, show = 0.6, ends = 1.4 },
	{ land = 0.28, rattle = 0.4, burst = 1, show = 1.25, ends = 2.6 },
	{ land = 0.3, rattle = 0.45, burst = 1.4, show = 1.9, ends = 3.8 },
	{ land = 0.32, rattle = 0.5, burst = 1.75, show = 2.75, ends = 5 },
} :: { Times }
-- Thanking for a purchase has no crate, so nothing lands or rattles, and it takes the same time for everything.
Celebration.thanks = { land = -0.6, rattle = -0.25, burst = 1, show = 1, ends = 3.2 } :: Times
-- How long the light takes to fade, and how long before the end it is gone.
local FADES, DARK = 0.7, 0.1
-- How far a loose lid lifts while the crate rattles, as a share of its way.
local LOOSE = 0.045
-- The light stays white for this share of the straining and has the color of the grade after that share. It changes only
-- once and goes straight to the true grade, so it never looks like a better part than it is.
local WHITE_UNTIL, COLORED_FROM = 0.4, 0.85
-- How long and how high the crate hops after it lands.
local HOPS, HOP = 0.16, 0.8
-- How long the light of the hangar takes to go down after the landing, and to come back at the end.
local DOWN, BACK = 0.3, 0.35
-- From this strength on, the view gets a little darker right before the burst, and the color of the grade washes over it.
Celebration.LOUD = 3
local DIMS, DIM, WASHES, WASH = 0.28, 0.09, 0.7, 0.3

-- `beam` is how high the light reaches and `beamWidth` how wide it is. `sparks` and `chunks` are thrown out and bounce.
-- `embers` drift up after the burst. While the crate falls, `streaks` of light follow it. While it strains, `shafts` of light
-- leak out of its seam, `ribbons` circle it, it draws in `motes` of light, `pulses` run over the deck, and `floats` of scrap
-- lift off. Then a `curtain` of rays shoots up around the pad, and `rays` turn behind the part, which `glints`. The hangar is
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
	pulses: number,
	floats: number,
	curtain: number,
	rays: number,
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
		pulses = 1,
		floats = 0,
		curtain = 0,
		rays = 0,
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
		pulses = 2,
		floats = 0,
		curtain = 10,
		rays = 8,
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
		pulses = 3,
		floats = 7,
		curtain = 18,
		rays = 12,
		glints = 9,
		dim = 0.55,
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
		pulses = 4,
		floats = 11,
		curtain = 26,
		rays = 16,
		glints = 14,
		dim = 0.65,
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

-- How much of the grade's color the light has, from 0 to 1. Until then it is white.
function Celebration.tint(times: Times, now: number): number
	local lasts = times.burst - times.rattle
	return smooth(times.rattle + lasts * WHITE_UNTIL, times.rattle + lasts * COLORED_FROM, now)
end

-- When the pulses run over the deck. They come faster and faster.
function Celebration.beats(times: Times, count: number): { number }
	local beats = {}
	for at = 1, count do
		table.insert(beats, times.rattle + (times.burst - times.rattle) * (at / (count + 1)) ^ 0.6)
	end
	return beats
end

-- How far the loose lid lifts while the crate strains, as a share of its way.
function Celebration.lid(times: Times, now: number): number
	return Celebration.charge(times, now) * LOOSE * (0.5 + 0.5 * math.sin(now * 44))
end

-- Where the lid that flies off is `since` seconds after the burst: how high, how far back, and how far it turned, in radians.
function Celebration.blown(since: number): (number, number, number)
	return 75 * since, 12 * since, 7 * since
end

-- How much of the light is left after the burst.
function Celebration.glow(times: Times, now: number): number
	return if now < times.burst then 0 else 1 - smooth(times.ends - DARK - FADES, times.ends - DARK, now)
end

-- How far the part came out of the crate, from 0 to 1. It shoots a little too far and settles.
function Celebration.rise(since: number): number
	return if since <= 0 then 0 else 1 - math.exp(-5 * since) * math.cos(5 * since)
end

-- How far the part has turned, in radians: fast at first, then slowly on.
function Celebration.spin(since: number): number
	return 7 * (1 - math.exp(-2.6 * math.max(since, 0))) + 0.5 * math.max(since, 0)
end

-- How bright the part still is, from 1, only a shape of light, to 0, the part itself.
function Celebration.shape(times: Times, now: number): number
	return 1 - smooth(times.show, times.show + 0.35, now)
end

-- How far the view has moved on from the crate to the part, from 0 to 1. It keeps up with the part, which would leave the
-- top of the screen otherwise.
function Celebration.follow(times: Times, now: number): number
	return smooth(times.burst - 0.05, times.burst + 0.4, now)
end

-- How far the light of the hangar is down, from 0 to 1.
function Celebration.dim(grade: number, times: Times, now: number): number
	local down = smooth(times.land, times.land + DOWN, now) * (1 - smooth(times.ends - BACK, times.ends, now))
	return Celebration.look(grade).dim * down
end

-- How much darker the whole view is, and how much of the grade's color lies over it. Both are over in a moment.
function Celebration.tone(times: Times, now: number): (number, number)
	if now < times.burst then
		return DIM * smooth(times.burst - DIMS, times.burst - DIMS / 3, now), 0
	end
	return 0, WASH * (1 - smooth(times.burst, times.burst + WASHES, now))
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

local WHITE, SOOT, DUST = { 255, 250, 240 }, { 40, 42, 46 }, { 125, 118, 108 }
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

-- The crate pulls light in over the deck.
function Celebration.pulse(color: { number }): Vfx.Effect
	return {
		layers = {
			{ layer = 5, kind = "Ring", at = 0, lasts = 0.3, color = color, from = 40, to = 15, light = true },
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

-- The moment the part turns from light into itself: a second, smaller burst around it.
function Celebration.shine(grade: number, color: { number }): Vfx.Effect
	local strength = Celebration.strength(grade)
	return {
		layers = {
			{
				layer = 1,
				kind = "Puffs",
				puff = "Flare",
				at = 0,
				lasts = 0.3,
				color = WHITE,
				from = 14 + 6 * strength,
				to = 20 + 9 * strength,
				count = 1,
				speed = 0,
				clear = 0.2,
				light = true,
			},
			{
				layer = 2,
				kind = "Puffs",
				puff = "Glow",
				at = 0,
				lasts = 0.4,
				color = color,
				from = 16,
				to = 20 + 8 * strength,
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
				lasts = 0.5,
				color = WHITE,
				cools = color,
				from = 3.6,
				to = 0.6,
				count = 8 * strength,
				speed = 46 + 8 * strength,
				spread = 180,
				drag = 2.5,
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
			},
			{
				layer = 8,
				kind = "Light",
				at = 0,
				lasts = 0.5,
				color = color,
				from = 3 + strength,
				to = 50,
				light = true,
			},
		},
		skipped = {
			[3] = "A dark copy would hide the part.",
			[5] = "It hangs in the air. The curtain of rays on the pad goes up again with it.",
			[6] = "The scrap flew at the burst.",
		},
	}
end

-- The burst itself, in the color of the grade. The beam, the lightning, the bouncing sparks and the scrap are parts of
-- their own in CrateBurst.
function Celebration.burst(grade: number, color: { number }, lightShare: number): Vfx.Effect
	local look = Celebration.look(grade)
	local strength = Celebration.strength(grade)
	local size = 1 + 0.35 * (strength - 1)
	local layers: { Vfx.Layer } = {
		{
			layer = 1,
			kind = "Puffs",
			puff = "Heart",
			at = 0,
			lasts = 0.22,
			color = WHITE,
			from = 14 * size,
			to = 22 * size,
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
			at = 0,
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
			from = (4 + look.light * 2) * lightShare,
			to = 60,
			light = true,
		},
	}
	if strength >= Celebration.LOUD then
		local fire: Vfx.Layer = {
			layer = 2,
			kind = "Puffs",
			puff = "Blaze",
			at = 0,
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
