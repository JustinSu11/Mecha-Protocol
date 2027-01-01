--!strict
-- When the starter pack shows in the hangar, and where there is room for it.
local StarterTiming = {}

-- After the second finished match they know what parts and Scrap are for. A guess to test: no source gives a number.
StarterTiming.FIGHTS = 2
-- A phone's jump button takes this much of the bottom, and other screens keep a little room.
local LOW, JUMP, ROOM = 500, 96, 10

function StarterTiming.isDue(fights: number, hasPack: boolean): boolean
	return fights >= StarterTiming.FIGHTS and not hasPack
end

-- Whether a card `tall` pixels high fits at `top`. Never on an upright phone, whose lines are as wide as the screen.
function StarterTiming.fits(width: number, height: number, top: number, tall: number): boolean
	if width < LOW then
		return false
	end
	return top + tall <= height - (if height < LOW then JUMP else ROOM)
end

return StarterTiming
