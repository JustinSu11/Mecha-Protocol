--!strict
-- What each kind of weapon looks like when it fires, while its shot flies and where it lands, without any Roblox objects.
-- Justin asked for them on 2026-12-24 ("vfx for weapon shooting/impact"). `src/client/Bursts.luau` plays the effects and
-- `src/client/Tracers.luau` the shots. Every effect has the eight layers of AGENTS.md, some of them made of two or three
-- emitters. Sizes are in studs and times in seconds, for a gun of Junk-Grade. How it all looks is Claude's
-- choice, after Armored Core VI, MechWarrior 5 and Robocraft.
local EffectColor = require("./EffectColor")
local Parts = require("./Parts")
local RailFx = require("./RailFx")
local Sets = require("./Sets")
local ShotKind = require("./ShotKind")
local Vfx = require("./Vfx")

local ShotFx = {}

type Color = { number }
type Layer = Vfx.Layer
type Effect = Vfx.Effect

-- A shot in the air: a white-hot head that pulls a thin tail, `wide` and `long` studs. `smoke` is how many seconds the
-- line that it leaves in the air stays.
export type Bolt = { wide: number, long: number, bright: number, smoke: number? }
-- One gun in one color. `strength` is how big its muzzle and its hits are, next to those of Junk-Grade. A fist has no
-- muzzle and no bolt.
export type Look = {
	hot: Color,
	glow: Color,
	muzzle: Effect?,
	bolt: Bolt?,
	hits: { [string]: Effect },
	strength: number,
}

-- What burns, from its hottest to its coldest. Everything else looks the same for every gun.
type Tone = { hot: Color, fire: Color, spark: Color, ember: Color, cold: Color, lamp: Color }
local FIRE: Tone = {
	hot = { 255, 200, 130 },
	fire = { 255, 138, 52 },
	spark = { 255, 165, 80 },
	ember = { 255, 100, 28 },
	cold = { 120, 20, 5 },
	lamp = { 255, 160, 80 },
}
-- The sun makes these about twice as light as they are here.
local SOOT, SMOKE, DUST = { 56, 50, 45 }, { 78, 72, 66 }, { 120, 104, 86 }
local METAL, DIRT = { 46, 44, 44 }, { 62, 45, 33 }
-- The ring of dust is no particle, so the sun doesn't change it.
local RING_DUST = { 214, 190, 162 }

-- A shot flies this fast, in studs a second, but it never takes longer than `LONGEST` seconds, because the server has
-- already dealt its damage.
local SPEED, LONGEST = 3000, 0.1
ShotFx.LONGEST = LONGEST

-- How much bigger the effects of a gun get with each grade, as a share of the ones of Junk-Grade.
local PER_GRADE = 0.04

-- The layers. Each of these is one of the eight, and most effects have the same ones in other amounts.
local function burst(
	picture: Vfx.OwnPuff,
	color: Color,
	lasts: number,
	from: number,
	to: number,
	isLight: boolean?
): Layer
	return {
		layer = 1,
		kind = "Puffs",
		puff = picture,
		at = 0,
		lasts = lasts,
		color = color,
		from = from,
		to = to,
		count = 1,
		speed = 0,
		light = isLight,
	}
end
-- The white burst at the end of a barrel, in front of it.
local function star(tone: Tone, lasts: number, from: number, to: number): Layer
	local layer = burst("Star", tone.hot, lasts, from, to, true)
	layer.ahead = to * 0.25
	return layer
end
-- The fire and the smoke of a blast on a surface sit on it like a ball. Roblox fades what is close in front of a surface.
local function resting(layer: Layer): Layer
	layer.ahead = layer.to * 0.15
	return layer
end
local function flames(tone: Tone, lasts: number, from: number, to: number): Layer
	return {
		layer = 2,
		kind = "Puffs",
		puff = "Blaze",
		at = 0,
		lasts = lasts,
		color = tone.fire,
		from = from,
		to = to,
		count = 1,
		speed = 0,
		light = true,
	}
end
local function billow(lasts: number, from: number, to: number): Layer
	return {
		layer = 3,
		kind = "Puffs",
		puff = "Billow",
		at = 0,
		lasts = lasts,
		color = SOOT,
		from = from,
		to = to,
		count = 1,
		speed = 0,
		light = true,
	}
