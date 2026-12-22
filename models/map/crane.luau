--!nocheck
-- The size of the arena's scrapyard cranes, what hangs over the ground, and the check that mechs fit under it.
-- landmarks.luau builds the cranes from this, and tests/crane.luau runs it outside Studio.

local Crane = {}

-- How tall the mast stands, how far the jib reaches, and how far down the wreck hangs below it.
Crane.MAST = 440
Crane.JIB = 460
Crane.CABLE = 130
-- Where along the jib the wreck hangs.
Crane.REACH = Crane.JIB * 0.7
-- A mech can be 120 studs tall (DESIGN.md, "Scale"). The rest is room for the slope it drives on. Danny's agent asked
-- for 150 in D112.
Crane.HEADROOM = 150
-- A mech can also be 120 studs wide, and stands on the highest ground under it. So the wreck has to clear a full-size
-- mech from there too, with a little to spare.
Crane.MECH = 120
Crane.WIDE_ROOM = Crane.MECH + 5

-- The wreck in its place under the jib, turned by `swing`. All frames are relative to the foot of the mast.
function Crane.load(swing)
	local hook = CFrame.new(Crane.REACH, Crane.MAST - Crane.CABLE - 30, 0) * swing
	return {
		{ name = "Armor", size = Vector3.new(130, 22, 90), frame = hook * CFrame.Angles(0, 0, math.pi / 2) },
		{ name = "Drum", size = Vector3.new(72, 60, 60), frame = hook * CFrame.new(0, -8, 38) },
		{
			name = "SheetA",
			size = Vector3.new(90, 8, 60),
			frame = hook * CFrame.new(0, 16, -34) * CFrame.Angles(0.5, 0, 0.3),
		},
	}
end

-- The counterweight at the other end of the jib. It hangs lower than the jib itself.
Crane.COUNTERWEIGHT = { size = Vector3.new(50, 56, 50), frame = CFrame.new(-140, Crane.MAST - 22, 0) }

-- The least room between the ground and a list of boxes, each with a `size` and a world `frame`. It looks under points
-- at most `step` studs apart on every face, so a hill under one corner counts. `top(x, z)` gives the height of the
-- highest solid thing there, and may give a second value for what it is. Without ground the point is skipped.
function Crane.clearance(boxes, top, step)
	local least, blocker = math.huge, nil
	for _, box in boxes do
		local half = box.size / 2
		local nx = math.ceil(box.size.X / step)
		local ny = math.ceil(box.size.Y / step)
		local nz = math.ceil(box.size.Z / step)
		for i = 0, nx do
			for j = 0, ny do
				for k = 0, nz do
					if i == 0 or i == nx or j == 0 or j == ny or k == 0 or k == nz then
						local at = box.frame
							* Vector3.new(
								(i / nx * 2 - 1) * half.X,
								(j / ny * 2 - 1) * half.Y,
								(k / nz * 2 - 1) * half.Z
							)
						local height, what = top(at.X, at.Z)
						if height and at.Y - height < least then
							least, blocker = at.Y - height, what
						end
					end
				end
			end
		end
	end
	return least, blocker
end

-- `top` as the widest mech meets it: the highest ground anywhere under a mech that covers the place. It remembers what
-- it measured, so make a new one when the ground changes.
function Crane.under(top)
	local CELL = 10
	-- One more cell than half a mech, because places are rounded to a cell.
	local reach = math.ceil(Crane.MECH / 2 / CELL) + 1
	local heights, highest = {}, {}
	local function height(i, j)
		local key = `{i} {j}`
		if heights[key] == nil then
			heights[key] = top(i * CELL, j * CELL) or -math.huge
		end
		return heights[key]
	end
	return function(x, z)
		local i, j = math.round(x / CELL), math.round(z / CELL)
		local key = `{i} {j}`
		if not highest[key] then
			local most = -math.huge
			for a = i - reach, i + reach do
				for b = j - reach, j + reach do
					most = math.max(most, height(a, b))
				end
			end
			highest[key] = most
		end
		return highest[key]
	end
end

return Crane
