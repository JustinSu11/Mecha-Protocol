--!strict
-- How the clockwork on the second Forbidden ram plate moves, and the colors of its effect. Justin approved the look on 2026-12-22 and
-- asked for "minimal movement" (docs/models/ram-clock.md), so the gears tick once a second and the jaw breathes.
-- models/parts/ForbiddenRamPlate2.py builds the model.
local ShowpieceKit = require("./ShowpieceKit")

local RamClock = {}

RamClock.ID = "ForbiddenRamPlate2"

RamClock.COLORS = {
	core = { 255, 10, 90 },
	steam = { 216, 196, 198 },
	spark = { 255, 192, 112 },
}
RamClock.colors = ShowpieceKit.colors(RamClock.COLORS)

-- After this many ticks, all gears and hands are back where they started.
RamClock.SECONDS = 5040

-- The teeth of each gear. The big one in the middle drives the six around it. In front of the two at the sides sits a small one
-- on the same axle, which turns the other way.
RamClock.TEETH = { Main = 30, Left = 18, Right = 18, TopLeft = 14, TopRight = 14, LowLeft = 14, LowRight = 14 } :: {
	[string]: number,
}
local TOOTH = 2 * math.pi / 30
local SMALL = 2.25

RamClock.bones = {
	Main = { at = { 0, 0, 2.5 } },
	Left = { at = { 8.15, 0, 2.5 } },
	Right = { at = { -8.15, 0, 2.5 } },
	SmallLeft = { at = { 8.15, 0, 1.62 } },
	SmallRight = { at = { -8.15, 0, 1.62 } },
	TopLeft = { at = { 5.3, 5.3, 2.5 } },
	TopRight = { at = { -5.3, 5.3, 2.5 } },
	LowLeft = { at = { 5.3, -5.3, 2.5 } },
	LowRight = { at = { -5.3, -5.3, 2.5 } },
	Spring = { at = { 0, 0, 0.95 } },
	Hour = { at = { 0, 0, 0.95 } },
	Minute = { at = { 0, 0, 0.95 } },
	Jaw = { at = { 0, 0, 1 } },
} :: { [string]: ShowpieceKit.Bone }

-- How many ticks have passed. Each one jumps a little too far and swings back, like a real clock.
function RamClock.ticks(now: number): number
	local whole = math.floor(now)
	local part = now - whole
	if part < 0.16 then
		local t = math.min(part / 0.13, 1)
		return whole + 1.12 * t * t * (3 - 2 * t)
	end
	return whole + 1 + 0.12 * math.exp((0.16 - part) * 22) * math.cos((part - 0.16) * 60)
end

local function breath(now: number): number
	return math.sin(now * math.pi / 2)
end

function RamClock.glow(now: number): number
	return 0.9 + 0.1 * breath(now) + 0.25 * math.exp(-(now % 1) * 4)
end

-- Seen from the front, a turn around +Z goes clockwise.
function RamClock.move(name: string, now: number): (number, number, number, number, number, number)
	local ticks = RamClock.ticks(now)
	local teeth = RamClock.TEETH[name]
	if name == "Jaw" then
		return 0, 0, 0.16 - 0.16 * breath(now), 0, 0, 0
	elseif name == "Spring" then
		return 0, 0, 0, 0, 0, 0.12 * breath(now)
	elseif name == "Minute" then
		return 0, 0, 0, 0, 0, ticks * 2 * math.pi / 60
	elseif name == "Hour" then
		return 0, 0, 0, 0, 0, ticks * 2 * math.pi / 720
	elseif name == "SmallLeft" or name == "SmallRight" then
		return 0, 0, 0, 0, 0, -ticks * TOOTH * SMALL
	elseif name == "Main" then
		return 0, 0, 0, 0, 0, ticks * TOOTH
	end
	return 0, 0, 0, 0, 0, -ticks * TOOTH * RamClock.TEETH.Main / teeth
end

local function isTicking(now: number): boolean
	return now % 1 < 0.1
end

local air: { ShowpieceKit.Air } = {}
for _, x in { 11, -11 } do
	-- A little steam from the cylinders.
	table.insert(air, {
		name = "Steam",
		picture = "Puff",
		color = "steam",
		clear = 0.45,
		at = { x, 5.4, 2 },
		rate = 5,
		lasts = { 1.4, 2 },
		size = { 1.4, 4.5 },
		speed = { 0.8, 1.8 },
		spread = 60,
		pull = { 0, 3, 0 },
	})
	-- Where the big gear meets the ones at its sides, each tick strikes a few sparks.
	table.insert(air, {
		name = "Sparks",
		picture = "Dot",
		color = "spark",
		clear = 0,
		at = { x * 0.42, 0, 1 },
		rate = 60,
		lasts = { 0.25, 0.5 },
		size = { 0.7, 0.2 },
		speed = { 4, 9 },
		spread = 70,
		pull = { 0, -14, 0 },
		shines = true,
		isOut = isTicking,
	})
end
RamClock.air = air
RamClock.lamps = {
	{ at = { 0, 0, -3 }, color = "core", reach = 12, bright = 2.5, beats = true },
} :: { ShowpieceKit.Lamp }

return RamClock