end
-- The flame starts at the tip of the barrel, also when it is at its biggest. Its picture is empty below 0.24 of its height.
local function jet(tone: Tone, lasts: number, from: number, to: number, count: number, spread: number): Layer
	return {
		layer = 2,
		kind = "Puffs",
		puff = "Jet",
		at = 0,
		lasts = lasts,
		color = tone.fire,
		from = from,
		to = to,
		count = count,
		speed = 0.1,
		spread = spread,
		ahead = to * 0.26,
		light = true,
	}
end
local function haze(
	layer: number,
	at: number,
	lasts: number,
	from: number,
	to: number,
	count: number,
	speed: number,
	spread: number,
	clear: number
): Layer
	return {
		layer = layer,
		kind = "Puffs",
		puff = "Haze",
		at = at,
		lasts = lasts,
		color = if layer == 3 then SOOT elseif layer == 5 then DUST else SMOKE,
		from = from,
		to = to,
		count = count,
		speed = speed,
		spread = spread,
		fall = if layer == 7 then -6 else 0,
		drag = if layer == 7 then 1 else 5,
		clear = clear,
	}
end
local function needles(tone: Tone, lasts: number, size: number, count: number, speed: number, spread: number): Layer
	return {
		layer = 4,
		kind = "Puffs",
		puff = "Needle",
		at = 0,
		lasts = lasts,
		color = tone.spark,
		from = size,
		to = size * 0.4,
		count = count,
		speed = speed,
		spread = spread,
		fall = 70,
		drag = 5,
	}
end
local function dent(tone: Tone, lasts: number, size: number): Layer
	return {
		layer = 5,
		kind = "Puffs",
		puff = "Molten",
		at = 0,
		lasts = lasts,
		color = tone.fire,
		cools = tone.cold,
		from = size,
		to = size * 0.8,
		count = 1,
		speed = 0.01,
	}
end
local function dust(lasts: number, from: number, to: number): Layer
	return {
		layer = 5,
		kind = "Ring",
		soft = true,
		at = 0,
		lasts = lasts,
		color = RING_DUST,
		from = from,
		to = to,
		light = true,
	}
end
-- Dust that the blast pushes out along the ground.
local function skirt(lasts: number, from: number, to: number, count: number, speed: number): Layer
	return {
		layer = 5,
		kind = "Puffs",
		puff = "Haze",
		ground = true,
		at = 0,
		lasts = lasts,
		color = DUST,
		from = from,
		to = to,
		count = count,
		speed = speed,
		spread = 88,
		drag = 4,
		clear = 0.1,
	}
end
local function chunks(color: Color, lasts: number, size: number, count: number, speed: number, spread: number): Layer
	return {
		layer = 6,
		kind = "Puffs",
		puff = "Shard",
		at = 0,
		lasts = lasts,
		color = color,
		from = size,
		to = size * 0.7,
		count = count,
		speed = speed,
		spread = spread,
		fall = 190,
		drag = 0.6,
		clear = 0,
	}
end
local function embers(tone: Tone, lasts: number, size: number, count: number, speed: number, spread: number): Layer
	return {
		layer = 6,
		kind = "Puffs",
		puff = "Ember",
		at = 0,
		lasts = lasts,
		color = tone.ember,
		from = size,
		to = size * 0.3,
		count = count,
		speed = speed,
		spread = spread,
		fall = 120,
		drag = 1.2,
	}
end
local function lamp(tone: Tone, lasts: number, bright: number, reach: number): Layer
	return { layer = 8, kind = "Light", at = 0, lasts = lasts, color = tone.lamp, from = bright, to = reach }
end

local NOTHING_TOUCHED = "The end of a barrel touches nothing."
local TOO_MANY = "Many of these show every second, and each light costs time to draw."

