--!strict
-- Where the buttons at the left edge of the screen go, in pixels from the top to the middle of each.
local EdgeColumn = {}

EdgeColumn.HEIGHT = 44
-- From one button to the next where there is room, and the least room to the edges of the screen.
local SPACING, EDGE = 50, 2
-- The rows on foot, counted from the middle of the screen. In a mech there are three: leaving it, Shop and Invite.
local FIRST, LAST, LAST_PILOTING = -3, 2, 2
-- A pilot steers with the left thumb in this much of the bottom of a phone.
local THUMB = 96

-- `row` counts down from the middle of the screen. In a mech, row 0 is for leaving it.
function EdgeColumn.middle(row: number, height: number, isPiloting: boolean): number
	local half = EdgeColumn.HEIGHT / 2
	local spacing = math.min(SPACING, (height - EdgeColumn.HEIGHT - 2 * EDGE) / (LAST - FIRST))
	local y = height / 2 + row * spacing
	if isPiloting then
		return y + math.min(0, height - THUMB - half - (height / 2 + LAST_PILOTING * spacing))
	end
	return y + math.max(0, EDGE + half - (height / 2 + FIRST * spacing))
end

-- The row of a button in a mech, where leaving it comes first.
function EdgeColumn.pilotRow(slot: number): number
	return math.max(slot, 1)
end

return EdgeColumn
