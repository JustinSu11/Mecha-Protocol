--!strict
-- How the volcano on the second Forbidden wheel moves, and the colors of its effect. Justin approved the look on 2026-12-22 and asked for
-- "minimal movement" (docs/models/volcano-wheel.md), so the crust breathes over the lava and the whirlpool turns.
-- models/parts/ForbiddenWheel2.py builds the model. src/client/Walk.luau rolls it.
local ShowpieceKit = require("./ShowpieceKit")

local VolcanoWheel = {}

VolcanoWheel.ID = "ForbiddenWheel2"

VolcanoWheel.COLORS = {
	lava = { 255, 90, 24 },
	ember = { 255, 170, 80 },
	smoke = { 205, 196, 190 },
}
VolcanoWheel.colors = ShowpieceKit.colors(VolcanoWheel.COLORS)

VolcanoWheel.SECONDS = 8
-- The crust comes in this many pieces around the axle, and each moves in and out by this many studs.
VolcanoWheel.SECTORS = 12
VolcanoWheel.BREATH = 0.1

VolcanoWheel.bones = { Whirl = { at = { 0, 0, 0 } } } :: { [string]: ShowpieceKit.Bone }
local ways: { [string]: number } = {}
for i = 1, VolcanoWheel.SECTORS do
	local a = (i - 0.5) * 2 * math.pi / VolcanoWheel.SECTORS
	VolcanoWheel.bones[`Crust{i}`] = { at = { 0, 10 * math.sin(a), -10 * math.cos(a) } }
	ways[`Crust{i}`] = a
end

function VolcanoWheel.glow(now: number): number
	return 0.92 + 0.12 * math.sin(now * math.pi / 2)
end

-- The front of the wheel is -Z, and the axle runs along X.
function VolcanoWheel.move(name: string, now: number): (number, number, number, number, number, number)
	local a = ways[name]
	if not a then
		return 0, 0, 0, now * 2 * math.pi / VolcanoWheel.SECONDS, 0, 0
	end
	-- One after the other around the wheel, so that it never pumps as a whole.
	local out = VolcanoWheel.BREATH * math.sin(now * math.pi / 2 + a * 2)
	return 0, out * math.sin(a), -out * math.cos(a), 0, 0, 0
end

-- Embers and smoke rise next to the open side of the wheel. Above the wheel is the mech, which would hide them.
local air: { ShowpieceKit.Air } = {}
for _, z in { -6, 6 } do
	table.insert(air, {
		name = "Embers",
		picture = "Dot",
		color = "ember",
		clear = 0,
		at = { 5.6, 4, z },
		rate = 5,
		lasts = { 1, 1.8 },
		size = { 0.8, 0.2 },
		speed = { 3, 6 },
		spread = 30,
		pull = { 0, 3, 0 },
		to = "Top",
		shines = true,
	})
	table.insert(air, {
		name = "Smoke",
		picture = "Puff",
		color = "smoke",
		clear = 0.15,
		at = { 7, 6, z * 0.6 },
		rate = 4,
		lasts = { 2, 3 },
		size = { 2, 6 },
		speed = { 2, 4 },
		spread = 20,
		pull = { 0, 2, 0 },
		to = "Top",
	})
end
VolcanoWheel.air = air
VolcanoWheel.lamps = {
	{ at = { 7, 0, 0 }, color = "lava", reach = 22, bright = 2, beats = true },
} :: { ShowpieceKit.Lamp }
-- The effect stays where it is while the model rolls.
VolcanoWheel.rolls = true

return VolcanoWheel