-- Muzzles. Each one points the way the shot flies.
local muzzles: { [string]: (tone: Tone) -> Effect } = {
	-- One hard blow: jets out of the front and the sides of its brake.
	Cannon = function(tone)
		return {
			layers = {
				star(tone, 0.09, 15, 19),
				-- As long as its sound is at its loudest.
				burst("Glow", tone.fire, 0.3, 30, 22),
				jet(tone, 0.15, 30, 38, 1, 0),
				haze(3, 0.03, 0.8, 13, 22, 2, 60, 14, 0.5),
				needles(tone, 0.2, 9, 9, 260, 13),
				embers(tone, 0.6, 0.9, 9, 110, 26),
				haze(7, 0.1, 1.6, 10, 22, 2, 10, 50, 0.55),
				lamp(tone, 0.3, 6, 50),
			},
			skipped = { [5] = NOTHING_TOUCHED },
		}
	end,
	-- A short, thin flame for every bullet.
	MachineGun = function(tone)
		return {
			often = true,
			layers = {
				star(tone, 0.05, 6, 8),
				jet(tone, 0.07, 12, 16, 1, 3),
				haze(3, 0.01, 0.4, 3, 7, 1, 40, 10, 0.7),
				needles(tone, 0.12, 5, 2, 220, 9),
				haze(7, 0.06, 0.8, 4, 9, 1, 6, 40, 0.75),
			},
			skipped = {
				[5] = NOTHING_TOUCHED,
				[6] = "Bullets come too fast to see any embers between them.",
				[8] = TOO_MANY,
			},
		}
	end,
	-- A wide fan of fire, one for all its pellets.
	Scattergun = function(tone)
		return {
			layers = {
				star(tone, 0.08, 18, 24),
				burst("Glow", tone.fire, 0.1, 30, 22),
				jet(tone, 0.13, 24, 32, 3, 17),
				haze(3, 0.03, 0.8, 12, 24, 3, 80, 26, 0.5),
				needles(tone, 0.22, 7, 18, 300, 20),
				embers(tone, 0.5, 0.8, 12, 140, 30),
				haze(7, 0.1, 1.5, 10, 22, 2, 10, 50, 0.6),
				lamp(tone, 0.1, 6, 50),
			},
			skipped = { [5] = NOTHING_TOUCHED },
		}
	end,
	-- A thump: more smoke than fire, and a ring of gas.
	Launcher = function(tone)
		return {
			layers = {
				star(tone, 0.07, 12, 15),
				jet(tone, 0.11, 18, 24, 1, 0),
				haze(3, 0.02, 1, 12, 26, 3, 70, 20, 0.4),
				needles(tone, 0.16, 6, 5, 180, 16),
				dust(0.3, 6, 26),
				haze(7, 0.08, 1.8, 14, 28, 2, 8, 60, 0.5),
				lamp(tone, 0.1, 5, 40),
			},
			skipped = { [6] = "It coughs a shell out, so nothing breaks." },
		}
	end,
	Flak = function(tone)
		return {
			layers = {
				star(tone, 0.07, 11, 14),
				jet(tone, 0.1, 22, 28, 1, 2),
				haze(3, 0.02, 0.6, 9, 16, 1, 60, 12, 0.55),
				needles(tone, 0.16, 7, 5, 260, 10),
				haze(7, 0.08, 1.1, 8, 16, 1, 8, 50, 0.65),
				lamp(tone, 0.08, 4, 36),
			},
			skipped = {
				[5] = NOTHING_TOUCHED,
				[6] = "It fires almost twice a second, and the barrel keeps its embers.",
			},
		}
	end,
	-- The motor lights: a flame, and white smoke that rolls off to the sides.
	Missile = function(tone)
		return {
			layers = {
				star(tone, 0.1, 10, 14),
				jet(tone, 0.16, 16, 20, 1, 0),
				haze(3, 0, 1.1, 10, 24, 4, 46, 70, 0.4),
				needles(tone, 0.2, 6, 6, 160, 40),
				embers(tone, 0.7, 0.8, 8, 70, 60),
				haze(7, 0.1, 2.2, 14, 32, 3, 9, 70, 0.45),
				lamp(tone, 0.2, 5, 40),
			},
			skipped = { [5] = NOTHING_TOUCHED },
		}
	end,
	-- Current that jumps off the ends of the rails, without any flames: its shot is energy, not an explosion.
	Railgun = function(tone)
		return {
			layers = {
				star(tone, 0.1, 18, 24),
				burst("Glow", tone.fire, 0.16, 40, 28),
				{
					layer = 2,
					kind = "Puffs",
					puff = "Arc",
					at = 0,
					lasts = 0.35,
					color = tone.fire,
					from = 12,
					to = 22,
					count = 5,
					speed = 30,
					spread = 40,
					light = true,
				},
				haze(3, 0.03, 0.8, 9, 20, 2, 40, 40, 0.6),
				needles(tone, 0.26, 10, 16, 300, 24),
				{ layer = 5, kind = "Ring", at = 0, lasts = 0.35, color = tone.hot, from = 4, to = 30 },
				embers(tone, 0.8, 0.9, 14, 90, 50),
				haze(7, 0.12, 1.4, 8, 18, 2, 6, 30, 0.65),
				lamp(tone, 0.25, 8, 50),
			},
			skipped = {},
		}
	end,
	-- A small pop for the small guns that never stop: seekers and drones.
	Small = function(tone)
		return {
			often = true,
			layers = {
				star(tone, 0.05, 5, 7),
				jet(tone, 0.06, 8, 10, 1, 4),
				haze(3, 0.01, 0.35, 2.5, 6, 1, 26, 14, 0.7),
				haze(7, 0.06, 0.6, 3, 7, 1, 5, 40, 0.75),
			},
			skipped = {
				[4] = "The streak of the shot already shows where it goes.",
				[5] = NOTHING_TOUCHED,
				[6] = "Too small to leave any.",
				[8] = TOO_MANY,
			},
		}
	end,
}

