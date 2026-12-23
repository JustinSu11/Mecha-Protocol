--!strict
-- Extension Cord: a blue arc jumps between the prongs of the plug, the lamps of the sockets glow, and the cable reel turns slowly.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave, turns = SceneTools.wave, SceneTools.turns
local halo, motes = SceneTools.halo, SceneTools.motes
local function at(x: number, y: number, z: number): { number }
	return { x, z * 0.98, -y * 0.98 }
end
local BOW = at(0, 10.1, 0)

local sparks = motes(BOW, "warm", 12, { 2, 4 }, 70, "Front", { 0, -5, 0 })
sparks.lasts, sparks.size = { 0.3, 0.6 }, { 0.4, 0.15 }

local scene = SceneTools.scene(
	"SalvageRepairBeam",
	{ hot = { 224, 240, 255 }, warm = { 110, 180, 255 }, core = { 30, 130, 255 }, green = { 80, 255, 130 } },
	function(_, now)
		return 0, 0, 0, -turns(now, 3), 0, 0
	end,
	function(now)
		return 0.9 + 0.09 * wave(now, 113) + 0.06 * wave(now, 269, 1)
	end
)
scene.bones = { Reel = { at = at(0, -5.55, 0) } }
scene.meshes = { ["Body_Primary.HaloA"] = "Reel" }
scene.air = {
	halo(BOW, "core", 4.2, 0.45),
	halo(BOW, "hot", 1.3, 0.35),
	halo(at(0, 9.6, 0.8), "warm", 1.2, 0.2),
	halo(at(0, 9.6, -0.8), "warm", 1.2, 0.2),
	sparks,
	halo(at(1.7, 0.75, -1.55), "core", 1.5, 0.3),
	halo(at(1.7, 2.2, -1.55), "green", 1.5, 0.35),
	halo(at(1.7, 3.65, -1.55), "core", 1.5, 0.3),
}
-- The arc: a soft broad bow, and jagged threads that take turns.
local arcs: { ShowpieceKit.Band } = {}
scene.bands = arcs
local from, to = at(0, 9.65, 0.8), at(0, 9.65, -0.8)
for i, wide in { 0.75, 0.22 } do
	table.insert(arcs, {
		name = "Arc",
		color = if i == 1 then "core" else "hot",
		from = from,
		to = to,
		out = { 0, -0.2, -1.4 },
		into = { 0, -0.2, 1.4 },
		wide = { wide, wide },
		clear = { 0.08, 0.08 },
		dots = 1,
		runs = 0,
		bright = if i == 1 then 2 else 3.5,
		shines = 0.7,
		light = true,
	})
end
-- Each thread is a row of short straight pieces from one prong to the other, by way of these spots.
for turn, spots in
	{
		{ at(0.5, 10.5, 0.55), at(-0.3, 10.1, 0.15), at(0.4, 11.0, -0.35) },
		{ at(-0.55, 10.2, 0.7), at(0.2, 10.9, 0.05), at(-0.4, 10.2, -0.6) },
		{ at(0.2, 9.9, 0.2), at(-0.45, 10.5, -0.1), at(0.45, 10.0, -0.45) },
	}
do
	local path = { from, spots[1], spots[2], spots[3], to }
	for i = 1, #path - 1 do
		local p, q = path[i], path[i + 1]
		local way = { q[1] - p[1], q[2] - p[2], q[3] - p[3] }
		table.insert(arcs, {
			name = "Thread",
			color = "hot",
			from = p,
			to = q,
			out = way,
			into = way,
			wide = { 0.11, 0.11 },
			clear = { 0.05, 0.05 },
			dots = 1,
			runs = 0,
			bright = 3.5,
			shines = 0.7,
			isOut = function(now: number): boolean
				return (math.floor(now * 8) + turn) % 3 ~= 0
			end,
		})
	end
end
scene.lamps = { { at = at(2, 9, -0.2), color = "core", reach = 12, bright = 3, beats = true } }
return scene
