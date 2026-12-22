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

export type Box = { index: number, frame: CFrame, size: Vector3 }
export type Pair = { one: Box, other: Box, at: Vector3 }

-- How far apart two boxes can be and still touch, in studs. Mechs move on a little before Roblox says they hit.
local SLACK = 0.5

local function gapBetween(one: Box, other: Box): number
	local point = settle(one.frame, one.size, other.frame, other.size)
	return (point - nearest(one.frame, one.size, point)).Magnitude
end

-- Two blocks touched that can each stand for several cubes. Returns every two parts of them that touch and where, or
-- only the closest two if none quite do.
function Contact.pairs(ones: { Box }, others: { Box }): { Pair }
	local found: { Pair } = {}
	local best: Pair?, closest = nil, math.huge
	for _, one in ones do
		for _, other in others do
			local gap = if #ones * #others == 1 then 0 else gapBetween(one, other)
			if gap <= SLACK or gap < closest then
				local at = Contact.between(one.frame, one.size, other.frame, other.size)
				local pair = { one = one, other = other, at = at }
				if gap <= SLACK then
					table.insert(found, pair)
				end
				if gap < closest then
					best, closest = pair, gap
				end
			end
		end
	end
	return if #found == 0 and best then { best } else found
end

return Contact