-- Hits. Each one points away from the surface.
local hits: { [string]: (tone: Tone) -> Effect } = {
	-- A small shot on metal or ground. Many land every second.
	Hit = function(tone)
		return {
			often = true,
			layers = {
				burst("Heart", tone.hot, 0.07, 12, 16, true),
				{
					layer = 2,
					kind = "Puffs",
					puff = "Glow",
					at = 0,
					lasts = 0.12,
					color = tone.fire,
					from = 16,
					to = 12,
					count = 1,
					speed = 0,
				},
				haze(3, 0, 0.5, 3, 8, 1, 14, 40, 0.5),
				needles(tone, 0.26, 8, 9, 230, 58),
				dent(tone, 0.6, 3.5),
				embers(tone, 0.6, 0.9, 4, 90, 60),
				haze(7, 0.08, 0.9, 5, 11, 1, 10, 50, 0.6),
			},
			skipped = { [8] = TOO_MANY },
		}
	end,
	-- One slow, hard shot: the cannon.
	Slug = function(tone)
		return {
			layers = {
				burst("Heart", tone.hot, 0.1, 30, 40, true),
				burst("Flare", tone.hot, 0.13, 60, 40),
				resting(flames(tone, 1.1, 30, 40)),
				resting(billow(1.1, 30, 40)),
				needles(tone, 0.34, 16, 30, 340, 58),
				dent(tone, 1.7, 11),
				dust(0.4, 10, 48),
				chunks(METAL, 1.2, 3, 12, 120, 62),
				embers(tone, 1.4, 2.2, 26, 190, 75),
				haze(7, 0.2, 2.4, 20, 38, 3, 9, 40, 0.4),
				lamp(tone, 0.25, 8, 60),
			},
			skipped = {},
		}
	end,
	-- Current, not fire: it bites into the metal, crawls over it and leaves it glowing.
	Rail = function(tone)
		return {
			layers = {
				burst("Heart", tone.hot, 0.1, 34, 46, true),
				burst("Flare", tone.hot, 0.1, 64, 40),
				{
					layer = 2,
					kind = "Puffs",
					puff = "Arc",
					at = 0,
					lasts = 0.45,
					color = tone.fire,
					from = 20,
					to = 34,
					count = 6,
					speed = 12,
					spread = 80,
					light = true,
				},
				haze(3, 0.02, 0.9, 12, 26, 2, 26, 50, 0.45),
				needles(tone, 0.36, 18, 34, 360, 60),
				dent(tone, 2.4, 14),
				dust(0.35, 8, 56),
				chunks(METAL, 1.2, 3, 10, 130, 60),
				embers(tone, 1.5, 2, 24, 180, 78),
				haze(7, 0.2, 2.4, 14, 30, 2, 8, 40, 0.5),
				lamp(tone, 0.3, 9, 60),
			},
			skipped = {},
		}
	end,
	-- Metal on metal, without any fire: a fist that lands.
	Punch = function(tone)
		return {
			layers = {
				burst("Heart", tone.hot, 0.08, 20, 28, true),
				{
					layer = 2,
					kind = "Puffs",
					puff = "Glow",
					at = 0,
					lasts = 0.14,
					color = tone.fire,
					from = 34,
					to = 26,
					count = 1,
					speed = 0,
					light = true,
				},
				haze(3, 0, 0.7, 12, 26, 3, 50, 75, 0.45),
				needles(tone, 0.34, 14, 34, 300, 75),
				dust(0.35, 12, 54),
				chunks(METAL, 1.3, 3.4, 16, 130, 70),
				embers(tone, 1.2, 1.6, 16, 150, 75),
				haze(7, 0.1, 1.5, 12, 26, 2, 8, 60, 0.55),
				lamp(tone, 0.14, 5, 45),
			},
			skipped = {},
		}
	end,
	-- A shell or a missile that bursts on the ground, a wall or a mech. At scale 1 it reaches 50 studs, and its ring ends
	-- exactly where its damage does.
	Burst = function(tone)
		return {
			layers = {
				burst("Heart", tone.hot, 0.11, 50, 72, true),
				burst("Flare", tone.hot, 0.16, 120, 80),
				resting(flames(tone, 1.6, 66, 92)),
				resting(billow(1.6, 66, 92)),
				needles(tone, 0.4, 20, 28, 380, 70),
				dust(0.5, 20, 100),
				skirt(1.8, 24, 52, 9, 130),
				{
					layer = 6,
					kind = "Puffs",
					puff = "Haze",
					ground = true,
					at = 0,
					lasts = 1.7,
					color = DIRT,
					from = 16,
					to = 46,
					count = 7,
					speed = 210,
					spread = 17,
					fall = 60,
					drag = 2.2,
					clear = 0,
				},
				chunks(DIRT, 1.7, 5.5, 26, 230, 32),
				embers(tone, 1.8, 2.8, 26, 230, 65),
				haze(7, 0.3, 3.4, 40, 74, 3, 12, 30, 0.4),
				lamp(tone, 0.35, 10, 60),
			},
			skipped = {},
		}
	end,
	-- Flak that goes off in the air: a short flash, and a black cloud that hangs. At scale 1 it reaches 60 studs.
	AirBurst = function(tone)
		return {
			layers = {
				burst("Heart", tone.hot, 0.08, 34, 46, true),
				flames(tone, 0.8, 40, 54),
				{
					layer = 3,
					kind = "Puffs",
					puff = "Billow",
					at = 0,
					lasts = 2.6,
					color = { 56, 51, 48 },
					from = 46,
					to = 72,
					count = 1,
					speed = 0,
					clear = 0.05,
					light = true,
				},
				needles(tone, 0.3, 14, 26, 340, 180),
				chunks(METAL, 1.3, 2.6, 14, 170, 180),
				haze(7, 0.2, 3.6, 34, 62, 3, 8, 180, 0.35),
				lamp(tone, 0.15, 6, 60),
			},
			skipped = { [5] = "Nothing is near enough to touch in the air." },
		}
	end,
	-- A missile: more fire than a cannon, and its fuel burns on in a cloud.
	Missile = function(tone)
		return {
			layers = {
				burst("Heart", tone.hot, 0.1, 38, 54, true),
				burst("Flare", tone.hot, 0.13, 80, 54),
				resting(flames(tone, 1.4, 46, 64)),
				resting(billow(1.4, 46, 64)),
				needles(tone, 0.36, 17, 26, 340, 66),
				dent(tone, 1.8, 14),
				dust(0.45, 14, 66),
				chunks(METAL, 1.3, 3.4, 12, 140, 62),
				embers(tone, 1.6, 2.4, 26, 200, 75),
				haze(7, 0.25, 2.8, 28, 54, 3, 10, 40, 0.4),
				lamp(tone, 0.3, 9, 60),
			},
			skipped = {},
		}
	end,
	-- A mech of 100 studs that explodes: one blast in its middle, three more next to it, and a column of smoke. Its dust
	-- always ends 130 studs out.
	Wreck = function(tone)
		return {
			layers = {
				burst("Heart", tone.hot, 0.16, 90, 130, true),
				burst("Flare", tone.hot, 0.2, 200, 130),
				flames(tone, 1.9, 110, 150),
				{
					layer = 2,
					kind = "Puffs",
					puff = "Blaze",
					at = 0.12,
					lasts = 1.5,
					color = tone.fire,
					from = 50,
					to = 84,
					count = 3,
					speed = 150,
					spread = 180,
					drag = 3,
				},
				billow(1.9, 110, 150),
				needles(tone, 0.5, 28, 34, 420, 180),
				{
					layer = 5,
					kind = "Ring",
					soft = true,
					fixed = true,
					at = 0,
					lasts = 0.7,
					color = RING_DUST,
					from = 30,
					to = 260,
					light = true,
				},
				skirt(2.4, 34, 80, 10, 190),
				chunks(METAL, 2.2, 7, 26, 240, 75),
				embers(tone, 2.4, 3.6, 28, 260, 80),
				{
					layer = 7,
					kind = "Puffs",
					puff = "Haze",
					at = 0.4,
					lasts = 6,
					color = SOOT,
					from = 60,
					to = 140,
					count = 8,
					speed = 22,
					spread = 30,
					fall = -8,
					drag = 0.5,
					clear = 0.25,
				},
				lamp(tone, 0.6, 12, 60),
			},
			skipped = {},
		}
	end,
	-- Two parts that scrape or ram each other. A kick with a plain foot is scale 1.
	Grind = function(tone)
		return {
			layers = {
				burst("Heart", tone.hot, 0.07, 14, 18, true),
				{
					layer = 2,
					kind = "Puffs",
					puff = "Glow",
					at = 0,
					lasts = 0.16,
					color = tone.fire,
					from = 22,
					to = 16,
					count = 1,
					speed = 0,
					light = true,
				},
				haze(3, 0, 0.6, 7, 16, 2, 24, 70, 0.55),
				needles(tone, 0.4, 11, 36, 260, 70),
				dust(0.3, 8, 32),
				embers(tone, 1.1, 1.4, 22, 140, 70),
				haze(7, 0.08, 1.2, 8, 18, 1, 8, 50, 0.6),
				lamp(tone, 0.12, 4, 36),
			},
			skipped = {},
		}
	end,
}

