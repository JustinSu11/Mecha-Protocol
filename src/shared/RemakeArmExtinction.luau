--!strict
-- The effect of the punching arm Starfall (ExtinctionFist), in the format of `RemakeScenes`. The numbers are Claude's choices,
-- taken from the approved preview: a meteorite that is white-hot at the knuckles and cools up the arm. Heat trails run up from
-- the fist, embers rise out of it and a little dark smoke is left behind.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave = SceneTools.scene, SceneTools.wave
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs

local meteor = scene(
	"ExtinctionFist",
	{
		hot = { 255, 214, 170 },
		warm = { 255, 140, 66 },
		core = { 232, 84, 22 },
		smoke = { 66, 58, 56 },
	},
	SceneTools.still,
	function(now)
		-- The heat swells and sinks, one breath in a little over six seconds.
		return 0.95 + 0.17 * wave(now, 19) + 0.03 * wave(now, 53)
	end
)
meteor.hangs = "Hand"

local function on(piece: string, air: ShowpieceKit.Air): ShowpieceKit.Air
	air.hangs = piece
	return air
end

-- Where the middle of the arm is at a height, from front to back. The hand leans a little to the front, the forearm to the back.
local function middle(piece: string, y: number): number
	if piece == "Hand" then
		return -0.35 + (y + 17.8) * 0.19
	end
	return -0.35 + (y + 17.8) * 0.345
end

-- One stretch of a heat trail beside the arm. A trail is two stretches, because nothing may reach over the wrist.
local function trail(
	piece: string,
	around: number,
	low: { number },
	high: { number },
	clear: { number },
	wide: { number }
): ShowpieceKit.Line
	local x, z = math.cos(around), math.sin(around) * 0.92
	return {
		hangs = piece,
		from = { x * low[2], low[1], middle(piece, low[1]) + z * low[2] },
		to = { x * high[2], high[1], middle(piece, high[1]) + z * high[2] },
		color = if piece == "Hand" then "warm" else "core",
		wide = wide[1],
		spreads = wide[2],
		bright = 1.3,
		clear = clear,
		streaks = 1.6,
		speed = 9,
		picture = "Puff",
		light = true,
	}
end

local lines: { ShowpieceKit.Line } = {}
for i = 1, 7 do
	local around = i / 7 * 2 * math.pi + 0.3
	-- Each trail ends at its own height.
	local top = -6 + (i * 5 % 7) * 2
	table.insert(lines, trail("Hand", around, { -33, 9.4 }, { -18, 10.6 }, { 0.45, 0.6 }, { 4.4, 3.6 }))
	table.insert(lines, trail("Fore", around, { -17.6, 10.6 }, { top, 10.8 }, { 0.6, 1 }, { 3.6, 1.8 }))
end
meteor.lines = lines

-- Embers that the heat carries up, on both sides and in front of the knuckles.
local function embers(at: { number }, rate: number): ShowpieceKit.Air
	local made = motes(at, "hot", rate, { 3, 6 }, 30, "Top", { 0, 1.5, 0 })
	made.size, made.lasts = { 1.5, 0.5 }, { 1.6, 2.6 }
	return made
end

local smoke = puffs("Smoke", { 0, -22, 4 }, "smoke", 3, { 3, 8 }, 0.6, { 2.5, 4 }, 35, "Top", { 0, 1, 0 })

meteor.air = {
	-- The white heat in front of and under the knuckles.
	halo({ 0, -33, -8 }, "warm", 22, 0.6),
	halo({ 0, -33.5, -10 }, "hot", 8, 0.72),
	halo({ 10.5, -30, -3 }, "warm", 13, 0.62),
	halo({ -10.5, -30, -3 }, "warm", 13, 0.62),
	embers({ 8.5, -31, -5 }, 3.5),
	embers({ -8.5, -31, -5 }, 3.5),
	embers({ 0, -29, -12 }, 3),
	smoke,
	on("Fore", halo({ 0, -18, -7 }, "core", 7, 0.72)),
}
meteor.lamps = {
	{ hangs = "Hand", at = { 9, -31, -9 }, color = "warm", reach = 12, bright = 1.7, beats = true },
	{ hangs = "Hand", at = { -9, -31, -9 }, color = "warm", reach = 12, bright = 1.7, beats = true },
	{ hangs = "Fore", at = { 8, -13, -8 }, color = "core", reach = 10, bright = 0.9, beats = true },
}

return { meteor }
