--!strict
-- Pigeon: pink light falls from under its four ducts and from its two parcel signs, rings of light hang under the bag, and the
-- camera looks slowly from side to side with its scan cone. Streaks turn inside the ducts.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave = SceneTools.wave
-- The camera turns about here.
local CAM = { 0, -3.8, -1.75 }

local scene = SceneTools.scene(
	"StreetDrone",
	{ hot = { 255, 210, 236 }, warm = { 255, 92, 184 }, core = { 255, 30, 150 } },
	function(_, now)
		return 0, 0, 0, 0, 0.34 * wave(now, 7) + 0.08 * wave(now, 19, 1), 0
	end,
	function(now)
		return 0.9 + 0.1 * wave(now, 59)
	end
)
scene.bones = { HaloA = { at = CAM } }
scene.meshes = { ["Body_Secondary.HaloA"] = "HaloA" }
local air: { ShowpieceKit.Air } = {
	SceneTools.halo({ 0, -5.6, 0 }, "core", 8, 0.6),
	SceneTools.halo({ 0, 2.6, 0.15 }, "core", 4, 0.82),
	SceneTools.halo({ 0, -4.45, 1.25 }, "core", 3.4, 0.82),
	SceneTools.motes({ 0, -5.2, 0 }, "warm", 2, { 0.8, 1.8 }, 60, "Bottom"),
}
local lens = SceneTools.halo({ 0, -4.9, -3.3 }, "hot", 1, 0.3)
lens.on = "HaloA"
table.insert(air, lens)
table.insert(air, SceneTools.halo({ 0, -1.65, -5.95 }, "warm", 0.9, 0.2))
local rings: { ShowpieceKit.Ring } = {}
local lines: { ShowpieceKit.Line } = {}
for i, duct in { { 3.8, -3.6 }, { -3.8, -3.6 }, { -3.8, 3.6 }, { 3.8, 3.6 } } do
	local x, z = duct[1], duct[2]
	table.insert(rings, {
		at = { x, 1, z },
		lean = { 0, 0 },
		color = "hot",
		radius = 1.15,
		wide = 0.3,
		streaks = 3,
		turns = if i % 2 == 0 then 1.2 else -1.2,
		bright = 1,
		clear = 0.55,
		flat = true,
		light = i < 3,
	})
	table.insert(air, SceneTools.halo({ x, -0.2, z }, "core", 3.2, 0.66))
	table.insert(lines, SceneTools.ray({ x, 0, z }, { x, -5, z }, "core", 2.6, 0.68))
end
-- Two rings of light that hang under the bag.
for i, ring in { { -6.3, 1.6 }, { -7.4, 2.7 } } do
	table.insert(rings, {
		at = { 0, ring[1], 0 },
		lean = { 0, 0 },
		color = "warm",
		radius = ring[2],
		wide = 0.16,
		streaks = 1,
		turns = 0.3,
		bright = 2,
		clear = 0.2 + 0.2 * i,
		flat = true,
		light = i == 1,
	})
end
scene.air = air
scene.rings = rings
scene.lines = lines
-- The scan beam: a row of soft lights on the camera that grow and get fainter, so that its end fades to nothing.
for i = 1, 7 do
	local far = (i - 1) / 6
	local spot =
		SceneTools.halo({ 0, -5 - 1.2 * far, -3.7 - 5.8 * far }, "warm", 2.3 + 1.7 * far, 0.66 + 0.3 * far, "HaloA")
	table.insert(air, spot)
end
scene.lamps = {
	{ at = { 0, -6, 0 }, color = "core", reach = 14, bright = 4, beats = true, to = "Bottom" },
	{ at = { 0, 3.6, 0 }, color = "warm", reach = 7, bright = 1.5, beats = true },
}
return scene