-- What a gun shoots shows in its effects too (`ShotKind`). Everything above is a bullet or a shell that burns. The other
-- two are the same effects with other layers in the place of the fire, so a gun keeps the size and the pace of its type.
-- Energy is lightning: arcs that jump and crawl, with no flames and almost no smoke.
local function electric(tone: Tone, layer: Layer): { Layer }
	local size, puff = layer.to, layer.puff
	if puff == "Jet" or puff == "Blaze" then
		local isJet = puff == "Jet"
		local lasts = if isJet then math.max(layer.lasts * 1.6, 0.12) else 0.5
		local glow = burst("Glow", tone.fire, lasts * 0.6, size * 1.1, size * 0.8, true)
		glow.layer, glow.at, glow.ahead = 2, layer.at, if isJet then size * 0.2 else nil
		local arcs = table.clone(layer)
		arcs.puff, arcs.lasts, arcs.color = "Arc", lasts, tone.fire
		arcs.from, arcs.to = size * 0.35, size * 0.6
		arcs.count = if isJet then 3 else 7
		arcs.speed, arcs.spread, arcs.drag = size * 0.9, if isJet then 25 else 80, 3
		arcs.ahead = size * 0.15
		local white = table.clone(arcs)
		white.color, white.lasts, white.count = tone.hot, lasts * 0.6, math.ceil((arcs.count :: number) / 2)
		return { glow, arcs, white }
	elseif puff == "Glow" and layer.layer == 2 then
		-- A small hit has no flames to begin with.
		local arcs = table.clone(layer)
		arcs.puff, arcs.lasts, arcs.from, arcs.to = "Arc", 0.22, size * 0.6, size
		arcs.count, arcs.speed, arcs.spread = 3, size, 80
		return { layer, arcs }
	elseif puff == "Billow" then
		return { haze(3, 0.05, 0.9, size * 0.3, size * 0.6, 2, size * 0.4, 60, 0.55) }
	elseif puff == "Haze" and layer.layer ~= 5 then
		local thin = table.clone(layer)
		thin.clear = 0.75 + (layer.clear or 0) / 4
		return { thin }
	end
	return { layer }
