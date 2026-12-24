--!strict
-- Robocraft's mouse aim: while a pilot drives, the mouse turns the view and the crosshair stays in the middle.
local MouseAim = {}

-- How far the view turns for each pixel the mouse moves, in radians, sideways and up or down.
local SIDEWAYS, UPWARD = math.rad(0.5), math.rad(0.4)
-- How far the pilot can look up or down, in radians.
MouseAim.STEEPEST = math.rad(80)

export type Facts = {
	-- Whether the player sits in a mech that still exists.
	isPiloting: boolean,
	-- Whether they play with a mouse. Touch screens and gamepads turn the view their own way.
	usesMouse: boolean,
	-- Whether something is up that needs a cursor: a window, a wheel, a scene, the builder, the chat or Roblox's menu.
	needsCursor: boolean,
	-- Whether they hold the key that frees the cursor.
	freesCursor: boolean,
}

-- Whether the mouse stays in the middle of the screen and turns the view.
function MouseAim.holds(facts: Facts): boolean
	return facts.isPiloting and facts.usesMouse and not facts.needsCursor and not facts.freesCursor
end

-- The view after the mouse moved `x` pixels to the right and `y` down. Pitch is up from level and yaw is to the left,
-- in radians, as Roblox counts them.
function MouseAim.turn(pitch: number, yaw: number, x: number, y: number): (number, number)
	return math.clamp(pitch - y * UPWARD, -MouseAim.STEEPEST, MouseAim.STEEPEST), yaw - x * SIDEWAYS
end

-- The view after something else turned it from one to another, here `speed` times as far: the player's look speed for a
-- stick or a touch. It goes the short way round.
function MouseAim.paced(
	fromPitch: number,
	fromYaw: number,
	toPitch: number,
	toYaw: number,
	speed: number
): (number, number)
	local turned = (toYaw - fromYaw + math.pi) % (2 * math.pi) - math.pi
	local pitch = fromPitch + (toPitch - fromPitch) * speed
	return math.clamp(pitch, -MouseAim.STEEPEST, MouseAim.STEEPEST), fromYaw + turned * speed
end

return MouseAim
