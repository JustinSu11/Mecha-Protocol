--!strict
-- Thunderbird: wings of lightning branch off the two rods on its shoulders and beat slowly with them, and a storm sits in the
-- glass ball at its nose with arcs that jump to the glass.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave = SceneTools.wave
local BALL = { 0, -0.15, -2.11 }
local RADIUS = 1.85

local scene = SceneTools.scene(
	"ColossusDrone",
	{ hot = { 214, 236, 255 }, warm = { 112, 168, 255 }, core = { 36, 92, 255 } },
	function(name, now)
		local side = if name == "HaloA" then 1 else -1
		return 0, 0, 0, 0, 0, side * 0.1 * wave(now, 19)
	end,
	function(now)
		return 0.88 + 0.09 * wave(now, 67) + 0.07 * wave(now, 173, 1)
	end
)
scene.bones = { HaloA = { at = { 3.86, 1.14, 0.54 } }, HaloB = { at = { -3.86, 1.14, 0.54 } } }
scene.meshes = { ["Body_Primary.HaloA"] = "HaloA", ["Body_Primary.HaloB"] = "HaloB" }
scene.glass = { at = BALL, radius = RADIUS, color = "core", clear = 0.78 }

local bands: { ShowpieceKit.Band } = {}
-- A straight piece of a bolt. A little longer than the way, so the soft ends of the pieces close up.
local function bolt(
	a: { number },
	b: { number },
	color: string,
	wide: number,
	on: string?,
	group: number,
	light: boolean
)
	local way = { b[1] - a[1], b[2] - a[2], b[3] - a[3] }
	table.insert(bands, {
		name = "Bolt",
		color = color,
		from = { a[1] - way[1] * 0.1, a[2] - way[2] * 0.1, a[3] - way[3] * 0.1 },
		to = { b[1] + way[1] * 0.1, b[2] + way[2] * 0.1, b[3] + way[3] * 0.1 },
		out = way,
		into = way,
		wide = { wide, wide * 0.75 },
		clear = { 0, 0 },
		dots = 1,
		runs = 0,
		bright = 2.4,
		shines = 0.6,
		on = on,
		-- The thick bolts stay, and the thin forks and the web crackle.
		isOut = if group > 0
			then function(now: number): boolean
				return wave(now, 137, group * 2.4) > -0.25
			end
			else nil,
		light = light,
	})
end
-- Where each branch of the right wing leaves the rod and where it ends.
local BRANCHES = {
	{ { 4.44, -2.6, 2.26 }, { 7.2, -4.2, 2.2 } },
	{ { 5.31, -1.7, 2.45 }, { 9.4, -2.7, 2.4 } },
	{ { 5.72, -0.4, 2.5 }, { 10.6, -0.5, 2.5 } },
	{ { 5.75, 1.6, 2.45 }, { 10.5, 2.3, 2.3 } },
	{ { 5.7, 3.55, 1.6 }, { 8.8, 5.2, 1.6 } },
}
-- How far each joint of a branch is off the straight way, up and down.
local KINKS = { 0.75, -0.3, 0.6, -0.65, 0.35, 0.5, -0.7, 0.3, -0.5, 0.65 }
for w, side in { 1, -1 } do
	local bone = if w == 1 then "HaloA" else "HaloB"
	local before: { number }? = nil
	for i, branch in BRANCHES do
		local a, e = branch[1], branch[2]
		local function along(t: number, kink: number): { number }
			return {
				side * (a[1] + (e[1] - a[1]) * t),
				a[2] + (e[2] - a[2]) * t + kink,
				a[3] + (e[3] - a[3]) * t + kink * 0.25,
			}
		end
		local function off(step: number): number
			return KINKS[(i * 3 + step + w) % #KINKS + 1]
		end
		local turn = if (i + w) % 2 == 0 then 1 else -1
		local one, two, three = along(0.22, off(1)), along(0.45, -off(2)), along(0.72, off(3) * 1.2)
		local tip = along(1, off(4) * 0.5)
		bolt(along(0, 0), one, "hot", 0.42, bone, 0, i == 1 or i == 3)
		bolt(one, two, "hot", 0.32, bone, 0, i == 1 or i == 3)
		bolt(two, three, "warm", 0.24, bone, 0, false)
		bolt(three, tip, "warm", 0.15, bone, 0, false)
		-- The blue light around every other branch.
		local haze: ShowpieceKit.Band = {
			name = "Haze",
			color = "core",
			from = along(0, 0),
			to = tip,
			out = { side * 1, 0.6, 0 },
			into = { side * 1, -0.6, 0 },
			wide = { 0.9, 1.7 },
			clear = { 0.55, 0.75 },
			dots = 1,
			runs = 0,
			bright = 1.5,
			shines = 0.5,
			on = bone,
		}
		if i % 2 == 1 then
			table.insert(bands, haze)
		end
		bolt(two, along(0.68, 1.35 * turn), "warm", 0.11, bone, 1 + i % 2, false)
		bolt(three, along(0.95, -1.1 * turn), "warm", 0.09, bone, 2 - i % 2, false)
		-- The web between this branch and the one above it gives the wing its edge.
		local edge = along(0.82, off(5) * 0.5)
		if before then
			local middle = {
				(before[1] + edge[1]) / 2 + side * 0.8,
				(before[2] + edge[2]) / 2 + off(6) * 0.6,
				(before[3] + edge[3]) / 2,
			}
			bolt(before, middle, "core", 0.09, bone, 1 + i % 2, false)
			bolt(middle, edge, "core", 0.09, bone, 1 + i % 2, false)
		end
		before = edge
	end
	-- The soft light of the whole wing.
	for i, spot in { { 7.4, -2 }, { 7.8, 1.8 } } do
		local glow = SceneTools.halo({ side * spot[1], spot[2], 2.3 }, "core", 6, 0.78)
		glow.on = bone
		glow.light = i == 1
		table.insert(scene.air, glow)
	end
end
-- Arcs that jump from the storm to the glass.
for i, way in { { 0.8, 0.5, -0.3 }, { -0.7, 0.2, -0.7 }, { 0.2, -0.85, -0.5 }, { -0.3, 0.8, 0.5 }, { 0.6, -0.3, 0.7 } } do
	local x, y, z = way[1], way[2], way[3]
	local from = { BALL[1] + z * 1.45, BALL[2] + x * 1.45, BALL[3] + y * 1.45 }
	local to = { BALL[1] + x * RADIUS, BALL[2] + y * RADIUS, BALL[3] + z * RADIUS }
	bolt(from, to, "hot", 0.14, nil, i, i == 1)
end
scene.bands = bands
table.insert(scene.air, SceneTools.halo(BALL, "core", 6, 0.75))
table.insert(scene.air, SceneTools.motes(BALL, "warm", 5, { 0.5, 1 }, 180, "Top"))
table.insert(scene.air, SceneTools.motes({ 0, 3.5, 0 }, "hot", 4, { 1, 2.4 }, 180, "Top"))
scene.lamps = {
	{ at = BALL, color = "warm", reach = 15, bright = 4, beats = true },
	{ at = { 6, 0, 2.4 }, color = "core", reach = 11, bright = 2.5, beats = true },
	{ at = { -6, 0, 2.4 }, color = "core", reach = 11, bright = 2.5, beats = true },
}
return scene