end
-- Plasma is burning gas: a glowing ball that hangs for a moment, wisps that swirl off it and cool in its own color, and
-- drops instead of splinters. No black smoke.
local function molten(tone: Tone, layer: Layer): { Layer }
	local size, puff = layer.to, layer.puff
	if puff == "Jet" or puff == "Blaze" then
		local isJet = puff == "Jet"
		local lasts = if isJet then layer.lasts * 2.2 else layer.lasts * 0.6
		local glow = burst("Glow", tone.fire, lasts * 1.2, size * 1.1, size * 1.4, true)
		glow.layer, glow.at, glow.ahead = 2, layer.at, size * 0.2
		local orb = burst("Orb", tone.hot, lasts, size * 0.62, size * 0.4, true)
		orb.at, orb.ahead = layer.at, size * 0.2
		local gas = table.clone(layer)
		gas.puff, gas.lasts, gas.cools, gas.clear = "Gas", lasts * 1.6, tone.ember, 0.35
		gas.from, gas.to, gas.ahead = size * 0.3, size * 0.75, size * 0.15
		gas.count = if isJet then 3 else 6
		gas.speed, gas.spread, gas.drag = size * (if isJet then 0.9 else 1.2), if isJet then 20 else 85, 5
		if isJet then
			return { glow, orb, gas, layer }
		end
		local core = table.clone(layer)
		core.from, core.to, core.lasts = layer.from * 0.7, size * 0.7, layer.lasts * 0.6
		return { glow, orb, gas, core }
	elseif puff == "Glow" and layer.layer == 2 then
		-- A small hit has no flames to begin with.
		local orb = burst("Orb", tone.hot, layer.lasts * 1.8, size * 0.8, size * 0.5)
		local gas = table.clone(layer)
		gas.puff, gas.lasts, gas.cools, gas.clear = "Gas", 0.4, tone.ember, 0.3
		gas.from, gas.to = size * 0.4, size * 0.9
		gas.count, gas.speed, gas.spread, gas.drag = 2, size, 80, 5
		return { layer, orb, gas }
	elseif puff == "Billow" then
		return {}
	elseif puff == "Haze" and layer.layer ~= 5 and layer.layer ~= 6 then
		local thin = table.clone(layer)
		thin.color, thin.clear = tone.cold, 0.5 + (layer.clear or 0) / 2
		return { thin }
	elseif puff == "Shard" then
		local drops = table.clone(layer)
		drops.puff, drops.color, drops.cools = "Ember", tone.hot, tone.ember
		drops.from, drops.to = layer.from * 1.3, layer.from * 0.7
		return { drops }
	end
	return { layer }
