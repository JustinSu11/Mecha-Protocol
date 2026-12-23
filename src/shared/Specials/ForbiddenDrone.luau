--!strict
-- Familiar: a cat of black smoke sleeps in a lantern of green light, and its tail sways out of the little door. Small stars drift
-- on wide, slow orbits around the moon, and moonlight stands on the moon's back.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave = SceneTools.wave
-- The sill of the little door, where the tail hangs out.
local DOOR = { 1.99, -2.01, -2.19 }

local scene = SceneTools.scene(
	"ForbiddenDrone",
	{ hot = { 214, 255, 190 }, warm = { 140, 240, 90 }, core = { 60, 200, 60 }, smoke = { 20, 40, 28 } },
	-- The tail turns around the sill.
	function(_, now)
		return 0, 0, 0, 0.07 * wave(now, 13, 1), 0.18 * wave(now, 17), 0.09 * wave(now, 17, 1.3)
	end,
	function(now)
		return 0.9 + 0.08 * wave(now, 19) + 0.03 * wave(now, 71, 1)
	end
)
scene.bones = { HaloA = { at = DOOR } }
scene.meshes = { ["Body_Secondary.HaloA"] = "HaloA" }

local stars = SceneTools.motes({ 0, 0, 0 }, "hot", 4, { 1.6, 2.4 }, 180, "Front")
stars.size = { 0.45, 0.15 }
stars.lasts = { 3, 4 }
local mist = SceneTools.puffs("Mist", { 0, -5, 0 }, "smoke", 1.6, { 1.4, 3.6 }, 0.7, { 0.4, 1 }, 70, "Bottom")
scene.air = {
	-- Behind the cat, seen from the front.
	SceneTools.halo({ -1.7, -0.8, 0.3 }, "core", 3.8, 0.5),
	SceneTools.halo({ 0, 0, 0 }, "core", 14, 0.82),
	SceneTools.halo({ 0, -4.05, -6 }, "hot", 1.2, 0.2),
	stars,
	mist,
}
-- The stars that hang around the moon glint.
for i, at in { { 2.6, 2.6, -4.6 }, { -3.8, 2.1, 3.2 }, { 3.9, 3.9, 2.6 }, { 2.4, -3.7, 4.4 }, { -2.9, 3, -3.9 } } do
	local glint = SceneTools.halo(at, "warm", 1.4, 0.5)
	glint.light = i < 3
	table.insert(scene.air, glint)
end

-- Two wide orbits of light, each of four quarters. Their dots creep round.
local bands: { ShowpieceKit.Band } = {}
scene.bands = bands
for k, orbit in { { 6.9, 0.28, 0.8 }, { 7.6, -0.34, -1.2 } } do
	local r, lean, height = orbit[1], orbit[2], orbit[3]
	local function at(a: number): { number }
		local x, z = r * math.cos(a), r * math.sin(a)
		return { x, height + x * math.sin(lean) - 0.18 * z, z }
	end
	local function along(a: number): { number }
		local pull = r * 4 / 3 * math.tan(math.pi / 8)
		local x, z = -math.sin(a) * pull, math.cos(a) * pull
		return { x, x * math.sin(lean) - 0.18 * z, z }
	end
	for quarter = 0, 3 do
		local from, to = quarter * math.pi / 2, (quarter + 1) * math.pi / 2
		table.insert(bands, {
			name = "Orbit",
			color = "warm",
			from = at(from),
			to = at(to),
			out = along(from),
			into = along(to),
			wide = { 0.12, 0.12 },
			clear = { 0.4, 0.4 },
			dots = 2,
			runs = if k == 1 then 0.25 else -0.2,
			bright = 1.8,
			shines = 1,
			light = k == 1,
		})
	end
end
scene.lamps = {
	-- Low over the cat's back.
	{ at = { -0.6, 0.9, -0.2 }, color = "core", reach = 9, bright = 2.6, beats = true },
	-- Behind the moon.
	{ at = { 0, 1, 7.4 }, color = "warm", reach = 7, bright = 2.2, beats = true },
}
return scene
