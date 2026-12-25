--!strict
-- What every one-shot effect is made of, without any Roblox objects. Each effect has up to eight layers, in the order
-- of AGENTS.md: core, body, dark copy, motion, contact, debris, tail and light. `src/client/Bursts.luau` plays them. The
-- effects here are those of abilities, shields and repairs. What burns or bursts is in `ShotFx.luau`.
-- Sizes are in studs and times in seconds, for an effect played at scale 1. The colors and numbers are Claude's
-- choices, for Danny's agent to judge and change.
local Vfx = {}

-- "Ball" is a glowing ball that grows or shrinks. "Puffs" is one burst of particles. "Ring" is a circle that spreads
-- over the surface. "Line" runs to a second place. "Light" shines on what is nearby.
export type Kind = "Ball" | "Puffs" | "Ring" | "Line" | "Light"
export type Puff = "Smoke" | "Fire" | "Spark" | OwnPuff
export type OwnPuff =
	"Blaze"
	| "Billow"
	| "Haze"
	| "Jet"
	| "Star"
	| "Heart"
	| "Flare"
	| "Glow"
	| "Needle"
	| "Ember"
	| "Shard"
	| "Molten"
	| "Arc"
-- How a picture of ours is drawn. All of them are white, so a layer gives them their color, and `bright` makes the hot
-- middle of a flame white while its thin edges keep the color. `glow` is from 0, solid, to 1, only light.
-- `sheets` are the names in `Shared.FxImages`, one of which is picked for each effect. Each has `grid` times `grid` frames,
-- which play once, or of which each puff shows one if they are `still`.
export type Picture = {
	sheets: { string },
	grid: number,
	still: boolean?,
	glow: number,
	bright: number,
	-- Lies flat on the surface, or always stands upright.
	flat: boolean?,
	level: boolean?,
	-- The fire and the smoke of one blast come from the same simulation, so they turn the same way.
	whole: boolean?,
	streak: boolean?,
	-- How fast it turns, in degrees a second.
	spin: number?,
	-- The share of its life after which it fades.
	fades: number,
	-- What is drawn over what.
	order: number,
}
export type Layer = {
	-- Which of the eight layers it is.
	layer: number,
	kind: Kind,
	-- When it starts, and how long it stays.
	at: number,
	lasts: number,
	-- Red, green and blue, each up to 255.
	color: { number },
	-- How wide it starts and ends. For puffs, the size of one. For a light, how bright and how far.
	from: number,
	to: number,
	-- For a ring: it stays this size whatever scale the effect plays at.
	fixed: boolean?,
	-- All that is left of the effect on phones, far away, and for players who asked for less motion.
	light: boolean?,
	-- For a line: the color of the glow that stays around it. Without one it glows in its own color.
	halo: { number }?,
	-- For a ball: "Neon" glows, "ForceField" is a see-through shell, "Smoke" is dull.
	look: ("Neon" | "ForceField" | "Smoke")?,
	-- For puffs: how many, what they are, how fast they leave and how wide they fan out, in degrees from the way the
	-- effect points. `fall` pulls them down, `drag` slows them, `glow` is from 0 to 1, and `streak` stretches each one
	-- along its flight. The first three puffs are Roblox's own pictures. `Vfx.pictures` says how the others look.
	count: number?,
	puff: Puff?,
	speed: number?,
	spread: number?,
	fall: number?,
	drag: number?,
	glow: number?,
	-- How see-through the puffs start, from 0 to 1. A puff with a picture of ours starts solid without it.
	clear: number?,
	streak: boolean?,
	-- For puffs with a picture of ours: the color they cool down to, and how far ahead of the effect they start.
	cools: { number }?,
	ahead: number?,
	-- Moves along with the block that was hit or that fired.
	sticks: boolean?,
	-- Shows on the ground below the effect, and only if the ground is within its blast.
	ground: boolean?,
	-- For rings: a wave of dust instead of a clear line.
	soft: boolean?,
}
-- `skipped` says why a layer is left out, by its number. An effect that plays `often`, many times a second, is the first
-- to go when too much shows at once. The emitters of a `kept` one are used again and again, so there may only be a few of
-- these.
export type Effect = { layers: { Layer }, skipped: { [number]: string }, often: boolean?, kept: boolean? }

