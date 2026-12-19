--!strict
-- Where two blocks touch. Roblox only says that they do.
local Contact = {}

-- More than enough to settle for blocks that cross each other.
local ROUNDS = 4
-- A corner this close to the other block touches it, in studs. The wider one is for blocks that moved on since they hit,
-- and only counts when no corner is exactly there.
local TOUCHES = { 0.05, 0.5 }
local ENDS = { -0.5, 0.5 }

-- The spot inside a block that is closest to `point`.
local function nearest(frame: CFrame, size: Vector3, point: Vector3): Vector3
	local at = frame:PointToObjectSpace(point)
	return frame
		* Vector3.new(
			math.clamp(at.X, -size.X / 2, size.X / 2),
			math.clamp(at.Y, -size.Y / 2, size.Y / 2),
			math.clamp(at.Z, -size.Z / 2, size.Z / 2)
		)
end

-- Adds up the corners of one block that touch the other.
local function corners(
	frame: CFrame,
	size: Vector3,
	otherFrame: CFrame,
	otherSize: Vector3,
	touch: number
): (Vector3, number)
	local sum, count = Vector3.zero, 0
	for _, x in ENDS do
		for _, y in ENDS do
			for _, z in ENDS do
				local corner = frame * (size * Vector3.new(x, y, z))
				if (corner - nearest(otherFrame, otherSize, corner)).Magnitude <= touch then
					sum += corner
					count += 1
				end
			end
		end
	end
	return sum, count
end

-- Starts between the two middles and moves to the closest spot of one block and then the other, until it is in both.
local function settle(frame: CFrame, size: Vector3, otherFrame: CFrame, otherSize: Vector3): Vector3
	local point = (frame.Position + otherFrame.Position) / 2
	for _ = 1, ROUNDS do
		point = nearest(otherFrame, otherSize, nearest(frame, size, point))
	end
	return point
end

-- The middle of all corners that touch. Blocks that only cross have none there, so those are estimated. Both blocks
-- count the same, because Roblox may name either one first.
function Contact.between(frame: CFrame, size: Vector3, otherFrame: CFrame, otherSize: Vector3): Vector3
	for _, touch in TOUCHES do
		local sum, count = corners(frame, size, otherFrame, otherSize, touch)
		local otherSum, otherCount = corners(otherFrame, otherSize, frame, size, touch)
		if count + otherCount > 0 then
			return (sum + otherSum) / (count + otherCount)
		end
	end
	local one = settle(frame, size, otherFrame, otherSize)
	return (one + settle(otherFrame, otherSize, frame, size)) / 2
end

return Contact
