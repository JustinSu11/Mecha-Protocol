--!strict
-- Where two blocks touch. Roblox only says that they do.
local Contact = {}

-- More than enough to settle for blocks that touch.
local ROUNDS = 4

-- The spot inside a block that is closest to `point`.
local function nearest(frame: CFrame, size: Vector3, point: Vector3): Vector3
	local at = frame:PointToObjectSpace(point)
	return frame:PointToWorldSpace(
		Vector3.new(
			math.clamp(at.X, -size.X / 2, size.X / 2),
			math.clamp(at.Y, -size.Y / 2, size.Y / 2),
			math.clamp(at.Z, -size.Z / 2, size.Z / 2)
		)
	)
end

-- Starts between the two middles and moves to the closest spot of one block and then the other, until it is in both.
function Contact.between(frame: CFrame, size: Vector3, otherFrame: CFrame, otherSize: Vector3): Vector3
	local point = (frame.Position + otherFrame.Position) / 2
	for _ = 1, ROUNDS do
		point = nearest(otherFrame, otherSize, nearest(frame, size, point))
	end
	return point
end

return Contact
