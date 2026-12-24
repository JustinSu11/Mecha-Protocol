--!strict
-- Build mode's buttons on a controller. Justin picked "Like Robocraft on Xbox": the right trigger places, the left one
-- removes, the bumpers turn the part. The left stick flies, the right one looks, A and B go up and down.
local PadBuild = {}

PadBuild.BUTTONS = {
	place = Enum.KeyCode.ButtonR2,
	remove = Enum.KeyCode.ButtonL2,
	turnBack = Enum.KeyCode.ButtonL1,
	turn = Enum.KeyCode.ButtonR1,
	up = Enum.KeyCode.ButtonA,
	down = Enum.KeyCode.ButtonB,
	parts = Enum.KeyCode.ButtonY,
	pick = Enum.KeyCode.ButtonX,
	mirror = Enum.KeyCode.DPadUp,
	undo = Enum.KeyCode.DPadDown,
	slotBefore = Enum.KeyCode.DPadLeft,
	slotAfter = Enum.KeyCode.DPadRight,
	paint = Enum.KeyCode.ButtonL3,
	center = Enum.KeyCode.ButtonR3,
}

-- Seconds the button that centers the view is held to test the mech in the yard.
PadBuild.TEST_HOLD = 0.8

-- The sticks rest inside this. Past it a small push is slow, so the crosshair can be aimed at one cell.
local REST = 0.15

-- How fast a stick at this place moves, from 0 to 1 in each direction.
function PadBuild.stick(x: number, y: number): (number, number)
	local push = math.sqrt(x * x + y * y)
	if push <= REST then
		return 0, 0
	end
	local speed = math.min((push - REST) / (1 - REST), 1) ^ 2
	return x / push * speed, y / push * speed
end

-- The mirror goes from off to the middle, then half a cell to the right, then off, as on Robocraft's Xbox version.
-- Returns whether it is on and where it runs, in half cells from the middle of the mech.
function PadBuild.nextMirror(isOn: boolean, line: number): (boolean, number)
	if not isOn then
		return true, 0
	elseif line == 0 then
		return true, 1
	end
	return false, 0
end

return PadBuild
