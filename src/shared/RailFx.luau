--!strict
-- What the current that jumps between the two rails of a railgun is made of, and the beam of its shot, without any
-- Roblox objects. Its muzzle and its hit are in `ShotFx.luau`. Justin asked for them on 2026-12-22 ("railguns need vfx,
-- right now therees just a glow"). The colors come from the gun's set, and a rarer gun has more of everything. The
-- numbers are Claude's choices. `src/client/Rails.luau` plays them.
local EffectColor = require("./EffectColor")
local Parts = require("./Parts")
local Sets = require("./Sets")

local RailFx = {}

type Color = { number }
export type Look = {
	-- The color of the glow, and the paler one of whatever is hottest.
	color: Color,
	hot: Color,
	-- The edge of its beam, so that it stands out from a bright sky.
	dark: Color,
	-- How many arcs jump between the rails at once, and on phones and further away.
	arcs: number,
	arcsLight: number,
	-- How wide the glow of the beam starts, in studs.
	wide: number,
	-- The rings that the shot leaves behind around its beam, and whether a thread of current winds around it.
	rings: number,
	winds: boolean,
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
local WHITE, BLACK = { 255, 255, 255 }, { 0, 0, 0 }

local function mix(from: Color, to: Color, share: number): Color
	local mixed = {}
	for i = 1, 3 do
		mixed[i] = math.round(from[i] + (to[i] - from[i]) * share)
	end
	return mixed
end

-- The look of a railgun of this grade in one color.
local function lookOf(grade: number, color: Color): Look
	local hot = mix(color, WHITE, 0.6)
	return {
		color = color,
		hot = hot,
		dark = mix(color, BLACK, 0.6),
		arcs = if grade >= 10 then 9 elseif grade >= 7 then 6 elseif grade >= 4 then 4 else 2,
		arcsLight = if grade >= 7 then 2 else 1,
		wide = 3.5 + grade * 0.3,
		rings = if grade >= 7 then 5 else 3,
		winds = grade >= 7,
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
