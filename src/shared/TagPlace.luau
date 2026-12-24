--!strict
-- Keeps the tags over mechs apart on the screen, so two squadmates side by side can both be read.
local ScreenFit = require("./ScreenFit")

local TagPlace = {}

-- The least room between two tags, in pixels.
local GAP = 2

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
