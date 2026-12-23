--!strict
-- Lazarus: a phoenix sleeps in an egg of rose light, and its heart beats slowly. The broken shell breathes around it, its train
-- sways behind like the tail of a comet, and warm embers drift back along it.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave = SceneTools.wave

local scene = SceneTools.scene(
	"ForbiddenRepairBeam",
	{ hot = { 255, 214, 222 }, warm = { 255, 140, 120 }, core = { 255, 63, 134 }, gold = { 255, 190, 100 } },
	-- The shell breathes along the gun, and the veil turns a little around it.
	function(name, now)
		if name == "HaloA" then
			return 0, 0, 0.36 * wave(now, 11), 0, 0, 0
		end
		return 0, 0, 0, 0, 0, 0.05 * wave(now, 8, 1)
	end,
	-- Two soft beats, then rest.
	function(now)
		local beat = math.max(0, wave(now, 66)) ^ 6 + 0.5 * math.max(0, wave(now, 66, -1.4)) ^ 6
		return 0.82 + 0.3 * math.min(beat, 1)
	end
)
scene.bones = { HaloA = { at = { 0, 0, -3 } }, HaloB = { at = { 0, 0, 1 } } }
scene.meshes = { ["Body_Primary.HaloA"] = "HaloA", ["Body_Secondary.HaloB"] = "HaloB" }

local embers = SceneTools.motes({ 0, 0, 7 }, "warm", 5, { 1.2, 3.4 }, 40, "Back")
embers.size = { 0.45, 0.1 }
embers.lasts = { 2.5, 3.5 }
local breath = SceneTools.motes({ 0, 0, -10 }, "hot", 5, { 1.5, 2.5 }, 14, "Front")
breath.size = { 0.4, 0.12 }
breath.lasts = { 1, 1.6 }
scene.air = {
	-- Soft around the egg, on the mech's side of it.
	SceneTools.halo({ -1.6, 0, -3 }, "core", 10, 0.72),
	-- The light that streams out of the break, and the heart at the tip.
	SceneTools.halo({ 0, 0, -5.8 }, "core", 4.5, 0.6),
	SceneTools.halo({ 0, 0, -9 }, "core", 2.8, 0.45),
	SceneTools.halo({ 0, 0, -9.1 }, "hot", 1.2, 0.2),
	embers,
	breath,
}
for i, at in { { 1.6, 3.4, -1 }, { 3.4, -2.2, -5 }, { -1.5, -3.6, 2 }, { 2, 2.6, -6 }, { 1.6, -1, -9.4 } } do
	local glint = SceneTools.halo(at, "gold", 1.1, 0.5)
	glint.light = i < 3
	table.insert(scene.air, glint)
end

-- The light streams out of the break in the shell, between the claws.
local lines: { ShowpieceKit.Line } = {}
scene.lines = lines
for i = 0, 5 do
	local a = math.pi * (i + 0.5) / 3
	local x, y = math.cos(a), math.sin(a)
	local color = if i % 2 == 0 then "core" else "warm"
	local ray = SceneTools.ray({ 1.6 * x, 1.6 * y, -5.2 }, { 3.4 * x, 3.4 * y, -9.6 }, color, 0.8, 0.5, 1.2)
	ray.light = i % 3 == 0
	table.insert(lines, ray)
end
scene.lamps = {
	{ at = { 4.6, 1, -3 }, color = "core", reach = 10, bright = 1.8, beats = true },
	{ at = { 0, 0, -9.6 }, color = "warm", reach = 6, bright = 1.8, beats = true },
}
return scene
