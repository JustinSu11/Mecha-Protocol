--!strict
-- The effect of the Forbidden thruster "Starburner", in the format of `RemakeScenes`. The numbers are Claude's choices, taken
-- from its preview. The star turns one way in the claws, its planets circle the other way, its fire curls into the nozzle and
-- leaves as a red flame with a blue-white core.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave, turns = SceneTools.scene, SceneTools.wave, SceneTools.turns
local halo, motes, puffs = SceneTools.halo, SceneTools.motes, SceneTools.puffs

local STAR = { 0, 0, -0.9 }

-- A soft tongue of light from the bell to where the flame ends, thickest near the bell.
local function jet(
	mouth: number,
	finish: number,
	color: string,
	near: number,
	far: number,
	clear: number,
	bright: number
): ShowpieceKit.Line
	return {
		from = { 0, 0, finish },
		to = { 0, 0, mouth },
		color = color,
		wide = far,
		spreads = near,
		bright = bright,
		clear = { clear, clear },
		streaks = 0.5,
		speed = 0,
		picture = "Puff",
	}
end

local function flame(name: string, color: string, size: { number }, clear: number, speed: number): ShowpieceKit.Air
	return {
		name = name,
		picture = "Puff",
		color = color,
		clear = clear,
		at = { 0, 0, 10 },
		rate = 8,
		lasts = { 0.6, 0.85 },
		size = size,
		speed = { speed * 0.85, speed },
		spread = 3,
		to = "Back",
		shines = true,
		covers = true,
		light = name == "Flame",
	}
end

local starburner = scene("ForbiddenThruster", {
	hot = { 160, 205, 255 },
	blue = { 45, 100, 255 },
	warm = { 255, 96, 24 },
	core = { 228, 40, 14 },
	deep = { 130, 6, 14 },
	sea = { 60, 140, 255 },
	town = { 255, 214, 120 },
}, function(name, now)
	return 0, 0, 0, 0, 0, turns(now, if name == "HaloA" then 4 else -3)
end, function(now)
	return 0.96 + 0.08 * wave(now, 33) + 0.03 * wave(now, 143, 1)
end)
starburner.bones = { HaloA = { at = STAR }, HaloB = { at = STAR } }
starburner.meshes = { ["Body_Accent.HaloA"] = "HaloA", ["Body_Glow.HaloB"] = "HaloB" }
local sparks = motes({ 0, 0, 10.2 }, "hot", 2.5, { 8, 13 }, 22, "Back")
sparks.size = { 0.5, 0.2 }
local embers = motes({ 0, 0, 10.2 }, "warm", 1, { 6, 10 }, 30, "Back")
embers.size = { 0.45, 0.2 }
starburner.air = {
	flame("Flame", "core", { 11, 5 }, 0.12, 17),
	flame("Heart", "hot", { 3.8, 1.4 }, 0.15, 20),
	sparks,
	embers,
	-- The corona, and the glow in the throat.
	halo(STAR, "core", 7.6, 0.88),
	halo(STAR, "blue", 2.4, 0.9),
	halo({ 0, 0, 5.2 }, "warm", 3.6, 0.6),
	halo({ 0, 0, 10 }, "core", 8, 0.7),
	-- The heart of the cracked planet and the town lights of the living one ride around with them.
	halo({ -1.73, -3.5, -0.3 }, "warm", 1.9, 0.2, "HaloA"),
	halo({ 4.85, -0.05, -0.6 }, "town", 0.3, 0.05, "HaloA"),
	halo({ 4.6, -0.8, -1.05 }, "town", 0.24, 0.05, "HaloA"),
	puffs("Heat", { 0, 0, 24 }, "deep", 0.8, { 3, 7 }, 0.75, { 3, 5 }, 10, "Back"),
}
-- The fire that is drawn off: four curls from the back of the star into the throat, the same ones as the solid tongues.
local function curl(k: number, u: number): (number, number, number)
	local a = k * math.pi / 2 + u * 2.6
	-- `pull` asks just past the end, where a fraction power of a number below zero is no number.
	local r = 2 * math.max(0, 1 - u) ^ 1.1 + 0.5 + 0.25 * math.sin(math.pi * u)
	return math.cos(a) * r, math.sin(a) * r, 0.9 + 4.2 * u
end

local function pull(k: number, u: number): { number }
	local x0, y0, z0 = curl(k, u - 0.02)
	local x1, y1, z1 = curl(k, u + 0.02)
	local much = 0.5 / 3 / 0.04
	return { (x1 - x0) * much, (y1 - y0) * much, (z1 - z0) * much }
end

local streams: { ShowpieceKit.Band } = {}
starburner.bands = streams
for k = 0, 3 do
	for half = 0, 1 do
		local u0, u1 = half * 0.5, half * 0.5 + 0.5
		local x0, y0, z0 = curl(k, u0)
		local x1, y1, z1 = curl(k, u1)
		table.insert(streams, {
			name = "Stream",
			color = if half == 0 then "warm" else "hot",
			from = { x0, y0, z0 },
			to = { x1, y1, z1 },
			out = pull(k, u0),
			into = pull(k, u1),
			wide = if half == 0 then { 0.3, 0.75 } else { 0.75, 0.2 },
			clear = if half == 0 then { 0.8, 0.25 } else { 0.25, 0.6 },
			dots = 5,
			runs = 0.6,
			bright = 1.6,
			shines = 0.9,
			on = "HaloB",
			light = k % 2 == 0,
		})
	end
end
starburner.lines = {
	jet(9.4, 28, "deep", 10, 4.5, 0.15, 1.8),
	jet(9.4, 23, "core", 6.8, 2.4, 0.05, 2.2),
	jet(9.4, 25, "blue", 2.2, 0.6, 0.02, 2.6),
	jet(9.4, 17, "hot", 1.1, 0.3, 0, 2.4),
}
starburner.lamps = {
	{ at = STAR, color = "core", reach = 8, bright = 1.4, beats = true },
	{ at = { 0, 0, 11.5 }, color = "core", reach = 10, bright = 1.9, beats = true },
}

return { starburner }
