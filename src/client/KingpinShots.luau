--!strict
-- The parts of the Kingpin film: when each starts, how long it is, where it plays, and its pictures, in front and behind.
-- Nobody sees where one ends, because the camera flies on. "yard" is around the spot where the crate lands, "sky" high
-- above it, "void" far above that, where nothing else is, and "out" is the yard farther from the gate.
local KingpinShots = {}

export type Shot = {
	name: string,
	at: number,
	long: number,
	place: "yard" | "out" | "sky" | "void",
	-- A sky of its own over the night, one of PANES.
	pane: string?,
	-- What metal reflects.
	mirror: "gold" | "gun",
	-- Plays on the ground that the crate broke, which stands higher than the yard's floor.
	lifted: boolean?,
	front: { string }?,
	back: { string }?,
}

local SHOTS: { Shot } = {
	{ name = "day", at = 0, long = 2.8, place = "yard", pane = "day", mirror = "gold", front = { "veil" } },
	{ name = "fall", at = 2.8, long = 2.3, place = "sky", mirror = "gold", front = { "sea", "fall" } },
	-- It starts before a lamp of the yard comes into the picture, so the fall's last pictures go on over it.
	{
		name = "punch",
		at = 5.1,
		long = 1.35,
		place = "yard",
		mirror = "gold",
		lifted = true,
		front = { "fall", "punch" },
	},
	{ name = "wide", at = 6.45, long = 1.45, place = "yard", mirror = "gold", lifted = true, front = { "wide" } },
	{ name = "land", at = 7.9, long = 1.75, place = "yard", mirror = "gold", lifted = true, front = { "land" } },
	{ name = "lock", at = 9.65, long = 3.1, place = "yard", mirror = "gold", lifted = true, front = { "lock" } },
	{ name = "open", at = 12.75, long = 1.3, place = "yard", mirror = "gold", lifted = true, front = { "open" } },
	{
		name = "rise",
		at = 14.05,
		long = 3.4,
		place = "yard",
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
	-- From here to the first look at the letters the whole picture is drawn, gun and all, as sharp as the film's. It comes over
	-- the gun bit by bit.
	{
		name = "m1",
		at = 19.85,
		long = 1.3,
		place = "void",
		mirror = "gun",
		front = { "m1x", "dive" },
		back = { "m1" },
	},
	{ name = "m2", at = 21.15, long = 1.15, place = "void", mirror = "gun", front = { "dive" } },
	{
		name = "show",
		at = 22.3,
		long = 5.35,
		place = "out",
		pane = "show",
		mirror = "gold",
		front = { "dive", "show" },
	},
}

-- One piece of the film's sky as a flat picture, far behind everything. `facing` is the way it lies, z toward the gate, and
-- the others are its edges, seen from one stud away. `up` is where its upper edge points, or the sky if there is none. It is
-- made of two uploaded pictures side by side, in this many `rows`. One with `steps` has this many pictures, from the bright
-- day to the night.
export type Pane = {
	facing: Vector3,
	up: Vector3?,
	left: number,
	right: number,
	low: number,
	high: number,
	rows: number,
	steps: number?,
}

local PANES: { [string]: Pane } = {
	day = {
		facing = Vector3.new(0.1229, 0.4695, 0.8744),
		left = -1.32,
		right = 1.22,
		low = -0.6,
		high = 0.67,
		rows = 1,
		steps = 8,
	},
	show = {
		facing = Vector3.new(-0.1361, 0.2079, 0.9686),
		left = -1.13,
		right = 1.02,
		low = -0.23,
		high = 0.58,
		rows = 1,
	},
}

-- The night with its stars, as three sides of a box around the camera. The film never looks the other way.
local AHEAD, ASIDE = Vector3.new(-0.27564, 0, 0.96126), Vector3.new(0.96126, 0, 0.27564)
local NIGHT: { [string]: Pane } = {
	ahead = { facing = AHEAD, left = -1.004, right = 1.004, low = -0.14, high = 1.004, rows = 1 },
	aside = { facing = ASIDE, left = -1.004, right = 1.004, low = -0.14, high = 1.004, rows = 1 },
	top = { facing = Vector3.yAxis, up = AHEAD, left = -1.004, right = 1.004, low = -1.004, high = 1.004, rows = 2 },
}

-- For this long before and after two shots meet, their light flows from one into the other, in seconds.
local GLIDE = 0.4
local function glides(from: string, to: string): boolean
	return from == to or (from ~= "void" and to ~= "void")
end

-- The light at this second: from the first shot's to the second one's, and how far. The day has its own light, and the black
-- hole hides the change to the gun and back.
function KingpinShots.light(seconds: number): (Shot, Shot, number)
	local shot = SHOTS[1]
	for i, one in SHOTS do
		local before = SHOTS[i - 1]
		if before and i > 2 and glides(before.place, one.place) and math.abs(seconds - one.at) < GLIDE then
			local share = (seconds - one.at + GLIDE) / (2 * GLIDE)
			return before, one, share * share * (3 - 2 * share)
		end
		if seconds >= one.at then
			shot = one
		end
	end
	return shot, shot, 0
end

-- How the night sky is turned at this second. The camera comes down into the yard on another way than it fell, so the sky turns
-- along and every star stays where it was. The strike's fire hides that it turns back.
local COMES_DOWN, FIRE_HIDES = 5.1, 7.6
local TURNED = CFrame.new(0, 0, 0, 0.011006, 0.076857, -0.015965, 0.996854)
function KingpinShots.skyTurned(seconds: number): CFrame
	return if seconds >= COMES_DOWN and seconds < FIRE_HIDES then TURNED else CFrame.new()
end

-- How much of the yard's light the black hole has taken at this second, from none (0) to all of it (1).
local DARKENS = { 14.95, 16.65 }
function KingpinShots.taken(seconds: number): number
	return math.clamp((seconds - DARKENS[1]) / (DARKENS[2] - DARKENS[1]), 0, 1)
end

KingpinShots.SHOTS = SHOTS
KingpinShots.PANES = PANES
KingpinShots.NIGHT = NIGHT
-- How far from the camera these skies hang, in studs: behind every wall of the yard that the camera sees. A card of them can't
-- be larger than a part, so 4,800 is the farthest.
KingpinShots.SKY = 4760
-- The giant letters stand this many studs farther from the gate than the crate, so that the sky is open over them.
KingpinShots.OUT = 1500
-- What stands in these boxes of the yard is hidden, seen from a place of the film: around the crate, and from the gates behind
-- the letters to the middle of the yard with its stage, where the camera flies out of the hole.
export type Box = { place: "yard" | "out", low: Vector3, high: Vector3 }
local CLEAR: { Box } = {
	{ place = "yard", low = Vector3.new(-300, 0, -330), high = Vector3.new(300, 400, 300) },
	{ place = "out", low = Vector3.new(-1100, 0, -1400), high = Vector3.new(1100, 400, 900) },
}
KingpinShots.CLEAR = CLEAR
-- The piers beside the gate, seen from where the crate lands, and the names of their pieces: see FilmPiers. From one second to the
-- other they keep within `reach` studs of the camera. Roblox changes their light at about 725 and 685.
export type Pier = { pieces: { string }, at: Vector3, reach: number, from: number, to: number }
local PIERS: { Pier } = {
	{ pieces = { "YardMast" }, at = Vector3.new(312, 0, 526), reach = 716, from = 8.15, to = 16.45 },
	{
		pieces = { "YardTower", "YardTowerGlass" },
		at = Vector3.new(-309, 0, 499),
		reach = 674,
		from = 7.75,
		to = 16.45,
	},
}
KingpinShots.PIERS = PIERS
-- The moment the crate strikes the ground.
KingpinShots.HIT = 6.45 + 1.05
-- The letters light up and the name comes on this clock. The camera is still in the hole when it starts.
KingpinShots.LETTERS = 22.45
-- How long the film is, in seconds.
KingpinShots.LASTS = 27.65
-- The broken ground stands this much higher than the yard's floor, so the floor needs no hole.
KingpinShots.LIFT = 2.6

return KingpinShots
