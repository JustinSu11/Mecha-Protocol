--!strict
-- Nosy Neighbor: two cameras pan, their red record lights blink, and a red scan line sweeps up and down before the big one.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave = SceneTools.wave
local halo = SceneTools.halo
local function at(x: number, y: number, z: number): { number }
	return { x * 0.995, z * 0.973, -y * 0.988 }
end

local scene = SceneTools.scene(
	"StreetSeeker",
	{ hot = { 226, 255, 250 }, warm = { 255, 70, 170 }, core = { 40, 220, 216 }, red = { 255, 34, 30 } },
	function(name, now)
		if name == "BoxCam" then
			return 0, 0, 0, 0, 0.25 * wave(now, 12), 0
		elseif name == "Bullet" then
			return 0, 0, 0, 0, 0.3 * wave(now, 9, 2), 0
		end
		return 0, 0.85 * wave(now, 12, 1), 0, 0, 0, 0
	end,
	function(now)
		return 0.8 + 0.07 * wave(now, 31) + 0.04 * wave(now, 173, 1)
	end
)
scene.bones = {
	BoxCam = { at = at(1.75, 1.5, -0.1) },
	Bullet = { at = at(-0.2, -2.3, 2.75) },
	Scan = { at = at(1.75, 1.5, -0.1), on = "BoxCam" },
}
scene.meshes = { ["Body_Hardware.LampA"] = "BoxCam", ["Body_Primary.LampB"] = "Bullet" }
-- A record light on its own beat: `count` blinks in a loop.
local function record(spot: { number }, size: number, count: number, on: string?): ShowpieceKit.Air
	local made = halo(spot, "red", size, 0.15, on)
	made.lasts, made.rate = { 0.5, 0.5 }, 4
	made.isOut = function(now: number): boolean
		return wave(now, count) > -0.2
	end
	return made
end
scene.air = {
	record(at(1.96, 2.88, 0.88), 1.3, 66, "BoxCam"),
	record(at(0.39, -3.1, 2.63), 1.1, 86, "Bullet"),
	record(at(0.81, 5.31, -2.21), 0.8, 54),
	halo(at(3.2, 3.15, -0.23), "core", 2.2, 0.55, "BoxCam"),
	halo(at(0.98, -0.95, 2.53), "red", 1.4, 0.6, "Bullet"),
	halo(at(1.9, -3.5, 0.05), "warm", 2.2, 0.5),
	halo(at(2.4, -6.75, 0), "core", 5.6, 0.82),
}
local scan: { ShowpieceKit.Band } = {}
scene.bands = scan
local left, right = at(3.55, 5.55, -0.36), at(5.45, 4.0, -0.36)
local across = { right[1] - left[1], 0, right[3] - left[3] }
for layer, wide in { 0.55, 0.16 } do
	table.insert(scan, {
		name = "Scan",
		color = if layer == 1 then "red" else "hot",
		from = left,
		to = right,
		out = across,
		into = across,
		wide = { wide, wide },
		clear = if layer == 1 then { 0.45, 0.45 } else { 0.1, 0.1 },
		dots = 1,
		runs = 0,
		bright = 3,
		shines = 0.6,
		on = "Scan",
		light = true,
	})
	-- The fan of light from the lens to both ends of the line.
	for _, to in { left, right } do
		local lens = at(3.2, 3.15, -0.23)
		local way = { to[1] - lens[1], to[2] - lens[2], to[3] - lens[3] }
		if layer == 1 then
			table.insert(scan, {
				name = "Ray",
				color = "red",
				from = lens,
				to = to,
				out = way,
				into = way,
				wide = { 0.1, 0.4 },
				clear = { 0.3, 0.8 },
				dots = 1,
				runs = 0,
				bright = 2,
				shines = 0.8,
				on = "BoxCam",
			})
		end
	end
end
-- The smoked glass dome over the third eye.
scene.glass = { at = at(-0.1, 5.1, -1.98), radius = 1.3, color = "hot", clear = 0.8 }
scene.lamps = { { at = at(4.6, -6.5, 0), color = "core", reach = 12, bright = 2, beats = true } }
return scene
