--!strict
-- Where the pilot's buttons go on a touch screen, in pixels from the top left of Roblox's frame for them.
local TouchLayout = {}

TouchLayout.SIZE = 48
-- Fire is the button a pilot holds most, so it is the biggest one.
TouchLayout.FIRE_SIZE = 84
-- From the top of one row to the next, and the least room to Roblox's own Jump button.
local ROW, GAP = 64, 8
-- How far the outer edges of Jump are from the right and the bottom of the screen, on a phone and on anything bigger.
-- The thumbstick is as far from the left. Roblox takes the big one when both sides are longer than this, in pixels.
local BIG_SCREEN = 500
local JUMP_SIDE, JUMP_UP, BIG_JUMP_SIDE, BIG_JUMP_UP = 95, 90, 170, 210

export type Spot = { x: number, y: number, size: number }
-- What there is around that frame, counted from its top left like the spots. `width` goes to the right of the screen
-- and is narrow when a phone is upright. `top` and `bottom` are the edges of the screen that a finger can reach.
export type Jump = { x: number, y: number, size: number }
export type Room = { width: number, top: number, bottom: number, jump: Jump? }

-- The ability, Boost and Repair are on the left, with Spot beside Boost, and Fire and Skate or Sink on the right, above
-- Jump.
function TouchLayout.spots(room: Room): { [string]: Spot }
	local size, jump = TouchLayout.SIZE, room.jump
	local right = math.min(114, room.width - size - 8)
	local left = math.min(26, room.width - 2 * size - 17)
	local middle = math.min(10, room.bottom - size - ROW)
	if jump then
		left = math.min(left, jump.x - size - GAP)
		-- Fire sticks out past the button below it.
		if right + (size + TouchLayout.FIRE_SIZE) / 2 + GAP > jump.x then
			middle = math.min(middle, jump.y - size - GAP)
		end
	end
	middle = math.max(middle, room.top + ROW)
	-- Fire is centered over the button below it.
	local fire = TouchLayout.FIRE_SIZE
	local fireLeft, fireTop = math.min(right - (fire - size) / 2, room.width - fire - 4), middle - GAP - fire
	if fireLeft < left + size + GAP then
		-- A narrow phone has no room for it beside the ability, so it goes above.
		fireTop = middle - ROW - GAP - fire
	end
	if fireTop < room.top then
		-- No room there either, so it shrinks to fit.
		fire = math.min(fire, room.width - left - size - GAP - 4, middle - GAP - room.top)
		fireLeft, fireTop = room.width - fire - 4, middle - GAP - fire
	end
	-- Beside Jump and level with its bottom, below the buttons that a low screen has at the right edge in the hangar.
	local emote = if jump
		then { x = jump.x - size - GAP, y = jump.y + jump.size - size, size = size }
		else { x = right, y = room.bottom - size - GAP, size = size }
	return {
		-- Only a mech with an ability part has this one.
		Ability = { x = left, y = middle - ROW, size = size },
		Boost = { x = left, y = middle, size = size },
		Repair = { x = left, y = middle + ROW, size = size },
		Spot = { x = left - ROW, y = middle, size = size },
		Fire = { x = fireLeft, y = fireTop, size = fire },
		-- Only a mech with skating legs has this one.
		Skate = { x = right, y = middle, size = size },
		-- For a mech on hover pads, on legs that crouch, or in the air. It takes Skate's place, which only works on the ground.
		Sink = { x = right, y = middle, size = size },
		-- Only a pilot on foot has this one, and they have none of the others.
		Emote = emote,
	}
end

-- How far from the bottom of the screen something `wide` pixels wide in the middle sits: `edge`, or above the
-- thumbstick and Jump where a phone is too narrow to have it between them.
function TouchLayout.middleUp(width: number, height: number, wide: number, edge: number): number
	local isBig = math.min(width, height) > BIG_SCREEN
	local side = if isBig then BIG_JUMP_SIDE else JUMP_SIDE
	if (width - wide) / 2 >= side + GAP then
		return edge
	end
	return (if isBig then BIG_JUMP_UP else JUMP_UP) + GAP
end

-- How wide something in the middle of a phone's lower edge may be, so it ends before the emote button beside Jump.
function TouchLayout.middleWide(width: number): number
	return width - 2 * (JUMP_SIDE + GAP + TouchLayout.SIZE + GAP)
end

return TouchLayout
