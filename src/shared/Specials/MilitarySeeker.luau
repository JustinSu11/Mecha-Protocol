--!strict
-- Wolfpack: the periscope head searches from side to side with a green beam, the sonar screen sweeps, rings of sonar leave the
-- bow and small darts run out of the two open tubes and curl away.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave = SceneTools.wave
local halo = SceneTools.halo
local function at(x: number, y: number, z: number): { number }
	return { x * 0.995, z, -y }
end

-- The joint under the periscope head, the lens, the middle of the sonar screen and the front of the muzzle.
local NECK = at(-0.6, 5.3, 2.05)
local LENS = at(-0.6, 6.55, 3.18)
local SCREEN = at(1.12, -3.9, 0)

local scene = SceneTools.scene(
	"MilitarySeeker",
	{ hot = { 214, 255, 232 }, warm = { 255, 190, 74 }, core = { 46, 255, 140 }, smoke = { 180, 192, 204 } },
	function(_, now)
		return 0, 0, 0, 0, -0.3 + 0.5 * wave(now, 8), 0
	end,
	function(now)
		return 0.85 + 0.1 * wave(now, 40) + 0.05 * wave(now, 107, 1)
	end
)
scene.bones = { Head = { at = NECK } }
scene.meshes = { ["Body_Primary.HaloA"] = "Head" }

local steam = SceneTools.puffs("Steam", at(0.06, -8.3, 0.73), "smoke", 3, { 0.4, 1.8 }, 0.7, { 1, 1.6 }, 14, "Back", {
	0,
	1,
	0,
})
steam.lasts = { 1.4, 2 }
local drift = SceneTools.motes(SCREEN, "core", 2, { 0.4, 0.9 }, 60, "Top", { 0.4, 0, 0 })
drift.size = { 0.25, 0.08 }
scene.air = {
	halo(SCREEN, "core", 1.7, 0.5),
	halo(SCREEN, "core", 3.2, 0.82),
	halo(LENS, "hot", 0.7, 0.2, "Head"),
	halo(LENS, "core", 2, 0.55, "Head"),
	halo(at(-0.2, 8, 0.4), "warm", 0.9, 0.5),
	halo(at(-1, 8, -0.4), "warm", 0.9, 0.5),
	drift,
	steam,
}

local bands: { ShowpieceKit.Band } = {}
scene.bands = bands
local function band(
	name: string,
	color: string,
	from: { number },
	to: { number },
	out: { number },
	into: { number },
	wide: { number },
	clear: { number },
	bright: number
): ShowpieceKit.Band
	local made: ShowpieceKit.Band = {
		name = name,
		color = color,
		from = from,
		to = to,
		out = out,
		into = into,
		wide = wide,
		clear = clear,
		dots = 1,
		runs = 0,
		bright = bright,
		shines = 0.8,
	}
	table.insert(bands, made)
	return made
end

-- The beam out of the lens, which turns with the head.
for _, side in { -0.7, 0, 0.7 } do
	local to = { LENS[1] + side, LENS[2], LENS[3] - 3 }
	local way = { side / 3, 0, -1 }
	local ray = band("Ray", "core", LENS, to, way, way, { 0.1, 0.6 }, { 0.35, 0.95 }, 2)
	ray.on = "Head"
	ray.light = side == 0
end

-- Three rings of sonar in front of the bow, one after the other, each wider and fainter than the one before.
for step, radius in { 0.9, 1.4, 1.9 } do
	local z = -8.4 - 0.8 * step
	local x, y = -0.6, 0
	local points = { { x + radius, y, z }, { x, y + radius, z }, { x - radius, y, z }, { x, y - radius, z } }
	local ways = { { 0, 1, 0 }, { -1, 0, 0 }, { 0, -1, 0 }, { 1, 0, 0 } }
	local reach = radius * 0.55
	for i = 1, 4 do
		local nextOne = i % 4 + 1
		local a, b = ways[i], ways[nextOne]
		local fade = 0.15 + 0.2 * step
		local arc = band(
			"Ping",
			"core",
			points[i],
			points[nextOne],
			{ a[1] * reach, a[2] * reach, 0 },
			{ b[1] * reach, b[2] * reach, 0 },
			{ 0.16, 0.16 },
			{ fade, fade },
			2
		)
		arc.light = step == 1
		-- A ping takes 2.4 seconds, and each ring lights in its turn and stays a little into the next one.
		arc.isOut = function(now: number): boolean
			local phase = (now % 2.4) / 0.5 - (step - 1)
			return phase >= 0 and phase < 1.5
		end
	end
end

-- Each open tube leaves a faint curling wake behind the darts that shoot out of it.
for side, tube in { at(-0.2, 7.9, 0.4), at(-1, 7.9, -0.4) } do
	local way = if side == 1 then 1 else -1
	local to = { tube[1] + 1.2 * way, tube[2] + 0.9 * way, tube[3] - 2.2 }
	band("Wake", "core", tube, to, { 0, 0, -1.4 }, { 0.8 * way, 0.3 * way, -0.4 }, { 0.12, 0.04 }, { 0.65, 0.95 }, 1.3)
	local dart = SceneTools.motes(tube, "warm", 1.4, { 2.6, 3.4 }, 9, "Front")
	dart.name, dart.size, dart.lasts, dart.shines = "Dart", { 0.55, 0.25 }, { 0.8, 1.1 }, true
	table.insert(scene.air, dart)
end

scene.rings = {
	{
		at = SCREEN,
		lean = { 0, math.pi / 2 },
		color = "hot",
		radius = 0.45,
		wide = 0.6,
		streaks = 1,
		turns = -0.25,
		bright = 2,
		clear = 0.2,
		flat = true,
		light = true,
	},
}
scene.lamps = {
	{ at = { 2.6, 0, SCREEN[3] }, color = "core", reach = 9, bright = 1.6 },
	{ at = { LENS[1], LENS[2], LENS[3] - 1.5 }, color = "core", reach = 8, bright = 1.6, beats = true },
}
return scene