end
local TURNS: { [string]: (tone: Tone, layer: Layer) -> { Layer } } = { Energy = electric, Plasma = molten }

-- `ShotFx.hit` says which of these a shot leaves.
local hitsOf: { [string]: { string } } = {
	Cannon = { "Slug" },
	MachineGun = { "Hit" },
	Scattergun = { "Hit" },
	Seeker = { "Hit" },
	Drone = { "Hit" },
	Railgun = { "Rail" },
	Missile = { "Missile" },
	Fist = { "Punch" },
	Launcher = { "Burst", "AirBurst" },
	Mortar = { "Burst", "AirBurst" },
	Flak = { "Hit", "AirBurst" },
}
-- The kinds of weapon that share the muzzle of another.
local MUZZLES: { [string]: string } = { Mortar = "Launcher", Seeker = "Small", Drone = "Small" }
-- A railgun has a beam, and what lobs or flies has a body of its own.
local bolts: { [string]: Bolt } = {
	Cannon = { wide = 2.6, long = 70, bright = 7, smoke = 0.55 },
	MachineGun = { wide = 0.9, long = 46, bright = 6 },
	Scattergun = { wide = 0.7, long = 28, bright = 6 },
	Launcher = { wide = 3, long = 26, bright = 5, smoke = 0.8 },
	Flak = { wide = 1.5, long = 60, bright = 7, smoke = 0.35 },
	Seeker = { wide = 0.9, long = 24, bright = 6, smoke = 0.3 },
	Drone = { wide = 0.7, long = 40, bright = 6 },
}
ShotFx.bolts = bolts

local function toned(color: Color): Tone
	local function tint(from: Color): Color
		return EffectColor.tint(from, color)
	end
	return {
		hot = tint(FIRE.hot),
		fire = tint(FIRE.fire),
		spark = tint(FIRE.spark),
		ember = tint(FIRE.ember),
		cold = tint(FIRE.cold),
		lamp = tint(FIRE.lamp),
	}
end

