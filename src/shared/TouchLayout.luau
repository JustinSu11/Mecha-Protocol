--!strict
-- Where the pilot's buttons go on a touch screen, in pixels from the top left of Roblox's frame for them.
local TouchLayout = {}

TouchLayout.SIZE = 48

export type Spot = { x: number, y: number }

-- `width` is the room from the left of that frame to the right of the screen. It is narrow when a phone is upright.
function TouchLayout.spots(width: number): { [string]: Spot }
	local fire = math.min(114, width - TouchLayout.SIZE - 8)
	local other = math.min(26, width - 2 * TouchLayout.SIZE - 17)
	return {
		Fire = { x = fire, y = 10 },
		Boost = { x = other, y = 10 },
		Repair = { x = other, y = 74 },
		-- Only a mech with skating legs has this one.
		Skate = { x = fire, y = 74 },
		-- Only a mech with an ability part has this one.
		Ability = { x = other, y = 138 },
	}
end

return TouchLayout