Vfx.LAYERS = { "core", "body", "dark copy", "motion", "contact", "debris", "tail", "light" }
-- The most particles one effect may throw, in full and on a phone.
Vfx.MOST_PUFFS, Vfx.MOST_LIGHT_PUFFS = 120, 24

Vfx.pictures = {
	-- A blast: its flames, and its smoke from the same simulation.
	Blaze = { sheets = { "Blaze1", "Blaze2" }, grid = 4, glow = 0.15, bright = 4, whole = true, fades = 0.7, order = 0 },
	Billow = {
		sheets = { "Billow1", "Billow2" },
		grid = 4,
		glow = 0,
		bright = 1,
		whole = true,
		fades = 0.7,
		order = -3,
	},
	-- Thin smoke with soft edges.
	Haze = { sheets = { "Haze" }, grid = 4, glow = 0, bright = 1, spin = 25, fades = 0.4, order = -4 },
	-- Torn flames out of a barrel, seen from the side and from the front.
	Jet = { sheets = { "Jet1", "Jet2" }, grid = 2, glow = 0.1, bright = 4.5, streak = true, fades = 0.6, order = 1 },
	Star = { sheets = { "Star" }, grid = 2, glow = 0.4, bright = 9, fades = 0.6, order = 2 },
	-- The first moment of a hit, and the flat streak of light through it.
	Heart = { sheets = { "Heart" }, grid = 1, glow = 0.4, bright = 10, fades = 0.5, order = 3 },
	Flare = { sheets = { "Flare" }, grid = 1, glow = 0.4, bright = 5, level = true, fades = 0.3, order = 3 },
	Glow = { sheets = { "Glow" }, grid = 1, glow = 0.35, bright = 1.2, fades = 0.2, order = -1 },
	Needle = { sheets = { "Needle" }, grid = 1, glow = 0.3, bright = 7, streak = true, fades = 0.5, order = 1 },
	Ember = { sheets = { "Ember" }, grid = 1, glow = 0.3, bright = 7, fades = 0.6, order = 2 },
	Shard = { sheets = { "Shard" }, grid = 4, still = true, glow = 0, bright = 1, spin = 500, fades = 0.8, order = 2 },
	Molten = { sheets = { "Molten" }, grid = 1, glow = 0.3, bright = 7, flat = true, fades = 0.4, order = -5 },
	Arc = { sheets = { "Arc" }, grid = 4, still = true, glow = 0.3, bright = 6, spin = 90, fades = 0.4, order = 2 },
} :: { [string]: Picture }

-- Sparks, soot, dust and old smoke. Abilities are a violet arc, which no outline, mark or weapon uses. Repairs are the
-- green of the repair beam.
local SPARK, SOOT, DUST, SMOKE = { 255, 200, 110 }, { 28, 25, 23 }, { 125, 105, 85 }, { 70, 60, 52 }
local ARC, VIOLET = { 235, 215, 255 }, { 185, 95, 255 }
-- For what has to stand out from a bright sky.
local DEEP, GLASS = { 145, 45, 240 }, { 52, 16, 96 }
-- Paler than the bubble, so that a ripple doesn't look like the blue mark of a friend.
local SHIELD, PALE, AZURE = { 190, 240, 255 }, { 232, 245, 255 }, { 60, 150, 255 }
local MEND, MEND_HOT, STEAM = { 116, 214, 124 }, { 225, 255, 225 }, { 150, 185, 150 }

