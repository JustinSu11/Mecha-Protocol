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
-- Two ways of working out the same distance differ by less than this.
local ROUNDING = 1e-3
-- Blocks that touched are never this far apart. It ends the search if a place isn't a number.
local FARTHEST = 1e4

local function gapBetween(one: Box, other: Box): number
	local point = settle(one.frame, one.size, other.frame, other.size)
	return (point - nearest(one.frame, one.size, point)).Magnitude
end

-- The corners of the space a box fills, along the sides of `space`: lowest x, y and z, then highest. Nothing in the box
-- is outside it, so two boxes are never closer than these are.
local function span(space: CFrame, box: Box): { number }
	local x, y, z, xx, xy, xz, yx, yy, yz, zx, zy, zz = space:ToObjectSpace(box.frame):GetComponents()
	local size = box.size
	local a, b, c = size.X / 2, size.Y / 2, size.Z / 2
	local wide = math.abs(xx) * a + math.abs(xy) * b + math.abs(xz) * c
	local high = math.abs(yx) * a + math.abs(yy) * b + math.abs(yz) * c
	local deep = math.abs(zx) * a + math.abs(zy) * b + math.abs(zz) * c
	return { x - wide, y - high, z - deep, x + wide, y + high, z + deep }
end

-- How far apart two spans are, squared.
local function apart(a: { number }, b: { number }): number
	local x = math.max(a[1] - b[4], b[1] - a[4], 0)
	local y = math.max(a[2] - b[5], b[2] - a[5], 0)
	local z = math.max(a[3] - b[6], b[3] - a[6], 0)
	return x * x + y * y + z * z
end

-- The span around all of them.
local function around(spans: { { number } }): { number }
	local all = table.clone(spans[1])
	for _, one in spans do
		for side = 1, 3 do
			all[side] = math.min(all[side], one[side])
			all[side + 3] = math.max(all[side + 3], one[side + 3])
		end
	end
	return all
end

-- Calls `try` for every two boxes that may be within `reach` of each other, in the order of the lists. A block can stand for hundreds of cubes, so those that can't reach the other block at all are left out first.
local function near(ones: { Box }, others: { Box }): (reach: number, try: (Box, Box, number) -> ()) -> ()
	local oneSpace, otherSpace = ones[1].frame, others[1].frame
	local ownSpans: { { number } }, oneSpans: { { number } } = {}, {}
	local otherSpans: { { number } }, farSpans: { { number } } = {}, {}
	for i, box in ones do
		ownSpans[i], oneSpans[i] = span(oneSpace, box), span(otherSpace, box)
	end
	for i, box in others do
		otherSpans[i], farSpans[i] = span(otherSpace, box), span(oneSpace, box)
	end
	local oneBounds, otherBounds = around(ownSpans), around(otherSpans)
	return function(reach: number, try: (Box, Box, number) -> ())
		local most = (reach + ROUNDING) ^ 2
		local close: { number } = {}
		for i in others do
			if apart(farSpans[i], oneBounds) <= most then
				table.insert(close, i)
			end
		end
		for i, one in ones do
			local mine = oneSpans[i]
			if apart(mine, otherBounds) > most then
				continue
			end
			for _, at in close do
				local lower = apart(mine, otherSpans[at])
				if lower <= most then
					try(one, others[at], lower)
				end
			end
		end
	end
end

-- Two blocks touched that can each stand for several cubes. Returns every two parts of them that touch and where, or
-- only the closest two if none quite do. Two that `traded` says yes to are left out, before the slow work on them. They
-- still count as touching, so no other two take their place.
function Contact.pairs(ones: { Box }, others: { Box }, traded: ((number, number) -> boolean)?): { Pair }
	local found: { Pair } = {}
	local function skip(one: Box, other: Box): boolean
		return traded ~= nil and traded(one.index, other.index)
	end
	local function add(one: Box, other: Box)
		local at = Contact.between(one.frame, one.size, other.frame, other.size)
		table.insert(found, { one = one, other = other, at = at })
	end
	if #ones == 0 or #others == 0 then
		return found
	end
	-- Two single parts that Roblox says touch do.
	if #ones * #others == 1 then
		if not skip(ones[1], others[1]) then
			add(ones[1], others[1])
		end
		return found
	end
	local each = near(ones, others)
	local skipped: { { Box } } = {}
	each(SLACK, function(one: Box, other: Box)
		if skip(one, other) then
			table.insert(skipped, { one, other })
		elseif gapBetween(one, other) <= SLACK then
			add(one, other)
		end
	end)
	if #found > 0 then
		return found
	end
	for _, pair in skipped do
		if gapBetween(pair[1], pair[2]) <= SLACK then
			return found
		end
	end
	-- None quite touch. Looks further and further out, until the closest two can't be beaten.
	local reach = SLACK
	local best: { Box }?, closest = nil, math.huge
	while closest > reach and reach < FARTHEST do
		reach *= 4
		each(reach, function(one: Box, other: Box, lower: number)
			if lower <= (closest + ROUNDING) ^ 2 then
				local gap = gapBetween(one, other)
				if gap < closest then
					best, closest = { one, other }, gap
				end
			end
		end)
	end
	if best and not skip(best[1], best[2]) then
		add(best[1], best[2])
	end
	return found
end

return Contact
