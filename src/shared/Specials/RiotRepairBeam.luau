--!strict
-- First Responder: a heart line of light runs between the two paddles, which ease apart and close with each beat, and the red and
-- blue lamps of the light bars blink in turn.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave, turns = SceneTools.wave, SceneTools.turns
local halo, motes = SceneTools.halo, SceneTools.motes
local function at(x: number, y: number, z: number): { number }
	return { x, z, -y }
end
local BEATS = 96
-- From 0 at rest to 1 in the middle of a beat.
local function beat(now: number): number
	return math.max(0, math.cos(turns(now, BEATS))) ^ 4
end
local MIDDLE = at(0, 7.9, 0)

local sparks = motes(MIDDLE, "warm", 6, { 0.6, 1.4 }, 180, "Top")
sparks.lasts, sparks.size = { 1, 1.6 }, { 0.45, 0.2 }

local scene = SceneTools.scene("RiotRepairBeam", {
	hot = { 232, 255, 246 },
	warm = { 120, 255, 210 },
	core = { 30, 230, 176 },
	red = { 255, 34, 28 },
	blue = { 30, 90, 255 },
}, function(name, now)
	local apart = 0.12 + 0.08 * wave(now, 30) + 0.08 * beat(now - 0.15)
	return 0, if name == "Upper" then apart else -apart, 0, 0, 0, 0
end, function(now)
	return 0.8 + 0.3 * beat(now)
end)
scene.bones = { Upper = { at = at(0, 7.9, 1.95) }, Lower = { at = at(0, 7.9, -1.95) } }
scene.meshes = { ["Body_Primary.LampA"] = "Upper", ["Body_Primary.LampB"] = "Lower" }
scene.air = {
	halo(MIDDLE, "core", 3.8, 0.62),
	halo(at(0, 7.9, 1.4), "warm", 1.8, 0.45),
	halo(at(0, 7.9, -1.4), "warm", 1.8, 0.45),
	sparks,
}
-- The lamps: red at the back and blue at the front, one color after the other.
for _, z in { 3.2, -3.2 } do
	for i, y in { -2.6, -0.3 } do
		local made = halo(at(0.2, y, z), if i == 1 then "red" else "blue", 3.2, 0.3)
		made.lasts, made.rate = { 0.6, 0.6 }, 3.4
		made.isOut = function(now: number): boolean
			return (wave(now, 80) > 0) == ((i == 1) == (z > 0))
		end
		table.insert(scene.air, made)
	end
end
-- The line between the paddles: flat, a tall spike, a dip and flat again, as on the screen.
local points = {
	{ 1.45, 0 },
	{ 0.7, 0 },
	{ 0.3, -0.45 },
	{ 0, 1.15 },
	{ -0.35, -0.7 },
	{ -0.75, 0.1 },
	{ -1.45, 0 },
}
local trace: { ShowpieceKit.Band } = {}
scene.bands = trace
for i = 1, #points - 1 do
	-- The first number is the height between the paddles, and the second how far the line swings to the front.
	local p, q = points[i], points[i + 1]
	local from, to = at(0.3, 7.9 + p[2], p[1]), at(0.3, 7.9 + q[2], q[1])
	local way = { to[1] - from[1], to[2] - from[2], to[3] - from[3] }
	for layer, wide in { 0.55, 0.17 } do
		table.insert(trace, {
			name = "Trace",
			color = if layer == 1 then "core" else "hot",
			from = from,
			to = to,
			out = way,
			into = way,
			wide = { wide, wide },
			clear = if layer == 1 then { 0.4, 0.4 } else { 0.02, 0.02 },
			dots = 1,
			runs = 0,
			bright = 3,
			shines = 0.7,
			light = true,
		})
	end
end
scene.lamps = { { at = at(2.4, 7.9, 0), color = "core", reach = 12, bright = 3, beats = true } }
return scene
