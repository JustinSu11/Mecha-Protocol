--!nocheck
-- Moves what stood on, in and behind the old hangar ring out of the way of the larger one of giant_ring.luau: the fence, the
-- power works and the watch towers on its roof, the foundry behind it, the elevator, the spectators' gallery and the first
-- spawn. Then it clears the ground where the new halls and practice arenas stand.
--
-- Run it in Studio once, after giant_ring.luau: `require(giant_outside)(workspace.SoloYard)`. A second run only clears the ground.
-- The numbers of the old ring are from the place as saved on 2026-12-24: 32 bays, one every 11.25 degrees.

local Workspace = game:GetService("Workspace")

local V = Vector3.new

local Plan = require(script.Parent.giant_plan)
local BAYS, PRACTICE = Plan.BAYS, Plan.PRACTICE
-- The new ring, from the middle of the arena: its arena side, the outer face of its wall, and the far wall of a practice arena.
local ARENA, WALL, FAR = Plan.ARENA, Plan.WALL + 16, Plan.WALL + 1456
-- How wide a practice arena is, with its walls.
local ACROSS = 1532
-- How much further out everything is than in the old ring.
local OUT = ARENA - 3202
-- The top of the roof, before and now.
local OLD_ROOF, ROOF = 236, 452
-- The rows of the fence stood this far out. The back row now stands over the hangar doors.
local OLD_FRONT, OLD_BACK, BACK = 3214, 3716, Plan.DOOR - 30
-- The foundry grows, so its chimneys still show over the taller and farther hangar from inside the arena. A building was at
-- most 486 studs wide. Roblox can't make a part longer than 2,048.
local GROW = 3.5
local BROAD = 486 * GROW
-- Room between a building and the wall in front of it. The corners of a practice arena reach a little further out than its middle.
local GAP = 100

