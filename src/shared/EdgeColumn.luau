--!strict
-- Where the buttons at the edges of the screen go, in pixels from the top to the middle of each. They are one column at
-- the left. On foot on a low screen, the last three go below the Leaderboard button at the right instead.
local EdgeColumn = {}

EdgeColumn.HEIGHT = 44
-- From one button to the next where there is room, and the least room to the top of the screen.
local SPACING, EDGE = 50, 2
-- The rows on foot, counted from the middle of the screen. In a mech there are three: leaving it, Shop and Invite.
local FIRST, LAST, LAST_PILOTING = -3, 3, 2
-- The last row that always stays at the left.
local LAST_LEFT = 0
-- The player steers with the left thumb in this much of the bottom of a phone.
local THUMB = 96
-- Where the Leaderboard button ends at the right, the gap under it where there is room, and from one button there to
-- the next.
local RIGHT_TOP, RIGHT_GAP, RIGHT_SPACING = 50, 7, 46

-- The player's level and Scrap sit at the top right where the screen has room beside the next match and no menu button
-- is at the right. That takes this width. Everything else there starts below them: the top edge, and below that row.
local LEVEL_NEEDS, TOP, BELOW_LEVEL = 900, 10, 50

function EdgeColumn.hasLevel(width: number, height: number): boolean
	return width >= LEVEL_NEEDS and not EdgeColumn.isRight(LAST, height, false)
end

-- Where the Leaderboard button starts at the top right.
function EdgeColumn.topRight(width: number, height: number): number
	return if EdgeColumn.hasLevel(width, height) then BELOW_LEVEL else TOP
end

-- The Leaderboard button and STATS beside it take this much of the top right, with a gap. A narrower screen than this
-- has them at the left instead.
local TOP_BUTTONS, TOP_NARROW = 288, 500

-- The middle of the match clock's plate at the very top, `plate` wide. It is the screen's middle, or further left where
-- the plate would touch STATS.
function EdgeColumn.clock(width: number, plate: number): number
	return if width < TOP_NARROW then width / 2 else math.min(width / 2, width - TOP_BUTTONS - plate / 2)
end

-- Whether a button goes to the right, because the whole column doesn't fit above the thumb.
function EdgeColumn.isRight(row: number, height: number, isPiloting: boolean): boolean
	local lowest = height / 2 + LAST * SPACING + EdgeColumn.HEIGHT / 2
	return not isPiloting and row > LAST_LEFT and lowest > height - THUMB
end

-- `row` counts down from the middle of the screen. In a mech, row 0 is for leaving it.
function EdgeColumn.middle(row: number, height: number, isPiloting: boolean): number
	if EdgeColumn.isRight(row, height, isPiloting) then
		local room = height - THUMB - RIGHT_TOP - EdgeColumn.HEIGHT
		local steps = LAST - LAST_LEFT - 1
		local apart = math.min(RIGHT_SPACING, room // steps)
		local gap = math.min(RIGHT_GAP, room - steps * apart)
		return RIGHT_TOP + gap + EdgeColumn.HEIGHT / 2 + (row - LAST_LEFT - 1) * apart
	end
	local half = EdgeColumn.HEIGHT / 2
	local spacing = math.min(SPACING, (height - THUMB - EdgeColumn.HEIGHT - EDGE) / (LAST_LEFT - FIRST))
	if isPiloting then
		return math.min(height / 2 + row * spacing, height - THUMB - half - (LAST_PILOTING - row) * spacing)
	end
	return math.max(height / 2 + FIRST * SPACING, EDGE + half) + (row - FIRST) * spacing
end

-- The row of a button in a mech, where leaving it comes first.
function EdgeColumn.pilotRow(slot: number): number
	return math.max(slot, 1)
end

return EdgeColumn
