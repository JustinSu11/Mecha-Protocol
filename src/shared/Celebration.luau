--!strict
-- How a crate opens, without any Roblox objects: it lands, rattles, bursts and shows what was inside. The grade of the
-- best part decides which of four strengths it gets. `src/client/CrateBurst.luau` plays it. Justin approved the design
-- on 2026-12-21. Sizes are in studs and times in seconds.
local Vfx = require("./Vfx")

local Celebration = {}

-- It lands, starts to rattle, bursts, and the show ends.
Celebration.LAND, Celebration.RATTLE, Celebration.BURST, Celebration.ENDS = 0.42, 0.75, 2, 5
-- Thanking for a purchase has no crate to drop, so it starts later in the same show and ends sooner.
Celebration.THANKS_FROM, Celebration.THANKS_END = 1, 4.2
-- When the light starts to fade and has faded.
local FADE_FROM, FADE_TO = 3.7, 4.8
-- How far a loose lid lifts while the crate rattles, as a share of its way.
local LOOSE = 0.045

-- `beam` is how high the light reaches and `beamWidth` how wide it is. `sparks` and `chunks` are thrown out and bounce.
-- `embers` drift up after the burst.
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
}
-- Junk to Street, Riot to Siege, Warlord to Cataclysm, Extinction to Forbidden.
Celebration.looks = {
	{ beam = 0, beamWidth = 0, rings = 1, sparks = 14, chunks = 4, bolts = 0, embers = 0, smoke = 12, light = 1 },
	{ beam = 9, beamWidth = 3, rings = 1, sparks = 26, chunks = 9, bolts = 0, embers = 8, smoke = 18, light = 2 },
	{ beam = 24, beamWidth = 5, rings = 2, sparks = 44, chunks = 16, bolts = 0, embers = 20, smoke = 26, light = 4 },
	{ beam = 60, beamWidth = 7, rings = 3, sparks = 72, chunks = 24, bolts = 6, embers = 40, smoke = 38, light = 6 },
} :: { Look }

function Celebration.look(grade: number): Look
	return Celebration.looks[math.ceil(grade / 3)]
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
function Celebration.height(now: number): number
	local fallen = math.min(now / Celebration.LAND, 1)
	return 1 - fallen * fallen
end

-- How much the crate strains to open, from 0 to 1. Nothing is left of it once it burst.
function Celebration.charge(now: number): number
	return if now < Celebration.BURST then smooth(Celebration.RATTLE, Celebration.BURST, now) else 0
end

-- How far the lid is open. It swings a little too far and settles at 1.
function Celebration.lid(now: number): number
	local since = now - Celebration.BURST
	if since < 0 then
		return Celebration.charge(now) * LOOSE * (0.5 + 0.5 * math.sin(now * 44))
	end
	return 1 - math.exp(-9 * since) * math.cos(13 * since)
end

-- How much of the light is left after the burst.
function Celebration.glow(now: number): number
	return if now < Celebration.BURST then 0 else 1 - smooth(FADE_FROM, FADE_TO, now)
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

-- The crate hits the deck.
Celebration.landing = {
	layers = {
		{
			layer = 5,
			kind = "Puffs",
			at = 0,
			lasts = 1.3,
			color = DUST,
			from = 4,
			to = 11,
			count = 14,
			speed = 15,
			spread = 85,
			drag = 3,
			light = true,
		},
	},
	skipped = {},
} :: Vfx.Effect

-- The burst itself, in the color of the grade. The beam, the lightning, the bouncing sparks and the scrap are parts of
-- their own in CrateBurst.
function Celebration.burst(grade: number, color: { number }, lightShare: number): Vfx.Effect
	local look = Celebration.look(grade)
	local size = 1 + 0.35 * (math.ceil(grade / 3) - 1)
	local layers: { Vfx.Layer } = {
		{ layer = 1, kind = "Ball", at = 0, lasts = 0.25, color = WHITE, from = 1.5, to = 3.5 * size, light = true },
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
			lasts = 2.4,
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
	for at = 1, look.rings do
		local ring: Vfx.Layer = {
			layer = 5,
			kind = "Ring",
			at = (at - 1) * 0.16,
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
