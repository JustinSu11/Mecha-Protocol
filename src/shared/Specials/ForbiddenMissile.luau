--!strict
-- Inevitable: the hands of both clock rings tick once a second, two great hands of light go round the clock face behind the
-- flight, red light stands between the frozen slices of the missile, and the launch blast hangs where it was.
local SceneTools = require("../SceneTools")
local ShowpieceKit = require("../ShowpieceKit")

local wave = SceneTools.wave
local AX = 1.5
-- The rings stand a little turned from the flight, by this much around the up axis.
local YAW = math.rad(20)
local RING_F = { AX, 0, -2.3 }
local RING_R = { AX, 0, 7.5 }
local CLOCK = { -3.6, 0, -3.5 }
local HEART = { AX, 0, 9.9 }

-- How many ticks have gone by: it eases over in most of a second, then holds.
local function tick(now: number): number
	local whole = math.floor(now)
	local x = math.min((now - whole) / 0.75, 1)
	return whole + x * x * (3 - 2 * x)
end

-- The three angles that turn by `a` around the axis of the rings.
local function around(a: number): (number, number, number)
	local x, z = math.sin(YAW), -math.cos(YAW)
	local c, s = math.cos(a), math.sin(a)
	local r11, r12 = c + x * x * (1 - c), -z * s
	local r13 = x * z * (1 - c)
	local r23, r33 = -x * s, c + z * z * (1 - c)
	local rz = math.atan2(-r12, r11)
	-- Without this, the angle would jump by a whole turn halfway round.
	rz += 2 * math.pi * math.round((z * a - rz) / (2 * math.pi))
	return math.atan2(-r23, r33), math.asin(r13), rz
end

local scene = SceneTools.scene(
	"ForbiddenMissile",
	{ hot = { 255, 222, 226 }, warm = { 255, 80, 130 }, core = { 255, 10, 70 }, gold = { 255, 214, 150 } },
	function(name, now)
		local ticks = tick(now) * 2 * math.pi / 60
		if name == "Minute" then
			return 0, 0, 0, -ticks, 0, 0
		elseif name == "Hour" then
			return 0, 0, 0, -tick(now / 2) * 2 * math.pi / 60, 0, 0
		end
		local rx, ry, rz = around(if name == "HaloA" then ticks else -ticks)
		return 0, 0, 0, rx, ry, rz
	end,
	function(now)
		-- A small beat with every tick.
		return 0.86 + 0.2 * math.exp(-(now % 1) * 5) + 0.04 * wave(now, 13)
	end
)
scene.bones = { HaloA = { at = RING_F }, HaloB = { at = RING_R }, Minute = { at = CLOCK }, Hour = { at = CLOCK } }
scene.meshes = { ["Body_Detail.HaloA"] = "HaloA", ["Body_Detail.HaloB"] = "HaloB" }

scene.air = {
	SceneTools.halo(HEART, "core", 5, 0.4),
	SceneTools.halo(HEART, "hot", 2, 0.2),
	-- The red light between the frozen slices.
	SceneTools.halo({ AX, 0, 3.4 }, "core", 3.6, 0.42),
	SceneTools.halo({ AX, 0, 1.0 }, "core", 3.6, 0.42),
	SceneTools.halo({ AX, 0, 5.5 }, "core", 3, 0.5),
	SceneTools.halo({ AX, 0, -11.8 }, "gold", 1.6, 0.25),
}
-- Sparks that hang where the blast left them.
local hung = {
	{ AX + 4.4, 2.6, 10.4 },
	{ AX - 1, 5.6, 10.8 },
	{ AX + 2, -5.2, 11 },
	{ AX + 5.6, -1.6, 9.4 },
	{ AX + 1, 3.4, 12 },
}
for i, at in hung do
	local spark = SceneTools.halo(at, if i % 2 == 0 then "gold" else "warm", 0.9, 0.1)
	spark.light = i < 3
	table.insert(scene.air, spark)
end

local lines: { ShowpieceKit.Line } = {}
scene.lines = lines
-- The line of the flight, from the nozzle through the slices.
table.insert(lines, {
	from = { AX, 0, 9.8 },
	to = { AX, 0, -1.6 },
	color = "warm",
	wide = 0.5,
	bright = 2,
	clear = { 0.1, 0.3 },
	streaks = 1,
	speed = 0,
	light = true,
})

local bands: { ShowpieceKit.Band } = {}
scene.bands = bands
local function hand(on: string, a: number, long: number, wide: number)
	local to = { CLOCK[1], long * math.sin(a), CLOCK[3] - long * math.cos(a) }
	local pull = { 0, to[2] / 3, (to[3] - CLOCK[3]) / 3 }
	table.insert(bands, {
		name = "Hand",
		color = "hot",
		from = CLOCK,
		to = to,
		out = pull,
		into = pull,
		wide = { wide, wide * 0.3 },
		clear = { 0.6, 0 },
		dots = 1,
		runs = 0,
		bright = 2,
		shines = 0.5,
		on = on,
		light = true,
	})
end
hand("Minute", 0.45, 6.6, 0.45)
hand("Hour", -1.3, 5.6, 0.7)
scene.lamps = {
	{ at = { AX + 2.5, 0, 1 }, color = "core", reach = 14, bright = 3, beats = true },
	{ at = { AX + 1.5, 0, 10 }, color = "warm", reach = 12, bright = 2.6, beats = true },
}
return scene
