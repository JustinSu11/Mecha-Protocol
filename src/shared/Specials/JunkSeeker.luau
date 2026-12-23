--!strict
-- Mosquito: violet tubes in the bug zapper, arcs that zap out to its wire cage, and a charged needle. The fan and the coil of darts
-- turn slowly.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave, turns = SceneTools.wave, SceneTools.turns
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs
-- A spot of the Blender script, in the scene.
local function at(x: number, y: number, z: number): { number }
	return { x * 0.961, z * 0.961, -y * 0.961 }
end
local EYE = at(2.25, 4.45, 0.55)
local TIP = at(0, 10, 1.32)

local sparks = motes(EYE, "warm", 6, { 1.5, 3 }, 180, "Top", { 0, -2, 0 })
sparks.lasts = { 0.4, 0.7 }

local scene = SceneTools.scene(
	"JunkSeeker",
	{ hot = { 232, 220, 255 }, warm = { 170, 120, 255 }, core = { 120, 70, 255 }, smoke = { 112, 140, 200 } },
	function(name, now)
		if name == "Fan" then
			return 0, 0, 0, turns(now, 3), 0, 0
		end
		return 0, 0, 0, 0, 0, -turns(now, 2)
	end,
	function(now)
		return 0.86 + 0.14 * wave(now, 97) + 0.1 * wave(now, 239, 1)
	end
)
scene.bones = { Fan = { at = at(0, -5.5, -1) }, Coil = { at = at(0.1, 0.55, -1.75) } }
scene.meshes = { ["Body_Detail.LampA"] = "Fan", ["Body_Detail.LampB"] = "Coil" }
scene.air = {
	halo(EYE, "core", 7, 0.55),
	halo(EYE, "warm", 2.4, 0.45),
	halo(TIP, "warm", 2.2, 0.3),
	halo(TIP, "hot", 0.8, 0.1),
	sparks,
	puffs("Smoke", at(0.67, -10, 3.4), "smoke", 4, { 0.6, 2.8 }, 0.55, { 0.8, 1.4 }, 14, "Back", { 0, 0.5, 0 }),
}
scene.lamps = { { at = at(3.9, 4.45, 0.55), color = "core", reach = 14, bright = 3, beats = true } }

-- Four zaps from a tube to the wire cage around it. Each one has a bend in it, and they take turns.
local zaps: { ShowpieceKit.Band } = {}
scene.bands = zaps
for i, way in { { 0.4, 0.8 }, { 1.9, -0.4 }, { 3.6, 0.2 }, { 5.3, -1 } } do
	local a, h = way[1], way[2]
	local function spot(around: number, r: number, z: number): { number }
		return at(2.25 + math.cos(around) * r, 4.45 + math.sin(around) * r, 0.55 + z)
	end
	local from = spot(a, 0.75, h * 0.3)
	local bend = spot(a + 0.55, 1.45, h * 0.9)
	local to = spot(a - 0.1, 2.2, h * 1.5)
	local function isOn(now: number): boolean
		return (now * 1.2 + i * 0.27) % 1 < 0.4
	end
	for part, ends in { { from, bend }, { bend, to } } do
		local p, q = ends[1], ends[2]
		local lean = if part == 1 then 1 else -1
		local mid = { q[1] - p[1], q[2] - p[2] + lean * 0.9, q[3] - p[3] }
		for layer, wide in { 0.42, 0.13 } do
			table.insert(zaps, {
				name = "Zap",
				color = if layer == 1 then "core" else "hot",
				from = p,
				to = q,
				out = mid,
				into = { (q[1] - p[1]) * 0.6, (q[2] - p[2]) * 0.6 - lean * 0.7, (q[3] - p[3]) * 0.6 },
				wide = { wide, wide * 0.6 },
				clear = { 0.05, 0.25 },
				dots = 1,
				runs = 0,
				bright = 3,
				shines = 0.7,
				isOut = isOn,
				light = layer == 2,
			})
		end
	end
end
return scene
