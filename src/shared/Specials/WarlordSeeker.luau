--!strict
-- Bounty Hunter: the amber needle of the compass hunts, the big chain reel winds, indigo smoke lies around both reels, two amber
-- ship lamps burn, and a charge crackles along the harpoon in the barrel.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave, turns = SceneTools.wave, SceneTools.turns
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs
local function at(x: number, y: number, z: number): { number }
	return { x * 0.995, z * 0.997, -y * 0.997 }
end

local scene = SceneTools.scene(
	"WarlordSeeker",
	{ hot = { 255, 238, 204 }, warm = { 255, 170, 30 }, core = { 92, 88, 255 }, smoke = { 70, 50, 168 } },
	function(name, now)
		if name == "LampA" then
			return 0, 0, 0, 0.55 * wave(now, 5) + 0.16 * wave(now, 11, 1), 0, 0
		end
		return 0, 0, 0, turns(now, 4), 0, 0
	end,
	function(now)
		return 0.86 + 0.1 * wave(now, 31) + 0.04 * wave(now, 127, 1)
	end
)
local NEEDLE, REEL, TAIL = at(2.96, -1.35, 0.55), at(0, -4.3, -2.2), at(0, -8.2, -0.6)
scene.bones = { LampA = { at = NEEDLE }, LampB = { at = REEL } }
scene.meshes = { ["Body_Accent.LampA"] = "LampA", ["Body_Primary.LampB"] = "LampB" }

local wisps = motes(at(0, -5.6, -2), "core", 2.4, { 0.6, 1.4 }, 180, "Top")
wisps.size = { 0.34, 0.15 }
scene.air = {
	puffs("Smoke", at(0.2, -4.3, -2.9), "smoke", 2.8, { 2, 4.4 }, 0.5, { 0.4, 0.9 }, 80, "Bottom"),
	puffs("Smoke", at(0.2, -8, -1.6), "smoke", 2.2, { 1.6, 3.6 }, 0.55, { 0.4, 0.9 }, 80, "Bottom"),
	halo(at(0, -4.3, -2.4), "core", 4.6, 0.7),
	wisps,
	halo(at(3.15, -1.35, 0.55), "warm", 1.5, 0.45, "LampA"),
	halo(at(3.2, -0.35, 0.55), "warm", 1, 0.2, "LampA"),
	halo(at(0, -6.9, 2.67), "warm", 3, 0.3),
	halo(at(0, -6.9, 2.67), "hot", 0.7, 0.3),
	halo(at(2.3, 6.7, -2), "warm", 3, 0.3),
	halo(at(2.3, 6.7, -2), "hot", 0.7, 0.3),
	halo(at(0, 9.9, 0.85), "core", 1.8, 0.35),
}
-- The charge on the harpoon head has two shapes and jumps between them.
local bands: { ShowpieceKit.Band } = {}
scene.bands = bands
for shape = 0, 1 do
	local side = if shape == 0 then 1 else -1
	local points = { at(0, 7.4, 0.85), at(0.4 * side, 8.2, 1.35), at(-0.35 * side, 9.1, 0.4), at(0, 10, 0.85) }
	for i = 1, #points - 1 do
		local a, b = points[i], points[i + 1]
		local way = { (b[1] - a[1]) / 3, (b[2] - a[2]) / 3, (b[3] - a[3]) / 3 }
		table.insert(bands, {
			name = "Crackle",
			color = "core",
			from = a,
			to = b,
			out = way,
			into = way,
			wide = { 0.22, 0.22 },
			clear = { 0.05, 0.05 },
			dots = 1,
			runs = 0,
			bright = 2.4,
			shines = 0.4,
			light = true,
			isOut = function(now: number): boolean
				return math.floor(now * 8) % 2 == shape
			end,
		})
	end
end
-- Indigo coils drift around the reels.
local function coil(spot: { number }, radius: number, turn: number): ShowpieceKit.Ring
	return {
		at = spot,
		lean = { 0.12, 0.1 },
		color = "core",
		radius = radius,
		wide = 0.4,
		streaks = 2,
		turns = turn,
		bright = 2,
		clear = 0.25,
		flat = true,
		light = true,
	}
end
scene.rings = { coil(REEL, 2.2, 0.2), coil(TAIL, 1.9, -0.17) }
scene.lamps = {
	{ at = at(4.4, -1.35, 0.55), color = "warm", reach = 8, bright = 1.4, beats = true },
	{ at = at(2, -6, -2.6), color = "core", reach = 12, bright = 3, beats = true },
}
return scene
