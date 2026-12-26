--!strict
-- How wide and how clear the light over a place of the arena is, by how far away the player is. The light shows the way from
-- anywhere on the map, so it's a thin line on the screen from every distance. Up close it would be a wall of colored glass
-- across the view, so there it goes out: whoever stands under the mast has found the place.
local SiteBeams = {}

-- The bright middle is this share of the distance wide, which is about 5 pixels on a screen that is 900 high, and never
-- narrower or wider than this, in studs.
local SHARE, THINNEST, WIDEST = 0.0075, 5, 55
-- It starts to show from this far on, and shines in full from this far on.
local GONE, FULL = 500, 1500
-- It changes in this many steps, so most beams don't change at all while a mech walks.
local STEPS = 10
-- Six equal lines in the sky say nothing about where to go. Only the light over the next place shines in full, and the others are this
-- much thinner and fainter.
local OTHER_WIDTH, OTHER_STRENGTH = 0.55, 0.4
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
function SiteBeams.strength(distance: number, isNext: boolean): number
	local share = math.round(math.clamp((distance - GONE) / (FULL - GONE), 0, 1) * STEPS) / STEPS
	return share * if isNext then 1 else OTHER_STRENGTH
end

return SiteBeams
