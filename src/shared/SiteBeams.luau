--!strict
-- How wide, how clear and in which color the light over a place of the arena is, by how far away the player is. The light and
-- the sign on it show the way from anywhere on the map, so it's a narrow line in full color from every distance. Up close it
-- would be a wall of colored glass across the view, so there it goes out: whoever stands under the mast has found the place.
local SiteBeams = {}

-- Where the middle of a sign is on the screen, and its size, in pixels.
export type Sign = { x: number, y: number, wide: number, high: number }
-- A piece of the fight screen, in the same pixels.
export type Box = { left: number, right: number, top: number, bottom: number }

-- The light over the next place, with its colored edges, is this share of the distance wide, which is 17 pixels on a screen
-- 1,600 wide and 900 high. Thinner and paler ones vanished in the sky (2026-12-26). The two bounds are in studs.
local SHARE, THINNEST, WIDEST = 0.0265, 8, 500
-- It starts to show from this far on, and shines in full from this far on.
local GONE, FULL = 500, 900
-- It changes in this many steps, so most beams don't change at all while a mech walks.
local STEPS = 10
-- Six equal lines in the sky say nothing about where to go, so the other lights are narrower: 11 pixels. They are still in full
-- color, or nobody sees where a place is at all.
local OTHER_WIDTH = 0.68
-- The bright middle is this share of the light's width. The rest is its two edges. The middle has the color of the sign, so players
-- learn one color for each place.
local CORE, OTHER_CORE = 0.5, 0.44
-- How much of the sky each layer covers, and how much white is in the middle.
local EDGE_OPACITY, OTHER_EDGE_OPACITY, OTHER_CORE_OPACITY = 0.78, 0.69, 0.9
local WHITE, OTHER_WHITE = 0.22, 0.08
-- The edges are this dark and this full of color, or a pale line is lost in front of the bright sky.
local VALUE, SATURATION = 0.48, 0.95
-- Cyan and pale blue are the sky's own colors, so their edge turns to a darker blue: the hues from here to here.
local SKY_FROM, SKY_TO, BLUE = 0.48, 0.6, { 0.04, 0.17, 0.5 }
-- A color less full than this is pale, such as the gray of the quarry and the light violet of the antennas. In a full dark violet or
-- a brown its edge looked like another place's, so it is the same pale color, this dark.
local PALE, SHADE = 0.45, 0.34
-- The letters on a sign are nearly black or white, whatever can be read better on its color.
local INK, PAPER = { 0.05, 0.055, 0.07 }, { 1, 1, 1 }
-- The sign stands this share of the distance over the foot of the light, so it keeps its place on the screen, over the cliffs.
local SIGN_SHARE, SIGN_LOW, SIGN_HIGH = 0.22, 300, 1600
-- Signs show in front of everything, so they must not show through the walls of the hangar, 16,200 studs from the arena's middle.
-- Whoever is in the arena has a place closer than this.
local INSIDE = 6000
-- A sign stays this share of the screen's height below its top, where Roblox has its own buttons.
local TOP = 0.07
-- Signs keep this many pixels between each other and to the sides of the screen. Their rims take six of them.
local GAP = 18
-- So many signs on the screen say their name, the next place's and the closest ones. The others show only their icon: with eleven names in
-- one view, critics saw a wall of labels in front of the arena (2026-12-26).
SiteBeams.NAMED = 3
-- A sign that went away behind a piece of the fight screen comes back once it is this many pixels clear of it, or it would flicker
-- at the edge. Nothing lies closer to the crosshair's mark than this share of the screen's height: what a pilot aims at stays free.
local CLEAR, AIM = 8, 0.04
-- Nor closer to its middle than a finger's width in pixels, or on a phone a sign stands right beside the target.
local FINGER = 48
-- A sign that found no free spot stays away for this many seconds. While a mech turned, one without much room blinked up to seven
-- times (a small phone in Studio, 2026-12-26).
local REST = 1
-- The next place stays the next one until another is this much closer, or two lights would swap back and forth between two places.
local CLOSER = 0.85

-- Which light belongs to the next place: the closest one that isn't out because the player stands under it. `before` was it so far.
function SiteBeams.next<K>(distances: { [K]: number }, before: K?): K?
	local best: K?, least = nil, math.huge
	for light, distance in distances do
		if distance > GONE and distance < least then
			best, least = light, distance
		end
	end
	local kept = if before ~= nil then distances[before] else nil
	return if kept and kept > GONE and least > kept * CLOSER then before else best
end

function SiteBeams.width(distance: number, isNext: boolean): number
	return math.clamp(distance * SHARE * (if isNext then 1 else OTHER_WIDTH), THINNEST, WIDEST)
end

-- From 0, gone, to 1.
function SiteBeams.strength(distance: number): number
	return math.round(math.clamp((distance - GONE) / (FULL - GONE), 0, 1) * STEPS) / STEPS
end

function SiteBeams.core(isNext: boolean): number
	return if isNext then CORE else OTHER_CORE
end

-- How much of what is behind it a layer covers, from 0 to 1.
function SiteBeams.opacity(isCore: boolean, isNext: boolean): number
	if isCore then
		return if isNext then 1 else OTHER_CORE_OPACITY
	end
	return if isNext then EDGE_OPACITY else OTHER_EDGE_OPACITY
end

-- The color of the edges of a light whose place has the color r, g, b.
function SiteBeams.edge(r: number, g: number, b: number): (number, number, number)
	local high, low = math.max(r, g, b), math.min(r, g, b)
	local range = high - low
	if range < PALE * high then
		return r * SHADE, g * SHADE, b * SHADE
	end
	local hue = if high == r
		then ((g - b) / range) % 6 / 6
		elseif high == g then ((b - r) / range + 2) / 6
		else ((r - g) / range + 4) / 6
	if hue >= SKY_FROM and hue <= SKY_TO then
		return BLUE[1], BLUE[2], BLUE[3]
	end
	local function full(part: number): number
		return VALUE * (1 - SATURATION * (high - part) / range)
	end
	return full(r), full(g), full(b)
