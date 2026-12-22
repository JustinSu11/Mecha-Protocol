--!strict
-- Where the pilot's buttons go on a touch screen, in pixels from the top left of Roblox's frame for them.
local TouchLayout = {}

TouchLayout.SIZE = 48
-- From the top of one row to the next, and the least room to Roblox's own Jump button.
local ROW, GAP = 64, 8

export type Spot = { x: number, y: number }
-- What there is around that frame, counted from its top left like the spots. `width` goes to the right of the screen
-- and is narrow when a phone is upright. `top` and `bottom` are the edges of the screen that a finger can reach.
export type Jump = { x: number, y: number, size: number }
export type Room = { width: number, top: number, bottom: number, jump: Jump? }

-- The ability, Boost and Repair are on the left, and Fire and Skate or Sink on the right, above Jump.
function TouchLayout.spots(room: Room): { [string]: Spot }
	local size, jump = TouchLayout.SIZE, room.jump
	local right = math.min(114, room.width - size - 8)
	local left = math.min(26, room.width - 2 * size - 17)
	local middle = math.min(10, room.bottom - size - ROW)
	if jump then
		left = math.min(left, jump.x - size - GAP)
		if right + size + GAP > jump.x then
			middle = math.min(middle, jump.y - size - GAP)
		end
	end
	middle = math.max(middle, room.top + ROW)
	-- Beside Jump and level with its bottom, below the buttons that a low screen has at the right edge in the hangar.
	local emote = if jump
		then { x = jump.x - size - GAP, y = jump.y + jump.size - size }
		else { x = right, y = room.bottom - size - GAP }
	return {
		-- Only a mech with an ability part has this one.
		Ability = { x = left, y = middle - ROW },
		Boost = { x = left, y = middle },
		Repair = { x = left, y = middle + ROW },
		Fire = { x = right, y = middle - ROW },
		-- Only a mech with skating legs has this one.
		Skate = { x = right, y = middle },
		-- Only a mech on nothing but hover pads has this one, and it never has skating legs, so it takes Skate's place.
		Sink = { x = right, y = middle },
		-- Only a pilot on foot has this one, and they have none of the others.
		Emote = emote,
	}
end

return TouchLayout
