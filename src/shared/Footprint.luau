--!strict
-- How a footprint lies on the ground, also on a slope.
local Footprint = {}

-- How far a print floats over the ground, in studs, so that the two don't flicker.
local LIFT = 0.2

-- Its +Z points out of the ground, like an Impact's, and its +Y points where the foot does.
function Footprint.frame(ground: Vector3, normal: Vector3, forward: Vector3): CFrame
	local along = forward - normal * forward:Dot(normal)
	local up = if along.Magnitude > 1e-3 then along.Unit else normal:Cross(Vector3.xAxis)
	return CFrame.lookAt(ground + normal * LIFT, ground - normal, up)
end

return Footprint
