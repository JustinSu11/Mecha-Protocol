--!strict
-- The effect of Final Blow, the punching arm of the highest grade, in the format of `RemakeScenes`. The numbers are taken from the
-- approved preview. The clock ring at the wrist ticks on, the hourglass and the shoulder glow, and a shock wave stands still
-- around the knuckles.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

local scene, wave = SceneTools.scene, SceneTools.wave
local halo, motes = SceneTools.halo, SceneTools.motes

-- The clock ring: its middle, and the way it faces.
local CLOCK = { 0, -16.51, -0.25 }
local AXIS = { 0.236, 0.945, -0.225 }

-- The ring can't turn around a slanted line in one step, so it hangs on a chain of bones: lean it, turn it, and lean it back.
local LEAN_X = math.atan2(AXIS[3], AXIS[2])
local LEAN_Z = math.asin(-AXIS[1] / math.sqrt(AXIS[1] ^ 2 + AXIS[2] ^ 2 + AXIS[3] ^ 2))

-- Six degrees each second, as a tick that settles. The ring turns twice before everything starts over.
local function tick(now: number): number
	local x = math.min((now % 1) / 0.75, 1)
	return -math.rad(6) * (math.floor(now) + x * x * (3 - 2 * x))
end

local arm = scene(
	"ForbiddenFist",
	{ hot = { 255, 196, 208 }, warm = { 255, 56, 92 }, core = { 236, 6, 48 }, gold = { 255, 196, 96 } },
	function(name, now)
		if name == "HaloA1" then
			return 0, 0, 0, LEAN_X, 0, LEAN_Z
		elseif name == "HaloA2" then
			return 0, 0, 0, 0, tick(now), 0
		elseif name == "HaloA3" then
			return 0, 0, 0, 0, 0, -LEAN_Z
		end
		return 0, 0, 0, -LEAN_X, 0, 0
	end,
	function(now)
		return 0.98 + 0.09 * wave(now, 15)
	end
)
arm.hangs = "Fore"
arm.bones = {
	HaloA1 = { at = CLOCK },
	HaloA2 = { at = CLOCK, on = "HaloA1" },
	HaloA3 = { at = CLOCK, on = "HaloA2" },
	HaloA = { at = CLOCK, on = "HaloA3" },
}
arm.meshes = { ["Body_Accent.HaloA"] = "HaloA" }

local function on(limb: string, air: ShowpieceKit.Air): ShowpieceKit.Air
	air.hangs = limb
	return air
end

local air: { ShowpieceKit.Air } = {
	-- The light in the hourglass, on both faces of the window.
	halo({ 6.4, -10.6, 2.4 }, "core", 11, 0.55),
	halo({ 4.6, -2.6, 5.4 }, "core", 7.5, 0.6),
	halo({ -6.2, -10.2, 2.4 }, "core", 8, 0.76),
	-- The eye of the escapement.
	on("Upper", halo({ 13, 28.4, 3 }, "core", 6.5, 0.4)),
	on("Upper", halo({ 13.2, 28.4, 3 }, "hot", 2.6, 0.15)),
	on("Upper", halo({ 2, 17, 7 }, "core", 6.5, 0.76)),
	-- The point of the hit: a small white middle in a red body.
	on("Hand", halo({ 0, -29, -17 }, "core", 12, 0.45)),
	on("Hand", halo({ 0.5, -28.8, -17.6 }, "warm", 6.5, 0.3)),
	on("Hand", halo({ 1, -28.6, -18 }, "hot", 3, 0.05)),
	motes({ 6, -8, 2 }, "warm", 1.6, { 0.5, 1.4 }, 70, "Top"),
	on("Upper", motes({ 6, 20, 6 }, "gold", 0.8, { 0.4, 1.1 }, 80, "Top")),
	-- Grit that hangs behind the point of the hit and hardly moves.
	on("Hand", motes({ 9, -23, 0 }, "warm", 1.5, { 0.2, 0.8 }, 180, "Back")),
	on("Hand", motes({ -9, -25, 2 }, "hot", 1, { 0.2, 0.8 }, 180, "Back")),
}
arm.air = air

local bands: { ShowpieceKit.Band } = {}
arm.bands = bands

