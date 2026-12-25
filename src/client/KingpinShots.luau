--!strict
-- The shots of the Kingpin film: when each starts, how long it is, where it plays, and its layers of pictures, front to
-- back. "yard" is around the spot where the crate lands, "sky" high above it, "void" far above that, where nothing
-- else is.
local KingpinShots = {}

export type Shot = {
	name: string,
	at: number,
	long: number,
	place: "yard" | "sky" | "void",
	sky: "day" | "side" | "torn",
	-- Plays on the ground that the crate broke, which stands higher than the yard's floor.
	lifted: boolean?,
	front: { string }?,
	back: { string }?,
}

local SHOTS: { Shot } = {
	{ name = "day", at = 0, long = 2.8, place = "yard", sky = "day" },
	{ name = "fall", at = 2.8, long = 2.4, place = "sky", sky = "side", front = { "fall" } },
	{ name = "punch", at = 5.2, long = 1.25, place = "sky", sky = "side", front = { "punch" } },
	{ name = "wide", at = 6.45, long = 1.45, place = "yard", sky = "torn", lifted = true, front = { "wide" } },
	{ name = "land", at = 7.9, long = 1.75, place = "yard", sky = "torn", lifted = true, front = { "land" } },
	{ name = "lock", at = 9.65, long = 3.1, place = "yard", sky = "torn", lifted = true, front = { "lock" } },
	{ name = "open", at = 12.75, long = 1.3, place = "yard", sky = "torn", lifted = true, front = { "open" } },
	{ name = "rise", at = 14.05, long = 3.4, place = "yard", sky = "torn", lifted = true, front = { "rise", "rise2" } },
	{ name = "build", at = 17.45, long = 2.4, place = "void", sky = "side", front = { "buildx" }, back = { "build" } },
	{ name = "m1", at = 19.85, long = 1.3, place = "void", sky = "side", front = { "m1x" }, back = { "m1" } },
	{ name = "m2", at = 21.15, long = 1.3, place = "void", sky = "side", front = { "m2x" }, back = { "m2" } },
	{ name = "show", at = 22.45, long = 5.2, place = "yard", sky = "torn", front = { "show" } },
}

KingpinShots.SHOTS = SHOTS
-- The moment the crate strikes the ground.
KingpinShots.HIT = 6.45 + 1.05
-- How long the film is, in seconds.
KingpinShots.LASTS = 27.65
-- The broken ground stands this much higher than the yard's floor, so the floor needs no hole.
KingpinShots.LIFT = 2.6

return KingpinShots
