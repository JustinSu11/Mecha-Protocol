--!strict
-- The shots of the Kingpin film: when each starts, how long it is, where it plays, and its layers of pictures, front to
-- back. "yard" is around the spot where the crate lands, "sky" high above it, "void" far above that, where nothing
-- else is.
local KingpinShots = {}

export type Shot = {
	name: string,
	at: number,
	long: number,
	place: "yard" | "out" | "sky" | "void",
	-- The sky behind it, one of PANES. The gun's shots have a picture of their own behind them.
	pane: string?,
	-- What metal reflects.
	mirror: "gold" | "gun",
	-- Plays on the ground that the crate broke, which stands higher than the yard's floor.
	lifted: boolean?,
	front: { string }?,
	back: { string }?,
}

local SHOTS: { Shot } = {
	{ name = "day", at = 0, long = 2.8, place = "yard", pane = "day", mirror = "gold" },
	{ name = "fall", at = 2.8, long = 2.4, place = "sky", pane = "fall", mirror = "gold", front = { "fall" } },
	{ name = "punch", at = 5.2, long = 1.25, place = "sky", pane = "punch", mirror = "gold", front = { "punch" } },
	{
		name = "wide",
		at = 6.45,
		long = 1.45,
		place = "yard",
		pane = "wide",
		mirror = "gold",
		lifted = true,
		front = { "wide" },
	},
	{
		name = "land",
		at = 7.9,
		long = 1.75,
		place = "yard",
		pane = "wide",
		mirror = "gold",
		lifted = true,
		front = { "land" },
	},
	{
		name = "lock",
		at = 9.65,
		long = 3.1,
		place = "yard",
		pane = "wide",
		mirror = "gold",
		lifted = true,
		front = { "lock" },
	},
	{
		name = "open",
		at = 12.75,
		long = 1.3,
		place = "yard",
		pane = "wide",
		mirror = "gold",
		lifted = true,
		front = { "open" },
	},
	{
		name = "rise",
		at = 14.05,
		long = 3.4,
		place = "yard",
		pane = "wide",
		mirror = "gold",
		lifted = true,
		front = { "rise", "rise2" },
	},
	{
		name = "build",
		at = 17.45,
		long = 2.4,
		place = "void",
		mirror = "gun",
		front = { "buildx" },
		back = { "build" },
	},
	{ name = "m1", at = 19.85, long = 1.3, place = "void", mirror = "gun", front = { "m1x" }, back = { "m1" } },
	{ name = "m2", at = 21.15, long = 1.3, place = "void", mirror = "gun", front = { "m2x" }, back = { "m2" } },
	{ name = "show", at = 22.45, long = 5.2, place = "out", pane = "show", mirror = "gold", front = { "show" } },
}

-- One piece of the film's sky as a flat picture, far behind everything. `facing` is the way it lies, z toward the gate, and
-- the others are its edges, seen from one stud away. A sky with `steps` has a picture for each of these seconds of its shot.
export type Pane = { facing: Vector3, left: number, right: number, low: number, high: number, steps: { number }? }

local PANES: { [string]: Pane } = {
	day = {
		facing = Vector3.new(0.1475, 0.4733, 0.8684),
		left = -1.1669,
		right = 1.1907,
		low = -0.3692,
		high = 0.5691,
		steps = { 0, 0.5, 1.3, 2.05, 2.6 },
	},
	fall = { facing = Vector3.new(-0.23, 0.134, 0.9639), left = -1.2643, right = 1.1977, low = -0.6150, high = 0.6113 },
	punch = {
		facing = Vector3.new(0.0735, 0.9344, 0.3486),
		left = -1.4095,
		right = 1.2514,
		low = -0.6496,
		high = 0.6983,
	},
	wide = {
		facing = Vector3.new(0.1058, 0.5468, 0.8305),
		left = -1.2077,
		right = 1.2098,
		low = -0.4663,
		high = 0.5657,
	},
	show = {
		facing = Vector3.new(-0.0033, 0.2105, 0.9776),
		left = -0.7810,
		right = 0.7827,
		low = -0.1811,
		high = 0.2891,
	},
}

KingpinShots.SHOTS = SHOTS
KingpinShots.PANES = PANES
-- The giant letters stand this many studs farther from the gate than the crate, so that the sky is open over them.
KingpinShots.OUT = 1500
-- The moment the crate strikes the ground.
KingpinShots.HIT = 6.45 + 1.05
-- How long the film is, in seconds.
KingpinShots.LASTS = 27.65
-- The broken ground stands this much higher than the yard's floor, so the floor needs no hole.
KingpinShots.LIFT = 2.6

return KingpinShots
