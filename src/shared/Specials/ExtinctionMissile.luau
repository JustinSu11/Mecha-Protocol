--!strict
-- No Escape: green gas burns in the crater behind the missile, its tongues climb the three terraces, and the crater's own slabs
-- breathe in and out. Ribbons of pale light wind from the vent around the missile.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave = SceneTools.wave
-- The crater's axis runs along x, this far behind the middle of the part.
local BACK = 1.2
-- A point of a ring of the crater: around by `a`, `k` of the way out, at the depth x.
local function crater(a: number, k: number, x: number): { number }
	return { x, 4.55 * k * math.sin(a), BACK - 6.5 * k * math.cos(a) }
end

local scene = SceneTools.scene(
	"ExtinctionMissile",
	{ hot = { 214, 255, 222 }, warm = { 120, 255, 150 }, core = { 40, 220, 100 }, smoke = { 60, 92, 76 } },
	function(name, now)
		local side = if name == "HaloA" then 1 else -1
		return 0.24 * side * wave(now, 14), 0, 0, 0.035 * side * wave(now, 11, 1), 0, 0
	end,
	function(now)
		return 0.92 + 0.1 * wave(now, 21) + 0.05 * wave(now, 97, 1)
	end
)
scene.bones = { HaloA = { at = { 0, 0, BACK } }, HaloB = { at = { 0, 0, BACK } } }
scene.meshes = { ["Body_Hardware.HaloA"] = "HaloA", ["Body_Hardware.HaloB"] = "HaloB" }

-- The tongues of fire: each stands on a burner and leans up and out of the crater.
local lines: { ShowpieceKit.Line } = {}
scene.lines = lines
local function tongues(k: number, x: number, count: number, off: number, long: number, lit: boolean)
	for i = 0, count - 1 do
		local a = 2 * math.pi * (i + off) / count
		local at = crater(a, k - 0.03, x + 0.3)
		local much = long * (0.75 + 0.5 * ((i * 7) % 5) / 4)
		local to = { at[1] + 0.42 * much, at[2] + 0.85 * much, at[3] + 0.15 * much * math.cos(a) }
		table.insert(lines, {
			from = at,
			to = to,
			color = if i % 3 == 0 then "warm" else "core",
			wide = 0.85,
			spreads = 0.08,
			bright = 1.5,
			clear = { 0.12, 1 },
			streaks = 0.7,
			speed = 3 + i % 3,
			picture = "Puff",
			light = lit and i % 3 == 0,
		})
	end
end
tongues(0.775, -1.0, 11, 0.1, 2.6, true)
tongues(0.55, -2.35, 8, 0.4, 2.8, false)
tongues(0.29, -3.2, 5, 0.2, 2.8, false)

-- Three ribbons of pale light that wind up out of the vent and around the missile.
local bands: { ShowpieceKit.Band } = {}
scene.bands = bands
for ribbon = 0, 2 do
	local function at(v: number): { number }
		local a = ribbon * 2 * math.pi / 3 + v * 5.5
		local r = 2.0 + 2.0 * math.sin(math.pi * v)
		return { -2.8 + 8.0 * v, r * math.sin(a), BACK - 1.4 * r * math.cos(a) }
	end
	for i = 0, 4 do
		local v0, v1 = i / 5, (i + 1) / 5
		local a, b = at(v0), at(v1)
		local function pull(v: number): { number }
			local p, q = at(v - 0.02), at(v + 0.02)
			local k = (v1 - v0) / 3 / 0.04
			return { (q[1] - p[1]) * k, (q[2] - p[2]) * k, (q[3] - p[3]) * k }
		end
		local wide0, wide1 = 0.06 + 0.06 * i, 0.12 + 0.06 * i
		table.insert(bands, {
			name = "Soul",
			color = "hot",
			from = a,
			to = b,
			out = pull(v0),
			into = pull(v1),
			wide = { wide0, wide1 },
			clear = { if i == 0 then 1 else 0.25, if i == 4 then 0.9 else 0.25 },
			dots = 1,
			runs = 0,
			bright = 1.6,
			shines = 1,
			light = ribbon == 0,
		})
	end
end

local VENT = { -3.0, 0, BACK }
local embers = SceneTools.motes(VENT, "warm", 3.5, { 1.5, 3 }, 50, "Top", { 1.6, 0, 0 })
embers.size = { 0.5, 0.15 }
embers.lasts = { 2.2, 3.2 }
scene.air = {
	SceneTools.halo(VENT, "core", 6.5, 0.35),
	SceneTools.halo(VENT, "hot", 2.2, 0.2),
	SceneTools.halo({ -1.8, 2.2, BACK }, "core", 3.2, 0.62),
	SceneTools.halo({ -1.8, -2.2, BACK }, "core", 3.2, 0.62),
	embers,
	SceneTools.puffs("Haze", { -2.2, 0, BACK }, "core", 2, { 2, 4.5 }, 0.82, { 0.5, 1 }, 40, "Top", { 0.8, 0, 0 }),
	SceneTools.puffs("Smoke", { -0.5, 4, BACK }, "smoke", 1.5, { 1.4, 3.6 }, 0.72, { 0.8, 1.4 }, 30, "Top"),
}
-- The tips of the four tail fins.
for i = 0, 3 do
	local a = math.pi / 4 + i * math.pi / 2
	table.insert(scene.air, SceneTools.halo({ 3.7 + math.cos(a) * 4.7, math.sin(a) * 4.7, 11.6 }, "core", 1, 0.35))
end
scene.lamps = {
	{ at = { -0.8, 0, BACK }, color = "core", reach = 14, bright = 4, beats = true },
	-- Between the crater and the missile, so that the green falls on the missile's belly.
	{ at = { 1.7, 0, BACK }, color = "warm", reach = 6, bright = 2.2, beats = true },
}
return scene