return function(yard)
	local ring = yard.HangarRing
	local middle = CFrame.new(yard:GetPivot().Position)
	local said = {}
	local function parts(item)
		local found = if item:IsA("BasePart") then { item } else {}
		for _, part in item:GetDescendants() do
			if part:IsA("BasePart") then
				table.insert(found, part)
			end
		end
		return found
	end
	-- The axes of a bay, or between it and the next one: x along the hall, z away from the arena. The first bay is 1.
	local function axes(slot, beside)
		return middle * CFrame.Angles(0, math.rad(Plan.turn(slot, beside)), 0)
	end
	-- Moves a piece from one place to another, in the axes of the whole yard.
	local function shift(item, from, to)
		local by = to * (middle * from):Inverse()
		for _, part in parts(item) do
			part.CFrame = by * part.CFrame
		end
	end

	if not yard:GetAttribute("GiantOutside") then
		yard:SetAttribute("GiantOutside", true)

		-- On the roof. The fence goes all the way around, so its wires get longer. The power works come along with their bay. The
		-- watch towers keep their direction, which is the middle of the wall between two halls.
		for _, group in yard.Perimeter:GetChildren() do
			local kind, number = string.match(group.Name, "^(%a+)(%d+)$")
			if kind ~= "Fence" then
				local isWatch = kind == "Watch"
				local old = if isWatch then 45 * number - 22.5 else 11.25 * (number - 1)
				local new = if isWatch then old else Plan.turn(tonumber(number))
				local up = CFrame.new(0, ROOF - OLD_ROOF, OUT)
				shift(group, CFrame.Angles(0, math.rad(old), 0), middle * CFrame.Angles(0, math.rad(new), 0) * up)
				continue
			end
			for _, part in parts(group) do
				local at = middle:PointToObjectSpace(part.CFrame.Position)
				local isBack = math.sqrt(at.X ^ 2 + at.Z ^ 2) > (OLD_FRONT + OLD_BACK) / 2
				local grow = if isBack then BACK / OLD_BACK else (ARENA + OLD_FRONT - 3202) / OLD_FRONT
				if part.Name == "Wire" then
					local size = part.Size
					local long = math.max(size.X, size.Y, size.Z)
					part.Size = V(
						if size.X == long then long * grow else size.X,
						if size.Y == long then long * grow else size.Y,
						if size.Z == long then long * grow else size.Z
					)
				end
				part.CFrame += V(at.X * (grow - 1), ROOF - OLD_ROOF, at.Z * (grow - 1))
			end
		end

		-- Behind the hall, or behind a practice arena where one is in the way. Every device keeps it, like the halls.
		yard["Distant foundry"].ModelStreamingMode = Enum.ModelStreamingMode.Persistent
		local behind = 0
		for _, building in yard["Distant foundry"]:GetChildren() do
			local own = parts(building)
			local sum = V(0, 0, 0)
			for _, part in own do
				sum += middle:PointToObjectSpace(part.CFrame.Position)
			end
			local from = V(sum.X, 0, sum.Z) / #own
			local way = from.Unit
			-- How far its front stands in front of that.
			local front = 0
			for _, part in own do
				local frame, size = middle:ToObjectSpace(part.CFrame), part.Size / 2
				local deep = math.abs(frame.RightVector:Dot(way)) * size.X
					+ math.abs(frame.UpVector:Dot(way)) * size.Y
					+ math.abs(frame.LookVector:Dot(way)) * size.Z
				front = math.max(front, deep - (frame.Position - from):Dot(way))
			end
			local isFree = true
			for _, slot in PRACTICE do
				local turn = math.rad(Plan.turn(slot, 0.5))
				local along, beside = V(math.sin(turn), 0, math.cos(turn)), V(math.cos(turn), 0, -math.sin(turn))
				local at = way * WALL
				isFree = isFree and (at:Dot(along) < 0 or math.abs(at:Dot(beside)) > (ACROSS + BROAD) / 2 + GAP)
			end
			local to = way * ((if isFree then WALL else FAR) + GAP + front * GROW)
			for _, part in own do
				local at = middle:ToObjectSpace(part.CFrame)
				part.Size *= GROW
				part.CFrame = middle * (at.Rotation + to + (at.Position - from) * GROW)
			end
			behind += if isFree then 0 else 1
		end
		table.insert(said, `{behind} buildings of the foundry stand behind a practice arena`)

		-- In the first hall, with their backs to the piers beside bays 1 and 4, and open towards the lane.
		local stops = ring.TravelStops
		local elevator = CFrame.new(170, 0, 3574)
		for _, item in { yard:FindFirstChild("Elevator"), stops:FindFirstChild("Elevator") } do
			shift(item, elevator, axes(1, 0.5) * CFrame.new(0, 0, Plan.DOCK - 98))
		end
		local gallery = CFrame.new(141, 0, 3368.5)
		for _, item in { ring:FindFirstChild("SpectatorSeats"), stops:FindFirstChild("Spectator area") } do
			shift(item, gallery, axes(3, 0.5) * CFrame.new(0, 0, Plan.DOCK - 96) * CFrame.Angles(0, math.pi, 0))
		end
		-- Players start here until their dock is ready: beside the lane, out of the way of the mech of bay 1.
		local start = Workspace:FindFirstChild("WalkthroughStart")
		if start then
			shift(start, CFrame.new(0, 0, 3411), axes(1) * CFrame.new(-190, 0, Plan.DOCK - 215))
		end
	end

	local Air = Enum.Material.Air
	for slot = 1, BAYS do
		local bay = axes(slot)
		-- The hall, and the shafts of the lifts.
		Workspace.Terrain:FillBlock(bay * CFrame.new(0, 226, Plan.DOCK - 140), V(900, 460, 960), Air)
		Workspace.Terrain:FillBlock(bay * CFrame.new(0, 40, ARENA + 186), V(700, 840, 380), Air)
	end
	for _, slot in PRACTICE do
		-- In 16 pieces that overlap by 8 studs, because Studio refuses one block this big ("Extents are too large").
		for across = -600, 600, 400 do
			for back = -562.5, 562.5, 375 do
				local piece = axes(slot, 0.5) * CFrame.new(20 + across, 446, Plan.WALL + 740 + back)
				Workspace.Terrain:FillBlock(piece, V(408, 900, 383), Air)
			end
		end
	end
	return table.concat(said, "\n")
end
