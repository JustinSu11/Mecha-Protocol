--!strict
-- Where the tags over mechs go on the screen, in pixels: clear of the lines and pictures at its top, and apart from each
-- other, so two squadmates side by side can both be read.
local ScreenFit = require("./ScreenFit")

local TagPlace = {}

-- The least room between two tags, in pixels.
local GAP = 2
-- The least room to the edges of the screen and to what stands at its top, in pixels.
local MARGIN = 4

-- The left and the top edge of a tag over a mech at `x`, whose top is at `top` and whose middle at `middle`. The top of a
-- mech close by is above the screen, so its tag comes down onto it. It also goes below `blockers`, but stays with its
-- mech: it hangs right under the middle at most. A tag never goes to the side, where it would seem to be another mech's.
function TagPlace.over(
	x: number,
	top: number,
	middle: number,
	width: number,
	height: number,
	screenWidth: number,
	blockers: { ScreenFit.Box }
): (number, number)
	-- The mech itself is off the screen, and so is its tag.
	if x < 0 or x > screenWidth or middle < 0 then
		return x - width / 2, math.min(top, middle) - height
	end
	local left = math.max(0, math.min(x - width / 2, screenWidth - width))
	local start = math.max(top - height, MARGIN)
	local at = start
	-- Every step goes below one blocker, so it ends.
	for _ = 1, #blockers do
		for _, box in blockers do
			local beside = left >= box.x + box.width or box.x >= left + width
			if not beside and at < box.y + box.height and box.y < at + height then
				at = box.y + box.height + MARGIN
			end
		end
	end
	return left, if at <= middle then at else math.min(start, middle)
end

-- Moves tags up until none covers another. The first one stays where it is, so pass the closest mech first.
function TagPlace.stack(tags: { ScreenFit.Box })
	for index, tag in tags do
		-- Every step goes above one of the tags before it, so it ends.
		for _ = 1, index do
			local highest: number? = nil
			for other = 1, index - 1 do
				local box = tags[other]
				local beside = tag.x >= box.x + box.width or box.x >= tag.x + tag.width
				if not beside and tag.y < box.y + box.height and box.y < tag.y + tag.height then
					highest = math.min(highest or math.huge, box.y - GAP - tag.height)
				end
			end
			if not highest then
				break
			end
			tag.y = highest
		end
	end
end

return TagPlace