-- Every effect in every color, made when it is first needed and then played again and again. `color` is missing for fire.
local effects: { [string]: Effect } = {}
local function effect(
	makers: { [string]: (tone: Tone) -> Effect },
	name: string,
	color: Color?,
	shoots: ShotKind.Kind?
): Effect
	local key =
		`{if makers == muzzles then "Muzzle" else ""}{name} {if color then table.concat(color, ",") else "fire"} {shoots}`
	local known = effects[key]
	if known then
		return known
	end
	local tone = if color then toned(color) else FIRE
	local made = makers[name](tone)
	-- A railgun is made of current already.
	local turn = if name ~= "Railgun" and name ~= "Rail" then TURNS[shoots or "Bullet"] else nil
	if turn then
		local layers: { Layer } = {}
		for _, layer in made.layers do
			table.move(turn(tone, layer), 1, 9, #layers + 1, layers)
		end
		made.layers = layers
	end
	made.kept = true
	for _, layer in made.layers do
		-- The flames at a barrel move with the gun, and a dent with the part that has it.
		layer.sticks = (makers == muzzles and layer.kind == "Puffs" and layer.layer <= 2) or layer.puff == "Molten"
	end
	effects[key] = made
	return made
end

-- Everything in plain fire, also what no gun shot: parts that ram each other and mechs that explode.
ShotFx.muzzles, ShotFx.hits = {} :: { [string]: Effect }, {} :: { [string]: Effect }
for name in muzzles do
	ShotFx.muzzles[name] = effect(muzzles, name, nil)
end
for name in hits do
	ShotFx.hits[name] = effect(hits, name, nil)
end

local looks: { [string]: Look } = {}

-- What the shots of a gun look like, or nothing for a part that isn't one. `paint` is the palette color of its effects.
-- Without one, grades 1 to 6 burn like any fire and the higher ones have the color of their set. A railgun has the color
-- of its current.
function ShotFx.of(id: string, paint: unknown): Look?
	local part, kind = Parts.list[id], Parts.jobs[id]
	local gun = part and part.gun
	if not gun or not hitsOf[kind] then
		return nil
	end
	local key = `{id} {paint}`
	local known = looks[key]
	if known then
		return known
	end
	local set, current = Sets.of[id], RailFx.of(id, paint)
	local color = if current then current.color else EffectColor.of(paint) or (if set then set.color else nil)
	local tone = if color then toned(color) else FIRE
	local muzzle, shoots = MUZZLES[kind] or kind, ShotKind.of(id)
	local made: { [string]: Effect } = {}
	for _, name in hitsOf[kind] do
		made[name] = effect(hits, name, color, shoots)
	end
	local look: Look = {
		hot = tone.hot,
		glow = tone.fire,
		muzzle = if muzzles[muzzle] then effect(muzzles, muzzle, color, shoots) else nil,
		bolt = bolts[kind],
		hits = made,
		strength = 1 + PER_GRADE * (part.grade - 1),
	}
	looks[key] = look
	return look
end

-- The smoke that a missile or a shell of this thickness leaves behind, and the flame of a missile's motor. Both are
-- streams and point backward, so they have no count.
function ShotFx.trail(thick: number): Layer
	return {
		layer = 7,
		kind = "Puffs",
		puff = "Haze",
		at = 0,
		lasts = 1.3,
		color = SMOKE,
		from = thick * 2,
		to = thick * 6,
		speed = 24,
		spread = 12,
		drag = 4,
		clear = 0.35,
	}
end
function ShotFx.motor(thick: number, color: Color): Layer
	return {
		layer = 2,
		kind = "Puffs",
		puff = "Jet",
		at = 0,
		lasts = 0.12,
		color = color,
		from = thick * 5,
		to = thick * 6,
		speed = 0.1,
		sticks = true,
	}
end

-- Which effect a gun's shot leaves where it ends, and at what scale. `inAir` is for a shot that ended on nothing, and
-- `bursts` for a flak shell that went off. Nothing for a shot that shows no hit: a repair beam, which has its own, and
-- a shot that ended in the sky.
function ShotFx.hit(id: string, inAir: boolean, bursts: boolean?): (string?, number)
	local look, part = ShotFx.of(id, nil), Parts.list[id]
	local gun = part and part.gun
	if not look or not gun then
		return nil, 1
	elseif gun.flak and bursts then
		-- Next to a mech in the air, also when it hits that mech.
		return "AirBurst", gun.flak / 60
	elseif gun.splash then
		return if inAir then "AirBurst" else "Burst", gun.splash / (if inAir then 60 else 50)
	elseif inAir then
		return nil, 1
	end
	-- Flak that didn't go off is only a weak hit.
	return hitsOf[Parts.jobs[id]][1], if gun.flak then 1 else look.strength
end

-- How big the sparks are where two parts hit each other. A kick with a plain foot is 1.
function ShotFx.clash(damage: number): number
	return math.clamp(math.sqrt(damage / 80), 0.6, 2)
end

-- Where the head and the end of the tail of a shot are, in studs from the gun, `age` seconds after it was fired at
-- something `distance` studs away. It is over once its tail gets there.
function ShotFx.fly(bolt: Bolt, distance: number, age: number): (number, number)
	local speed = math.max(SPEED, (distance - bolt.long) / LONGEST)
	return math.min(distance, bolt.long + speed * age), math.min(distance, speed * age)
end

-- Seconds until the head of a gun's shot gets there, which is when its hit shows.
function ShotFx.flight(id: string, distance: number): number
	local bolt = bolts[Parts.jobs[id]]
	return if bolt then math.clamp((distance - bolt.long) / SPEED, 0, LONGEST) else 0
end

return ShotFx