local function band(
	from: { number },
	to: { number },
	out: { number },
	into: { number },
	color: string,
	wide: { number },
	clear: { number },
	bright: number
)
	table.insert(bands, {
		name = "Wave",
		hangs = "Hand",
		color = color,
		from = from,
		to = to,
		out = out,
		into = into,
		wide = wide,
		clear = clear,
		dots = 1,
		runs = 0,
		solid = true,
		bright = bright,
		shines = 0.6,
		light = true,
	})
end

-- The shock wave faces the way of the punch: forward and a little down. A spot on it is `angle` around the point of the hit,
-- `radius` away from it, and `ahead` in front of it.
local MIDDLE = { 0, -26.7, -10.2 }
local UP = { 0, -0.953, 0.302 }
local AHEAD = { 0, -0.302, -0.953 }
local function at(angle: number, radius: number, ahead: number): { number }
	local c, s = math.cos(angle) * radius, math.sin(angle) * radius
	return {
		MIDDLE[1] + c + UP[1] * s + AHEAD[1] * ahead,
		MIDDLE[2] + UP[2] * s + AHEAD[2] * ahead,
		MIDDLE[3] + UP[3] * s + AHEAD[3] * ahead,
	}
end
-- Which way a ring goes on at this angle, this far.
local function along(angle: number, reach: number): { number }
	local c, s = -math.sin(angle) * reach, math.cos(angle) * reach
	return { c + UP[1] * s, UP[2] * s, UP[3] * s }
end

-- Three rings of pressed air, each in quarters with soft ends.
for i, ring in { { 11.2, 0, 1.6, 0.35 }, { 12.8, -1.2, 0.9, 0.5 }, { 12.4, -4.2, 0.6, 0.65 } } do
	local radius, ahead, wide, clear = ring[1], ring[2], ring[3], ring[4]
	for quarter = 0, 3 do
		local a = quarter * math.pi / 2 + i * 0.5
		local b = a + math.pi / 2 - 0.08
		local reach = 0.54 * radius
		band(
			at(a, radius, ahead),
			at(b, radius, ahead),
			along(a, reach),
			along(b, -reach),
			if i == 1 then "warm" else "core",
			{ wide, wide },
			{ clear, clear },
			1.3
		)
	end
end
-- Slivers of broken air, flung back from the hit and stopped there.
for i = 0, 8 do
	local angle = (i + 0.3 * math.sin(i * 2.7)) / 9 * 2 * math.pi
	local long = 5.5 + 4.5 * math.abs(math.sin(i * 4.1))
	local from, to = at(angle, 10.8, -0.4), at(angle, 12.6, -0.4 - long)
	local way = { (to[1] - from[1]) / 3, (to[2] - from[2]) / 3, (to[3] - from[3]) / 3 }
	band(from, to, way, { -way[1], -way[2], -way[3] }, "warm", { 0.9, 0.05 }, { 0.3, 0.8 }, 1.3)
end
-- Short spikes of light out of the point of the hit.
for i = 0, 6 do
	local angle = (i + 0.25) / 7 * 2 * math.pi
	local long = 6 + 3 * math.abs(math.sin(i * 3.3))
	local from, to = at(angle, 1.2, 4.6), at(angle, long, 2.4)
	local way = { (to[1] - from[1]) / 3, (to[2] - from[2]) / 3, (to[3] - from[3]) / 3 }
	band(from, to, way, { -way[1], -way[2], -way[3] }, "hot", { 0.45, 0.04 }, { 0.1, 0.85 }, 1.3)
end

-- The star at the point of the hit: a long glint across it and a short one down it.
for _, ray in { { 7, 0 }, { -7, 0 }, { 0, 4.5 }, { 0, -4.5 } } do
	local from = { 1, -28.6, -18.4 }
	local to = { 1 + ray[1] * 0.83, -28.6 + ray[2], -18.4 + ray[1] * 0.55 }
	local way = { (to[1] - from[1]) / 3, (to[2] - from[2]) / 3, (to[3] - from[3]) / 3 }
	band(from, to, way, { -way[1], -way[2], -way[3] }, "hot", { 0.8, 0.05 }, { 0, 0.85 }, 1.5)
end

arm.lamps = {
	{ at = { 11, -9, 2 }, color = "warm", reach = 12, bright = 1.8, beats = true },
	{ at = { 3, -27, -16 }, color = "warm", reach = 10, bright = 1.6, beats = true, hangs = "Hand" },
	{ at = { 13.5, 27, 2 }, color = "warm", reach = 8, bright = 1.2, hangs = "Upper" },
}

return { arm }
