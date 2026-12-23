--!strict
-- Field Medic: three vials of glowing serum stand in a ring, the plunger creeps forward and eases back, and a drop swells on the
-- point of the needle and falls.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave = SceneTools.wave
local halo, motes = SceneTools.halo, SceneTools.motes
local function at(x: number, y: number, z: number): { number }
	return { x * 0.995, z * 0.991, -y * 1 }
end

local scene = SceneTools.scene(
	"MilitaryRepairBeam",
	{ hot = { 214, 255, 244 }, warm = { 110, 240, 224 }, core = { 30, 220, 200 } },
	function(_, now)
		return 0, 0, -0.3 * (1 - math.cos(SceneTools.turns(now, 16))), 0, 0, 0
	end,
	function(now)
		return 0.92 + 0.1 * wave(now, 24) + 0.03 * wave(now, 101, 1)
	end
)
scene.bones = { Plunger = { at = at(0, -8.9, 0) } }
scene.meshes = { ["Body_Primary.Slide"] = "Plunger" }

local drop = halo(at(0, 10.05, -0.3), "warm", 0.75, 0.05)
drop.name = "Drop"
local fall = motes(at(0, 9.95, -0.5), "warm", 0.45, { 0.2, 0.2 }, 0, "Bottom", { 0, -9, 0 })
fall.name, fall.size, fall.lasts, fall.clear = "Fall", { 0.45, 0.7 }, { 0.85, 0.85 }, 0
fall.covers = true
local give = motes(at(0, 10.3, 0), "warm", 7, { 0.8, 1.6 }, 34, "Front")
give.size, give.lasts = { 0.55, 0.15 }, { 1.6, 2.4 }
give.light = true
scene.air = {
	halo(at(0, 10.1, 0), "core", 2.6, 0.4),
	halo(at(0, 10.1, 0), "hot", 0.8, 0.15),
	drop,
	fall,
	give,
	halo(at(3.5, -7, -2), "core", 2.6, 0.72),
}
-- Each vial has a soft light before it, and small bubbles climb in it.
for i, z in { 0, 2.1, -2.1 } do
	local x = if i == 1 then 3.6 else -1.2
	table.insert(scene.air, halo(at(x, 0.2, z), "core", 3, 0.8))
	local bubbles = motes(at(if i == 1 then 3.45 else -1.1, -0.9, z * 1.05), "hot", 1.2, { 0.5, 0.8 }, 6, "Front")
	bubbles.name, bubbles.size, bubbles.lasts = "Bubbles", { 0.2, 0.3 }, { 2, 2.6 }
	table.insert(scene.air, bubbles)
end
local lines = {}
scene.lines = lines
local bands: { ShowpieceKit.Band } = {}
scene.bands = bands
-- Rings of light that leave the needle, each wider and fainter than the one before.
for k, step in { { 0.8, 0.55, 0.35 }, { 1.9, 0.95, 0.6 } } do
	local y, r, clear = 9.98 + step[1], step[2], step[3]
	for i = 0, 3 do
		local a, b = i * math.pi / 2, (i + 1) * math.pi / 2
		local far = r * 0.552
		table.insert(bands, {
			name = "Ring",
			color = "core",
			from = at(math.cos(a) * r, y, math.sin(a) * r),
			to = at(math.cos(b) * r, y, math.sin(b) * r),
			out = at(-math.sin(a) * far, 0, math.cos(a) * far),
			into = at(-math.sin(b) * far, 0, math.cos(b) * far),
			wide = { 0.12, 0.12 },
			clear = { clear, clear },
			dots = 1,
			runs = 0,
			bright = 2,
			shines = 0.8,
			light = k == 1,
		})
	end
end
scene.lamps = {
	{ at = at(3.8, 0.6, 1), color = "core", reach = 11, bright = 2, beats = true },
	{ at = at(0, 10.4, 0), color = "warm", reach = 6, bright = 2, beats = true },
}
return scene
