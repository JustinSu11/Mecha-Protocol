--!strict
-- What the effects of a railgun are made of, without any Roblox objects: the current that jumps between its two rails, and
-- its shot. Justin asked for them on 2026-12-22 ("railguns need vfx, right now therees just a glow"). The colors come from
-- the gun's set, and a rarer gun has more of everything. The numbers are Claude's choices.
-- `src/client/Rails.luau` plays them.
local EffectColor = require("./EffectColor")
local Parts = require("./Parts")
local Sets = require("./Sets")
local Vfx = require("./Vfx")

local RailFx = {}

type Color = { number }
export type Look = {
	-- The color of the glow, and the paler one of whatever is hottest.
	color: Color,
	hot: Color,
	-- How many arcs jump between the rails at once, and on phones and further away.
	arcs: number,
	arcsLight: number,
	-- How wide the glow of the beam starts, in studs.
	wide: number,
	-- The rings that the shot leaves behind around its beam, and whether a thread of current winds around it.
	rings: number,
	winds: boolean,
	burst: Vfx.Effect,
}

-- Seconds that an arc stays before it jumps somewhere else.
RailFx.ARC_EVERY = 0.09
-- The gap between the rails, in studs from the middle of the gun: from the hub to the tip, and half its height.
RailFx.GAP_FROM, RailFx.GAP_TO, RailFx.GAP_HALF = 6, 19.5, 1.3
-- How far the bends of an arc stray, and how far apart its two ends can be along the rails, in studs.
RailFx.STRAY, RailFx.SKEW = 0.5, 2.5
-- The most guns with current at once, on this device and on a phone.
RailFx.MOST_GUNS, RailFx.MOST_GUNS_LIGHT = 8, 4
-- How long the core of the beam and the glow around it stay, in seconds.
RailFx.CORE_LASTS, RailFx.GLOW_LASTS = 0.18, 0.55
-- The distance between two rings, in studs, and how far the thread reaches.
RailFx.RING_GAP, RailFx.THREAD = 9, 60

-- Grades 1 to 6 have no set. Their current is the amber of a hot wire.
local AMBER = { 255, 184, 74 }
local WHITE = { 255, 255, 255 }

local function mix(from: Color, to: Color, share: number): Color
	local mixed = {}
	for i = 1, 3 do
		mixed[i] = math.round(from[i] + (to[i] - from[i]) * share)
	end
	return mixed
end

-- The burst at the muzzle, in the eight layers of AGENTS.md. It points the way the shot flies.
local function burstOf(color: Color, hot: Color): Vfx.Effect
	local dark = mix({ 0, 0, 0 }, color, 0.2)
	return {
		layers = {
			{ layer = 1, kind = "Ball", at = 0, lasts = 0.1, color = hot, from = 3, to = 9, light = true },
			{
				layer = 2,
				kind = "Puffs",
				at = 0,
				lasts = 0.4,
				color = color,
				from = 5,
				to = 11,
				light = true,
				count = 10,
				puff = "Fire",
				speed = 45,
				spread = 35,
				glow = 0.9,
			},
			{
				layer = 3,
				kind = "Puffs",
				at = 0,
				lasts = 0.8,
				color = dark,
				from = 6,
				to = 16,
				count = 5,
				puff = "Smoke",
				speed = 20,
				spread = 40,
				drag = 2,
			},
			{
				layer = 4,
				kind = "Puffs",
				at = 0,
				lasts = 0.3,
				color = hot,
				from = 1.2,
				to = 0,
				light = true,
				count = 14,
				puff = "Spark",
				speed = 170,
				spread = 40,
				glow = 1,
				streak = true,
			},
			{ layer = 5, kind = "Ring", at = 0, lasts = 0.35, color = hot, from = 4, to = 26 },
			{
				layer = 6,
				kind = "Puffs",
				at = 0,
				lasts = 0.9,
				color = color,
				from = 1.2,
				to = 0.3,
				count = 14,
				puff = "Spark",
				speed = 70,
				spread = 60,
				fall = 120,
				glow = 1,
			},
			{
				layer = 7,
				kind = "Puffs",
				at = 0.12,
				lasts = 1.4,
				color = dark,
				from = 4,
				to = 12,
				count = 4,
				puff = "Smoke",
				speed = 6,
				spread = 25,
				fall = -6,
			},
			{ layer = 8, kind = "Light", at = 0, lasts = 0.3, color = color, from = 8, to = 50 },
		},
		skipped = {},
	}
end

-- The look of a railgun of this grade in one color.
local function lookOf(grade: number, color: Color): Look
	local hot = mix(color, WHITE, 0.6)
	return {
		color = color,
		hot = hot,
		arcs = if grade >= 10 then 9 elseif grade >= 7 then 6 elseif grade >= 4 then 4 else 2,
		arcsLight = if grade >= 7 then 2 else 1,
		wide = 3.5 + grade * 0.3,
		rings = if grade >= 7 then 5 else 3,
		winds = grade >= 7,
		burst = burstOf(color, hot),
	}
end

-- Every railgun in the color of its set.
RailFx.looks = {} :: { [string]: Look }
for id, part in Parts.list do
	if Parts.jobs[id] == "Railgun" then
		local set = Sets.of[id]
		RailFx.looks[id] = lookOf(part.grade, if set then set.color else AMBER)
	end
end

-- The look of a railgun whose effects have the palette color `paint`. Without a color it is the one of its set.
local painted: { [string]: Look } = {}
function RailFx.of(id: string, paint: unknown): Look?
	local color, usual = EffectColor.of(paint), RailFx.looks[id]
	if not color or not usual then
		return usual
	end
	local key = `{id} {paint}`
	painted[key] = painted[key] or lookOf(Parts.list[id].grade, color)
	return painted[key]
end

return RailFx