local effects: { [string]: Effect } = {
	-- Where a shot goes into a shield. `src/client/Honeycombs.luau` lights up the tiles of the bubble around it, so the flash
	-- stays small enough to leave them in sight.
	Ripple = {
		often = true,
		layers = {
			{
				layer = 1,
				kind = "Puffs",
				at = 0,
				lasts = 0.12,
				color = PALE,
				from = 26,
				to = 38,
				count = 1,
				puff = "Star",
				speed = 0,
				light = true,
			},
			{
				layer = 1,
				kind = "Puffs",
				at = 0,
				lasts = 0.12,
				color = PALE,
				from = 56,
				to = 34,
				count = 1,
				puff = "Flare",
				speed = 0,
			},
			{
				layer = 2,
				kind = "Puffs",
				at = 0,
				lasts = 0.32,
				color = AZURE,
				from = 44,
				to = 50,
				count = 1,
				puff = "Glow",
				speed = 0,
			},
			{
				layer = 4,
				kind = "Puffs",
				at = 0,
				lasts = 0.32,
				color = SHIELD,
				from = 16,
				to = 9,
				count = 12,
				puff = "Needle",
				speed = 260,
				spread = 78,
			},
			{
				layer = 5,
				kind = "Puffs",
				at = 0,
				lasts = 0.22,
				color = SHIELD,
				from = 18,
				to = 30,
				count = 1,
				puff = "Molten",
				-- It lies flat on the bubble, and only what moves has a side that faces forward.
				speed = 0.1,
			},
			{
				layer = 7,
				kind = "Puffs",
				at = 0.12,
				lasts = 0.6,
				color = SHIELD,
				cools = AZURE,
				from = 3.6,
				to = 0.8,
				count = 14,
				puff = "Ember",
				speed = 110,
				spread = 82,
				drag = 3,
				fall = 50,
			},
		},
		skipped = {
			[3] = "The deep blue of the bubble and of its tiles is behind it.",
			[6] = "Nothing breaks off a shield that holds.",
			[8] = "Sixteen of these can show at once, and that many lights are too much for a phone.",
		},
	},
	-- What plays along when a shield's bubble bursts, in the middle of the bubble. `src/client/Honeycombs.luau` draws the
	-- tiles, the sparks and the drops. At scale 1 it fits a bubble with a radius of 66 studs, around a mech 110 studs tall.
	ShieldBreak = {
		layers = {
			{
				layer = 1,
				kind = "Puffs",
				at = 0,
				lasts = 0.1,
				color = PALE,
				-- Small enough that the tiles around it stay in sight.
				from = 58,
				to = 36,
				count = 1,
				puff = "Star",
				speed = 0,
				-- On the bubble, where it was hit.
				ahead = 66,
				light = true,
			},
			{
				layer = 2,
				kind = "Puffs",
				at = 0,
				lasts = 0.24,
				color = AZURE,
				-- Wider, and the ground would cut it off in a straight line.
				from = 90,
				to = 112,
				count = 1,
				puff = "Glow",
				speed = 0,
				light = true,
			},
			{
				layer = 5,
				kind = "Ring",
				at = 0,
				lasts = 0.45,
				color = SHIELD,
				from = 100,
				to = 210,
				light = true,
				ground = true,
			},
			{
				layer = 5,
				kind = "Puffs",
				at = 0,
				lasts = 1.2,
				color = DUST,
				from = 12,
				to = 40,
				count = 14,
				puff = "Haze",
				speed = 190,
				spread = 85,
				drag = 2.5,
				clear = 0.3,
				ground = true,
			},
			{
				layer = 7,
				kind = "Puffs",
				at = 0.24,
				lasts = 1.2,
				color = SHIELD,
				from = 3.6,
				to = 0,
				count = 20,
				puff = "Ember",
				speed = 45,
				spread = 180,
				fall = 45,
			},
			{ layer = 8, kind = "Light", at = 0, lasts = 0.4, color = SHIELD, from = 12, to = 60 },
		},
		skipped = {
			[3] = "The middle of each tile that flies off is dark glass.",
			[4] = "The sparks fly off the bubble itself, and the tiles show which way.",
			[6] = "The tiles are what flies off.",
		},
	},
	-- The current that is left on a mech for a second after its shield broke. It sticks to a block, and plays again and
	-- again. At scale 1 it fits a mech 110 studs tall.
	ShieldArc = {
		kept = true,
		layers = {
			{
				layer = 1,
				kind = "Puffs",
				at = 0,
				lasts = 0.12,
				color = PALE,
				from = 20,
				to = 22,
				count = 1,
				puff = "Arc",
				speed = 0,
				sticks = true,
				light = true,
			},
			{
				layer = 2,
				kind = "Puffs",
				at = 0,
				lasts = 0.18,
				color = { 130, 205, 255 },
				from = 23,
				to = 25,
				count = 1,
				puff = "Arc",
				speed = 0,
				sticks = true,
			},
			{
				layer = 3,
				kind = "Puffs",
				at = 0,
				lasts = 0.2,
				color = { 8, 38, 110 },
				from = 25,
				to = 28,
				count = 1,
				puff = "Arc",
				speed = 0,
				sticks = true,
			},
			{
				layer = 7,
				kind = "Puffs",
				at = 0.12,
				lasts = 0.5,
				color = SHIELD,
				from = 2.4,
				to = 0,
				count = 2,
				puff = "Ember",
				speed = 30,
				spread = 180,
				fall = 60,
			},
		},
		skipped = {
			[4] = "It jumps too fast to show a way.",
			[5] = "It lies on the block that it touches.",
			[6] = "The tiles of the bubble are still falling.",
			[8] = "Ten of them follow each other in a second, and that many lights are too much for a phone.",
		},
	},
	-- Where a blinking mech was. Its line runs to where the mech is now. At scale 1 it fits a mech 100 studs tall.
	BlinkOut = {
		layers = {
			{ layer = 1, kind = "Ball", at = 0, lasts = 0.1, color = ARC, from = 12, to = 50, light = true },
			{
				layer = 2,
				kind = "Puffs",
				at = 0,
				lasts = 0.6,
				color = VIOLET,
				from = 20,
				to = 6,
				count = 14,
				puff = "Fire",
				speed = 60,
				spread = 180,
				glow = 1,
			},
			{
				layer = 3,
				kind = "Puffs",
				at = 0,
				lasts = 0.5,
				color = SOOT,
				from = 12,
				to = 24,
				count = 6,
				puff = "Smoke",
				speed = 25,
				spread = 180,
				drag = 2,
			},
			{
				layer = 4,
				kind = "Line",
				at = 0,
				lasts = 0.3,
				color = ARC,
				from = 6,
				to = 0.5,
				halo = VIOLET,
				light = true,
			},
			{ layer = 5, kind = "Ring", at = 0, lasts = 0.4, color = VIOLET, from = 20, to = 120, light = true },
			{
				layer = 6,
				kind = "Puffs",
				at = 0,
				lasts = 0.8,
				color = ARC,
				from = 1.5,
				to = 0,
				count = 16,
				puff = "Spark",
				speed = 110,
				spread = 180,
				fall = 120,
				glow = 1,
			},
			{
				layer = 7,
				kind = "Puffs",
				at = 0.2,
				lasts = 0.9,
				color = SMOKE,
				from = 10,
				to = 26,
				count = 4,
				puff = "Smoke",
				speed = 6,
				spread = 60,
				fall = -6,
			},
			{ layer = 8, kind = "Light", at = 0, lasts = 0.3, color = VIOLET, from = 10, to = 60 },
		},
		skipped = {},
	},
	-- Where a blinking mech arrives. The ball closes in on the mech instead of growing.
	BlinkIn = {
		layers = {
			{ layer = 1, kind = "Ball", at = 0, lasts = 0.14, color = ARC, from = 60, to = 8, light = true },
			{
				layer = 2,
				kind = "Puffs",
				at = 0,
				lasts = 0.6,
				color = VIOLET,
				from = 6,
				to = 24,
				count = 14,
				puff = "Fire",
				speed = 70,
				spread = 180,
				glow = 1,
			},
			{
				layer = 3,
				kind = "Puffs",
				at = 0,
				lasts = 0.5,
				color = SOOT,
				from = 12,
				to = 24,
				count = 6,
				puff = "Smoke",
				speed = 25,
				spread = 180,
				drag = 2,
			},
			{ layer = 5, kind = "Ring", at = 0, lasts = 0.5, color = DUST, from = 20, to = 140, light = true },
			{
				layer = 6,
				kind = "Puffs",
				at = 0,
				lasts = 0.8,
				color = ARC,
				from = 1.5,
				to = 0,
				count = 12,
				puff = "Spark",
				speed = 110,
				spread = 180,
				fall = 120,
				glow = 1,
			},
			{
				layer = 7,
				kind = "Puffs",
				at = 0.2,
				lasts = 0.9,
				color = SMOKE,
				from = 10,
				to = 26,
				count = 4,
				puff = "Smoke",
				speed = 6,
				spread = 60,
				fall = -6,
			},
			{ layer = 8, kind = "Light", at = 0, lasts = 0.3, color = VIOLET, from = 10, to = 60 },
		},
		skipped = { [4] = "The line from where the mech left already ends here." },
	},
	-- An EMP going off. At scale 1 the shell and the ring end 200 studs out, so play it at the EMP's reach over 200.
	Emp = {
		layers = {
			{ layer = 1, kind = "Ball", at = 0, lasts = 0.12, color = ARC, from = 20, to = 70, light = true },
			{
				layer = 2,
				kind = "Ball",
				at = 0,
				lasts = 0.5,
				color = DEEP,
				from = 20,
				to = 400,
				look = "ForceField",
			},
			-- Dark glass, so that the whole dome shows in front of a bright sky and not only its edge.
			{ layer = 3, kind = "Ball", at = 0, lasts = 0.5, color = GLASS, from = 20, to = 380, look = "Smoke" },
			{
				layer = 4,
				kind = "Puffs",
				at = 0,
				lasts = 0.45,
				color = ARC,
				from = 3,
				to = 0,
				count = 24,
				puff = "Spark",
				speed = 400,
				spread = 88,
				glow = 1,
				streak = true,
			},
			{ layer = 5, kind = "Ring", at = 0, lasts = 0.5, color = DEEP, from = 20, to = 400, light = true },
			{
				layer = 6,
				kind = "Puffs",
				at = 0,
				lasts = 1,
				color = ARC,
				from = 2,
				to = 0,
				count = 16,
				puff = "Spark",
				speed = 90,
				spread = 180,
				fall = 100,
				glow = 1,
			},
			{
				layer = 7,
				kind = "Puffs",
				at = 0.3,
				lasts = 2.5,
				color = SMOKE,
				from = 40,
				to = 100,
				count = 6,
				puff = "Smoke",
				speed = 6,
				spread = 60,
				fall = -6,
			},
			{ layer = 8, kind = "Light", at = 0, lasts = 0.4, color = VIOLET, from = 10, to = 60 },
		},
		skipped = {},
	},
	-- A mech turning invisible: a skin of light closes over it from the outside in. It is over in half a second, so it
	-- doesn't give the mech away for long. At scale 1 it fits a mech 100 studs tall.
	CloakOn = {
		layers = {
			{ layer = 1, kind = "Ball", at = 0, lasts = 0.1, color = ARC, from = 30, to = 4, light = true },
			{
				layer = 2,
				kind = "Ball",
				at = 0,
				lasts = 0.4,
				color = VIOLET,
				from = 150,
				to = 60,
				look = "ForceField",
				light = true,
			},
			{ layer = 3, kind = "Ball", at = 0, lasts = 0.4, color = SOOT, from = 160, to = 64, look = "Smoke" },
			{
				layer = 6,
				kind = "Puffs",
				at = 0,
				lasts = 0.35,
				color = ARC,
				from = 1.5,
				to = 0,
				count = 10,
				puff = "Spark",
				speed = 40,
				spread = 180,
				glow = 1,
			},
			{
				layer = 7,
				kind = "Puffs",
				at = 0.2,
				lasts = 0.3,
				color = VIOLET,
				from = 8,
				to = 2,
				count = 4,
				puff = "Fire",
				speed = 4,
				spread = 180,
				glow = 0.6,
				clear = 0.5,
			},
			{ layer = 8, kind = "Light", at = 0, lasts = 0.3, color = VIOLET, from = 6, to = 60 },
		},
		skipped = {
			[4] = "The closing skin is the motion, and streaks flying out would point the wrong way.",
			[5] = "A ring on the ground would mark where the mech stands just as it hides.",
		},
	},
	-- A mech showing again: the skin tears open outward, brighter than it closed.
	CloakOff = {
		layers = {
			{ layer = 1, kind = "Ball", at = 0, lasts = 0.12, color = ARC, from = 20, to = 70, light = true },
			{
				layer = 2,
				kind = "Ball",
				at = 0,
				lasts = 0.45,
				color = VIOLET,
				from = 60,
				to = 170,
				look = "ForceField",
				light = true,
			},
			{ layer = 3, kind = "Ball", at = 0, lasts = 0.45, color = SOOT, from = 60, to = 160, look = "Smoke" },
			{
				layer = 4,
				kind = "Puffs",
				at = 0,
				lasts = 0.3,
				color = ARC,
				from = 3,
				to = 0,
				count = 18,
				puff = "Spark",
				speed = 200,
				spread = 180,
				glow = 1,
				streak = true,
			},
			{
				layer = 6,
				kind = "Puffs",
				at = 0,
				lasts = 0.6,
				color = VIOLET,
				from = 6,
				to = 0,
				count = 12,
				puff = "Fire",
				speed = 80,
				spread = 180,
				fall = 100,
				glow = 1,
			},
			{
				layer = 7,
				kind = "Puffs",
				at = 0.25,
				lasts = 0.55,
				color = SMOKE,
				from = 10,
				to = 24,
				count = 4,
				puff = "Smoke",
				speed = 6,
				spread = 180,
				fall = -6,
			},
			{ layer = 8, kind = "Light", at = 0, lasts = 0.35, color = VIOLET, from = 14, to = 60 },
		},
		skipped = { [5] = "The skin tears around the mech itself and never touches the ground." },
	},
	-- Arcs that jump off a mech while its weapons are jammed. It plays again and again until the jam ends. It isn't
	-- `often`, because each jammed mech has to show it, however many there are.
	Jammed = {
		layers = {
			{ layer = 1, kind = "Ball", at = 0, lasts = 0.06, color = ARC, from = 3, to = 9, light = true },
			{
				layer = 2,
				kind = "Puffs",
				at = 0,
				lasts = 0.3,
				color = ARC,
				from = 2,
				to = 0,
				light = true,
				count = 8,
				puff = "Spark",
				speed = 70,
				spread = 180,
				glow = 1,
				streak = true,
			},
			{
				layer = 3,
				kind = "Puffs",
				at = 0,
				lasts = 1.2,
				color = SOOT,
				from = 10,
				to = 24,
				count = 2,
				puff = "Smoke",
				speed = 8,
				spread = 180,
			},
			{
				layer = 6,
				kind = "Puffs",
				at = 0,
				lasts = 0.8,
				color = SPARK,
				from = 1.2,
				to = 0.3,
				count = 4,
				puff = "Spark",
				speed = 40,
				spread = 180,
				fall = 150,
				glow = 1,
			},
			{
				layer = 7,
				kind = "Puffs",
				at = 0.1,
				lasts = 1.8,
				color = SMOKE,
				from = 14,
				to = 30,
				count = 1,
				puff = "Smoke",
				speed = 4,
				spread = 30,
				fall = -5,
			},
			{ layer = 8, kind = "Light", at = 0, lasts = 0.15, color = VIOLET, from = 4, to = 30 },
		},
		skipped = {
			[4] = "It sits on the mech and goes nowhere.",
			[5] = "The arcs are on the mech itself, not where it touches anything.",
		},
	},
	-- Where a repair beam meets the plate it heals, once for every pulse.
	Mend = {
		often = true,
		layers = {
			{ layer = 1, kind = "Ball", at = 0, lasts = 0.08, color = MEND_HOT, from = 2, to = 5, light = true },
			{
				layer = 2,
				kind = "Puffs",
				at = 0,
				lasts = 0.35,
				color = MEND,
				from = 1.5,
				to = 0,
				light = true,
				count = 5,
				puff = "Spark",
				speed = 40,
				spread = 70,
				glow = 1,
				streak = true,
			},
			{
				layer = 3,
				kind = "Puffs",
				at = 0,
				lasts = 0.8,
				color = SOOT,
				from = 4,
				to = 10,
				count = 1,
				puff = "Smoke",
				speed = 5,
				spread = 40,
			},
			{ layer = 5, kind = "Ring", at = 0, lasts = 0.3, color = MEND, from = 3, to = 14 },
			{
				layer = 6,
				kind = "Puffs",
				at = 0,
				lasts = 0.7,
				color = MEND_HOT,
				from = 1,
				to = 0.3,
				count = 3,
				puff = "Spark",
				speed = 30,
				spread = 70,
				fall = 120,
				glow = 1,
			},
			{
				layer = 7,
				kind = "Puffs",
				at = 0.1,
				lasts = 1.2,
				color = STEAM,
				from = 5,
				to = 14,
				count = 1,
				puff = "Smoke",
				speed = 4,
				spread = 20,
				fall = -5,
			},
			{ layer = 8, kind = "Light", at = 0, lasts = 0.2, color = MEND, from = 3, to = 24 },
		},
		skipped = { [4] = "The beam itself shows where it comes from." },
	},
}
Vfx.effects = effects

-- Seconds until the last layer of an effect is gone.
function Vfx.length(effect: Effect): number
	local length = 0
	for _, layer in effect.layers do
		length = math.max(length, layer.at + layer.lasts)
	end
	return length
end

-- How many particles an effect throws. With `isLight`, only what stays on a phone.
function Vfx.puffs(effect: Effect, isLight: boolean): number
	local count = 0
	for _, layer in effect.layers do
		if layer.kind == "Puffs" and (layer.light or not isLight) then
			count += layer.count or 0
		end
	end
	return count
end

return Vfx
