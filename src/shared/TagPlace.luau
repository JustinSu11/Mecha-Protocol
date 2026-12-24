--!strict
-- Where the tags over mechs go on the screen, in pixels: clear of the lines and pictures at its top, and apart from each
-- other, so two squadmates side by side can both be read.
local ScreenFit = require("./ScreenFit")

local TagPlace = {}

-- A tag, and the highest it may go.
export type Tag = ScreenFit.Box & { highest: number }

-- The least room between two tags, in pixels.
local GAP = 2
-- The least room to the top of the screen and to what stands there, in pixels.
local MARGIN = 4
-- This far beside a picture a tag starts to come down, so it slides below it and never jumps.
local SLIDE = 24

-- The place of a tag over a mech at `x`, whose top is at `top` and whose middle at `middle`. The top of a mech close by
-- is above the screen, so its tag comes down onto it, and below `blockers`, which stand at the top of the screen. It
-- stays with its mech: it hangs right under the middle at most, never goes to the side, where it would seem to be another
-- mech's, and leaves the screen with its mech. A small step of the mech is always a small step of its tag.
function TagPlace.over(
	x: number,
	top: number,
	middle: number,
	width: number,
	height: number,
	screenWidth: number,
	blockers: { ScreenFit.Box }
): Tag
	local furthest = screenWidth - width + math.max(x - screenWidth, 0)
	local left = math.max(math.min(x, 0), math.min(x - width / 2, furthest))
	local highest = MARGIN
	for _, box in blockers do
		local beside = math.max(box.x - left - width, left - box.x - box.width, 0)
		local below = box.y + box.height + MARGIN
		highest = math.max(highest, MARGIN + (below - MARGIN) * (1 - beside / SLIDE))
	end
	highest = math.min(highest, middle)
	return { x = left, y = math.max(top - height, highest), width = width, height = height, highest = highest }
end

local function areInLine(one: ScreenFit.Box, other: ScreenFit.Box): boolean
	return one.x < other.x + other.width and other.x < one.x + one.width
end

-- Moves tags up until none covers another. The first one stays where it is, so pass the closest mech first. Where there
-- is no room above, the ones below go down instead.
function TagPlace.stack(tags: { Tag })
	for index, tag in tags do
		-- Every step goes above one of the tags before it, so it ends.
		for _ = 1, index do
			local above: number? = nil
			for other = 1, index - 1 do
				local box = tags[other]
				if areInLine(tag, box) and tag.y < box.y + box.height and box.y < tag.y + tag.height then
					above = math.min(above or math.huge, box.y - GAP - tag.height)
				end
			end
			if not above then
				break
			end
			tag.y = above
		end
	end
	local fromTop = table.clone(tags)
	table.sort(fromTop, function(a: Tag, b: Tag)
		return a.y < b.y
	end)
	for index, tag in fromTop do
		tag.y = math.max(tag.y, tag.highest)
		for other = 1, index - 1 do
			local box = fromTop[other]
			if areInLine(tag, box) and tag.y < box.y + box.height then
				tag.y = box.y + box.height + GAP
			end
		end
	end
end

return TagPlace
