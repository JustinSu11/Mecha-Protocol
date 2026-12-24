--!nocheck
-- Moves what stood on, in and behind the old hangar ring to the new hangar of giant_ring.luau, which has its middle somewhere
-- else: the fence, the power works and the watch towers on its roof, the foundry behind it, the elevator, the spectators' gallery
-- and the first spawn. Then it clears the ground where the hangar stands.
--
-- Run it in Studio once, after giant_ring.luau: `require(giant_outside)(workspace.SoloYard)`. A second run only clears the ground.
-- The numbers of the old ring are from the place as saved on 2026-12-24: 32 bays, one every 11.25 degrees, around the pivot of
-- SoloYard.

local Workspace = game:GetService("Workspace")

local V = Vector3.new

local Plan = require(script.Parent.giant_plan)
-- The top of the roof, before and now.
local OLD_ROOF, ROOF = 236, 452
-- The rows of the fence stood this far out. The back row now stands over the hangar doors.
local OLD_FRONT, OLD_BACK, BACK = 3214, 3716, Plan.DOOR - 30
-- The foundry grows, so its chimneys still show over the taller hangar from inside the yard. A building was at most 486 studs
-- wide, and two that stood behind neighboring bays now get 902 at their front, so 1.85 is the most.
local GROW = 1.75
-- Room between a building and the wall in front of it.
local GAP = 100

return function(yard)
	local ring = yard.HangarRing
	-- The middles of the old ring and of the new one.
	local old, middle = CFrame.new(yard:GetPivot().Position), Plan.middle(yard)
	local function parts(item)
		local found = if item:IsA("BasePart") then { item } else {}
		for _, part in item:GetDescendants() do
			if part:IsA("BasePart") then
				table.insert(found, part)
			end
		end
		return found
	end
	-- Moves a piece from one place, in the axes of the old ring, to another in the world.
	local function shift(item, from, to)
		local by = to * (old * from):Inverse()
		for _, part in parts(item) do
			part.CFrame = by * part.CFrame
		end
	end

	if not yard:GetAttribute("GiantOutside") then
		yard:SetAttribute("GiantOutside", true)

		-- On the roof, all of it keeps its direction. The back row of the fence comes closer, so its wires get shorter.
		for _, group in yard.Perimeter:GetChildren() do
			shift(group, CFrame.new(0, OLD_ROOF, 0), middle * CFrame.new(0, ROOF, 0))
			if not string.match(group.Name, "^Fence") then
				continue
			end
			for _, part in parts(group) do
				local at = middle:PointToObjectSpace(part.CFrame.Position)
				if math.sqrt(at.X ^ 2 + at.Z ^ 2) < (OLD_FRONT + OLD_BACK) / 2 then
					continue
				end
				local grow = BACK / OLD_BACK
				if part.Name == "Wire" then
					local size = part.Size
					local long = math.max(size.X, size.Y, size.Z)
					part.Size = V(
						if size.X == long then long * grow else size.X,
						if size.Y == long then long * grow else size.Y,
						if size.Z == long then long * grow else size.Z
					)
				end
				part.CFrame += V(at.X * (grow - 1), 0, at.Z * (grow - 1))
			end
		end

		-- Behind the hall, in the direction where it stood. Every device keeps it, like the halls.
		yard["Distant foundry"].ModelStreamingMode = Enum.ModelStreamingMode.Persistent
		for _, building in yard["Distant foundry"]:GetChildren() do
			local own = parts(building)
			local sum = V(0, 0, 0)
			for _, part in own do
				sum += old:PointToObjectSpace(part.CFrame.Position)
			end
			local from = V(sum.X, 0, sum.Z) / #own
			local way = from.Unit
			-- How far its front stands in front of that.
			local front = 0
			for _, part in own do
				local frame, size = old:ToObjectSpace(part.CFrame), part.Size / 2
				local deep = math.abs(frame.RightVector:Dot(way)) * size.X
					+ math.abs(frame.UpVector:Dot(way)) * size.Y
					+ math.abs(frame.LookVector:Dot(way)) * size.Z
				front = math.max(front, deep - (frame.Position - from):Dot(way))
			end
			local to = way * (Plan.WALL + 16 + GAP + front * GROW)
			for _, part in own do
				local at = old:ToObjectSpace(part.CFrame)
				part.Size *= GROW
				part.CFrame = middle * (at.Rotation + to + (at.Position - from) * GROW)
			end
		end

		-- In the hall, with their backs to the piers beside bays 1 and 3, and open towards the lane.
		local stops = ring.TravelStops
		local elevator = CFrame.new(170, 0, 3574)
		for _, item in { yard:FindFirstChild("Elevator"), stops:FindFirstChild("Elevator") } do
			shift(item, elevator, Plan.axes(yard, 1, 0.5) * CFrame.new(0, 0, Plan.DOCK - 98))
		end
		local gallery = CFrame.new(141, 0, 3368.5)
		for _, item in { ring:FindFirstChild("SpectatorSeats"), stops:FindFirstChild("Spectator area") } do
			shift(
				item,
				gallery,
				Plan.axes(yard, 3, 0.5) * CFrame.new(0, 0, Plan.DOCK - 96) * CFrame.Angles(0, math.pi, 0)
			)
		end
		-- Players start here until their dock is ready: beside the lane, out of the way of the mech of bay 1.
		local start = Workspace:FindFirstChild("WalkthroughStart")
		if start then
			shift(start, CFrame.new(0, 0, 3411), Plan.axes(yard, 1) * CFrame.new(-190, 0, Plan.DOCK - 215))
		end
	end

	-- Studio refuses one block for all of it ("Extents are too large"), so each bay gets its own: the hall and its slice of the yard.
	-- None of them reaches the ground outside.
	local Air = Enum.Material.Air
	for slot = 1, Plan.BAYS do
		local bay = Plan.axes(yard, slot)
		for _, out in { 480, 1440, 2400, 3360, Plan.DOCK - 140 } do
			Workspace.Terrain:FillBlock(bay * CFrame.new(0, 226, out), V(900, 460, 960), Air)
		end
	end
	-- The basement under the yard. Its corners reach under the ground outside, where nobody sees them.
	local COLUMNS, ROWS, SIZE = 8, 9, V(904, 492, 808)
	for column = 1, COLUMNS do
		for row = 1, ROWS do
			local x, z = (column - (COLUMNS + 1) / 2) * SIZE.X, (row - (ROWS + 1) / 2) * SIZE.Z
			Workspace.Terrain:FillBlock(Plan.middle(yard) * CFrame.new(x, -4 - SIZE.Y / 2, z), SIZE, Air)
		end
	end
end
