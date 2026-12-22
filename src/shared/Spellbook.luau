--!strict
-- How the spellbook on the second Forbidden hover pad moves, and the colors of its effect. Justin approved the look on 2026-12-22: the
-- book lies on top and faces up, one page turns slowly, and a rune circle of about the pad's size lies on the ground under each pad
-- (docs/models/spellbook-pad.md). models/parts/ForbiddenHoverPad2.py builds the model.
local ShowpieceKit = require("./ShowpieceKit")

local Spellbook = {}

Spellbook.ID = "ForbiddenHoverPad2"

Spellbook.COLORS = {
	core = { 255, 70, 230 },
	second = { 120, 255, 230 },
}
Spellbook.colors = ShowpieceKit.colors(Spellbook.COLORS)

-- Everything starts over after this long, which is eight pages.
Spellbook.SECONDS = 56
-- Seconds from one page to the next, and when in between it lifts off and lands.
local PAGE_EVERY, LIFTS, LANDS = 7, 0.7, 3.85
-- How far the two halves of the book tilt up at rest, in radians, and how much more or less while it breathes.
local TILT, BREATH = 0.2, 0.06
-- How much the outer strips of the page lag behind the inner ones.
local BEND = 0.3

-- The spine runs along the part's left to right line. One half of the book is toward the back (+Z), the other toward the front.
Spellbook.bones = {
	Near = { at = { 0.3, 1.75, 0 } },
	Far = { at = { 0.3, 1.75, 0 } },
	Page1 = { at = { 0.3, 1.75, 0 } },
	Page2 = { at = { 0.3, 2.161, 2.025 }, on = "Page1" },
	Page3 = { at = { 0.3, 2.571, 4.051 }, on = "Page2" },
	Ring = { at = { 0, -3.6, 0 } },
} :: { [string]: ShowpieceKit.Bone }

local function breath(now: number): number
	return math.sin(now * math.pi / 2)
end

-- How far the page has turned, from 0 to 1. Once it lies on the other half it starts again. Nobody sees that, because both sides
-- of it show the same writing as the pages under it.
function Spellbook.turned(now: number): number
	local t = math.clamp((now % PAGE_EVERY - LIFTS) / (LANDS - LIFTS), 0, 1)
	return t * t * (3 - 2 * t)
end

function Spellbook.glow(now: number): number
	return 1 + 0.15 * breath(now)
end

function Spellbook.move(name: string, now: number): (number, number, number, number, number, number)
	local more = BREATH * breath(now)
	if name == "Near" then
		return 0, 0, 0, -more, 0, 0
	elseif name == "Far" then
		return 0, 0, 0, more, 0, 0
	elseif name == "Ring" then
		return 0, 0, 0, 0, now * 2 * math.pi / Spellbook.SECONDS, 0
	end
	local s = Spellbook.turned(now)
	if name == "Page1" then
		-- From one half over the top to the other, wherever both are now.
		return 0, 0, 0, -more - s * (math.pi - 2 * (TILT + more)), 0, 0
	end
	return 0, 0, 0, BEND * math.sin(math.pi * s) * (1 - 1.3 * s), 0, 0
end

local air: { ShowpieceKit.Air } = {}
for i = 1, 4 do
	local a = i * math.pi / 2 + 0.6
	-- A few motes sink from the rings to the ground.
	table.insert(air, {
		name = "Motes",
		picture = "Dot",
		color = if i % 2 == 0 then "core" else "second",
		clear = 0.2,
		at = { 5 * math.cos(a), -3.4, 5 * math.sin(a) },
		rate = 2,
		lasts = { 1.4, 2 },
		size = { 0.4, 0.15 },
		speed = { 1.5, 4 },
		spread = 25,
		to = "Bottom",
		shines = true,
	})
end
Spellbook.air = air
Spellbook.lamps = {
	-- Only down, or it burns a white spot on the mech next to the pad.
	{ at = { 0, -4, 0 }, color = "core", reach = 34, bright = 3, beats = true, to = "Bottom", wide = 75 },
} :: { ShowpieceKit.Lamp }
Spellbook.ground = { model = "RuneCircle", reach = 45, spin = -0.05, falls = "RuneFall" } :: ShowpieceKit.Ground

return Spellbook
