--!strict
-- Distances that were chosen for mechs up to 120 studs grow with a bigger one, so it gets the same room around it. Justin
-- chose on 2026-12-24 that mechs can be 33 cubes, as in Robocraft. How the distances grow is Claude's choice.
local CameraFrame = require("./CameraFrame")

local MechSize = {}

local TUNED_FOR = 120

-- How much farther each side of a mech this long is from its middle than on the biggest one the distances were made for.
function MechSize.past(longest: number): number
	return math.max(longest - TUNED_FOR, 0) / 2
end

-- The same for a mech in the world, with the parts it has left.
function MechSize.beyond(mech: Instance): number
	local size = mech:GetAttribute("Size")
	return if type(size) == "number" then MechSize.past(size) else 0
end

-- How much farther back than usual the camera can hang, because the mech that it follows is so big.
function MechSize.pulledBack(camera: Camera): number
	local subject = camera.CameraSubject
	local mech = subject and subject.Parent
	if not mech then
		return 0
	end
	local _, farthest = CameraFrame.range(MechSize.beyond(mech))
	local _, usual = CameraFrame.range(0)
	return farthest - usual
end

-- How far away a mech looks: one twice as big as the distances were made for looks half as far.
function MechSize.looksAway(mech: Instance, distance: number): number
	return distance * TUNED_FOR / (TUNED_FOR + 2 * MechSize.beyond(mech))
end

return MechSize