end

function SiteBeams.middle(r: number, g: number, b: number, isNext: boolean): (number, number, number)
	local white = if isNext then WHITE else OTHER_WHITE
	return r + (1 - r) * white, g + (1 - g) * white, b + (1 - b) * white
end

-- How bright a color looks, from 0 to 1 (WCAG's relative luminance).
function SiteBeams.luminance(r: number, g: number, b: number): number
	local function linear(part: number): number
		return if part <= 0.04045 then part / 12.92 else ((part + 0.055) / 1.055) ^ 2.4
	end
	return 0.2126 * linear(r) + 0.7152 * linear(g) + 0.0722 * linear(b)
end

-- How well two colors can be told apart by their brightness: 1 for the same, 21 for black and white.
function SiteBeams.contrast(one: number, other: number): number
	return (math.max(one, other) + 0.05) / (math.min(one, other) + 0.05)
end

-- The color of the letters on a sign that has the place's color r, g, b.
function SiteBeams.letters(r: number, g: number, b: number): (number, number, number)
	local plate = SiteBeams.luminance(r, g, b)
	local dark = SiteBeams.contrast(plate, SiteBeams.luminance(INK[1], INK[2], INK[3]))
	local pale = SiteBeams.contrast(plate, SiteBeams.luminance(PAPER[1], PAPER[2], PAPER[3]))
	-- White letters on a strong color look like the other screens, so they win where both can be read.
	local ink = if pale >= 4.5 or pale > dark then PAPER else INK
	return ink[1], ink[2], ink[3]
end

function SiteBeams.signHeight(distance: number): number
	return math.clamp(distance * SIGN_SHARE, SIGN_LOW, SIGN_HIGH)
end

function SiteBeams.isInside(nearest: number): boolean
	return nearest < INSIDE
end

-- Where on the screen, from left to right, the middle of a sign goes whose light is at `x`: all of it is on the screen.
function SiteBeams.column(x: number, wide: number, screen: number): number
	return math.clamp(x, GAP + wide / 2, screen - GAP - wide / 2)
end

-- Whether a sign lies on none of these pieces. `wasClear` is whether it did the last time.
function SiteBeams.isClear(sign: Sign, pieces: { Box }, wasClear: boolean): boolean
	local gap = if wasClear then 0 else CLEAR
	local besides, over = sign.wide / 2 + gap, sign.high / 2 + gap
	for _, piece in pieces do
		if
			sign.x + besides > piece.left
			and sign.x - besides < piece.right
			and sign.y + over > piece.top
			and sign.y - over < piece.bottom
		then
			return false
		end
	end
	return true
end

-- Whether a sign shows again that had no free spot at `lost`, or always had one. Both are in seconds.
function SiteBeams.isRested(lost: number?, now: number): boolean
	return lost == nil or now - lost >= REST
end

-- The piece of the screen with Roblox's own buttons: everything left of `free`, the free part of its top bar.
function SiteBeams.buttons(free: Box): Box
	return { left = 0, right = free.left, top = free.top, bottom = free.bottom }
end

-- The piece of the screen that stays free around the crosshair, whose mark is `mark`.
function SiteBeams.aim(mark: Box, screen: number): Box
	local x, y = (mark.left + mark.right) / 2, (mark.top + mark.bottom) / 2
	local wide = math.max((mark.right - mark.left) / 2 + screen * AIM, FINGER)
	local high = math.max((mark.bottom - mark.top) / 2 + screen * AIM, FINGER)
	return { left = x - wide, right = x + wide, top = y - high, bottom = y + high }
end

-- How high on the screen the middle of each sign goes, so that no sign covers another or a piece of the fight screen, and none is cut off
-- at the top. `signs` are in order: the first one has the first pick. Each takes the closest free spot, and none moves down to
-- where the pilot aims. One without a free spot is missing in the answer: it stays away. `wasHome` is whether each stood on its light
-- the last time.
function SiteBeams.rows(signs: { Sign }, screen: number, pieces: { Box }, wasHome: { boolean }): { [number]: number }
	local placed: { [number]: number } = {}
	for index, sign in signs do
		local highest = screen * TOP + sign.high / 2
		local home = math.max(sign.y, highest)
		local lowest = math.max(home, screen / 2 - sign.high)
		local spots = { home }
		for _, piece in pieces do
			table.insert(spots, piece.top - CLEAR - sign.high / 2)
			table.insert(spots, piece.bottom + CLEAR + sign.high / 2)
		end
		for other, at in placed do
			local apart = (signs[other].high + sign.high) / 2 + GAP + 1
			table.insert(spots, at - apart)
			table.insert(spots, at + apart)
		end
		local found: number? = nil
		for at, y in spots do
			local isCloser = not found or math.abs(y - home) < math.abs(found - home)
			if not isCloser or y < highest or y > lowest then
				continue
			end
			local here = { x = sign.x, y = y, wide = sign.wide, high = sign.high }
			local isFree = SiteBeams.isClear(here, pieces, at > 1 or wasHome[index])
			for other, taken in placed do
				local besides = signs[other]
				isFree = isFree
					and (
						math.abs(besides.x - sign.x) >= (besides.wide + sign.wide) / 2 + GAP
						or math.abs(taken - y) >= (besides.high + sign.high) / 2 + GAP
					)
			end
			found = if isFree then y else found
		end
		if found then
			placed[index] = found
		end
	end
	return placed
end

return SiteBeams
