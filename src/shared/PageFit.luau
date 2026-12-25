--!strict
-- Where a page of the shop puts its 3D view and its panel. They stand side by side, except where that would leave the
-- panel too narrow to read, as on an upright phone. There the view goes on top, and the panel below it over the full
-- width. All sizes are in the units that offsets use.
local PageFit = {}

-- The narrowest panel beside the view. Narrower ones break words such as "MOVEMENT" over two lines.
local LEAST_PANEL = 250
-- The part of the height the view takes on top, and its least height. The buttons in it need their room.
local VIEW_SHARE, LEAST_VIEW = 0.38, 220

-- How tall the view on top is, or nil where the two stand side by side. `width` and `height` are the page's room, and
-- `panel` is the width the panel would have beside the view.
function PageFit.top(width: number, height: number, panel: number): number?
	if panel >= LEAST_PANEL or height <= width then
		return nil
	end
	-- The panel always gets at least half.
	return math.floor(math.min(math.max(height * VIEW_SHARE, LEAST_VIEW), height / 2))
end

-- How tall the list of a page is. `most` is the room for it and the `buttons` below it, and `whole` is what is in the
-- list. The list scrolls where it gets less than that, and the buttons, such as BUY, always stay in sight.
function PageFit.list(most: number, whole: number, buttons: number): number
	return math.max(math.min(whole, most - buttons), 0)
end

return PageFit
