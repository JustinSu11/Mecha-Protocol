--!strict
-- Jumper Cable: blue arcs jump between the two clamps and the tail of the missile, sparks fall from the clamps, and an amber light
-- goes round in the beacon on the boom.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave = SceneTools.wave
-- Where the clamps bite, the coil they feed, and the beacon.
local LEFT = { 5.62, 1.11, 6.6 }
local RIGHT = { 5.85, -0.71, 6.6 }
local COIL = { 3.4, -0.19, 5.4 }
local BEACON = { 0.19, 6.55, 3.9 }

local scene = SceneTools.scene(
	"SalvageMissile",
	{ hot = { 214, 236, 255 }, warm = { 255, 176, 60 }, core = { 40, 130, 255 } },
	SceneTools.still,
	function(now)
		return 0.92 + 0.08 * wave(now, 83) + 0.06 * wave(now, 139, 1)
	end
)
local function sparks(at: { number })
	local made = SceneTools.motes(at, "hot", 4, { 3, 6 }, 90, "Back", { 0, -8, 0 })
	made.size = { 0.35, 0.1 }
	made.lasts = { 0.5, 0.8 }
	made.clear = 0
	return made
end
scene.air = {
	SceneTools.halo(COIL, "core", 5, 0.45),
	SceneTools.halo(LEFT, "core", 2.4, 0.3),
	SceneTools.halo(RIGHT, "core", 2.4, 0.3),
	SceneTools.halo(LEFT, "hot", 0.8, 0.15),
	SceneTools.halo(RIGHT, "hot", 0.8, 0.15),
	sparks(LEFT),
	sparks(RIGHT),
	SceneTools.halo(BEACON, "warm", 2.6, 0.45),
}
-- An arc has two shapes and jumps between them a few times a second. Its points are how far it strays from the straight way.
local arcs: { ShowpieceKit.Band } = {}
scene.bands = arcs
local function arc(from: { number }, to: { number }, strays: { { number } }, rate: number, wide: number)
	for shape = 0, 1 do
		local points = { from }
		for i, stray in strays do
			local share = i / (#strays + 1)
			local side = if shape == 0 then 1 else -0.7
			table.insert(points, {
				from[1] + (to[1] - from[1]) * share + stray[1] * side,
				from[2] + (to[2] - from[2]) * share + stray[2] * side,
				from[3] + (to[3] - from[3]) * share + stray[3] * side,
			})
		end
		table.insert(points, to)
		for i = 1, #points - 1 do
			local a, b = points[i], points[i + 1]
			local along = { (b[1] - a[1]) / 3, (b[2] - a[2]) / 3, (b[3] - a[3]) / 3 }
			table.insert(arcs, {
				name = "Arc",
				color = "core",
				from = a,
				to = b,
				out = along,
				into = along,
				wide = { wide, wide },
				clear = { 0, 0 },
				dots = 1,
				runs = 0,
				bright = 2.4,
				shines = 0.3,
				light = true,
				isOut = function(now: number): boolean
					return math.floor(now * rate) % 2 == shape
				end,
			})
		end
	end
end
arc(LEFT, RIGHT, { { 0.9, 0.3, 0.4 }, { 0.2, -0.3, -0.5 } }, 9, 0.4)
arc(LEFT, COIL, { { 0.3, 0.8, -0.3 }, { 0.1, -0.2, 0.5 } }, 7, 0.32)
arc(RIGHT, COIL, { { 0.4, -0.8, 0.3 }, { -0.1, 0.3, -0.4 } }, 11, 0.32)
arc({ 6.4, 1.8, 6.2 }, LEFT, { { 0.3, -0.4, 0.5 } }, 13, 0.24)
arc({ 6.6, -1.5, 6.1 }, RIGHT, { { -0.2, 0.4, 0.5 } }, 8, 0.24)
scene.rings = {
	{
		at = BEACON,
		lean = { 0, 0 },
		color = "warm",
		radius = 1.1,
		wide = 0.5,
		streaks = 2,
		turns = 0.4,
		bright = 2,
		clear = 0.15,
		flat = true,
	},
}
scene.lamps = {
	{ at = { 7, 0.2, 6.6 }, color = "core", reach = 14, bright = 3.5, beats = true },
	{ at = { 0.2, 7.4, 3.9 }, color = "warm", reach = 7, bright = 2 },
}
return scene
