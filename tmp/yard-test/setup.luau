-- Run once in the Edit session of the local copy: takes the old arena away, puts a flat one with lifts for the biggest mechs 16,200
-- studs beside it, and builds the whole new hangar where the old one stands.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Trial = script.Parent
local V = Vector3.new
local WIDE, DEEP = 360, 352
local BESIDE, REACH = V(16200, 0, 0), 3000

-- A flat arena, because the new one isn't in this copy: only its ground, its lifts and two empty modules.
local function flatten(yard)
	local middle, reach = yard:GetPivot().Position + BESIDE, REACH + 200
	yard:SetAttribute("ArenaApothem", REACH)
	yard.Arena:SetAttribute("Middle", middle)
	local oldDepth = yard:GetAttribute("LiftDepth")
	workspace.Terrain:Clear()
	local STEP = 500
	for x = -reach, reach, STEP do
		for z = -reach, reach, STEP do
			workspace.Terrain:FillBlock(
				CFrame.new(middle + V(x, -20, z)),
				V(STEP, 40, STEP),
				if (x // STEP + z // STEP) % 2 == 0 then Enum.Material.Ground else Enum.Material.Sand
			)
		end
		task.wait()
	end
	for _, item in yard.Arena:GetChildren() do
		if item.Name == "Layout" then
			item:ClearAllChildren()
		elseif item.Name ~= "Shafts" then
			item:Destroy()
		end
	end
	-- The code asks for the folder. What is in it lay under the old arena.
	yard.Foundations:ClearAllChildren()
	local modules = ServerStorage.ScrapyardKit.Modules
	modules:ClearAllChildren()
	for _, name in { "FlatA", "FlatB" } do
		local module = Instance.new("Model")
		module.Name = name
		local base = Instance.new("Part")
		base.Name, base.Size, base.Anchored, base.CanCollide = "Base", V(4, 1, 4), true, false
		base.CanQuery, base.CFrame = false, CFrame.new()
		base.Parent = module
		module.PrimaryPart = base
		local spots = Instance.new("Folder")
		spots.Name = "ScrapSpots"
		for index = 1, 4 do
			local mark = Instance.new("Part")
			mark.Name, mark.Size, mark.Anchored, mark.CanCollide = "Spot" .. index, V(1, 1, 1), true, false
			mark.CanQuery, mark.Transparency = false, 1
			mark.CFrame = CFrame.new(math.cos(index * 1.57) * 90, 3, math.sin(index * 1.57) * 90)
			mark.Parent = spots
		end
		spots.Parent = module
		module.Parent = modules
	end
	-- The lifts are 136 by 144 and get as wide as in the new arena.
	local grown = 0
	for _, lift in yard.SpawnPoints:GetChildren() do
		local platform = lift.Platform
		-- The arrows on the floor point to the mech's left on the map. They get turned to where it faces.
		local turned = Instance.new("Frame")
		turned.Name, turned.BackgroundTransparency, turned.Rotation = "Turned", 1, 90
		turned.AnchorPoint, turned.Position, turned.Size =
			Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1)
		for _, item in platform.DeckPaint:GetChildren() do
			item.Parent = turned
		end
		turned.Parent = platform.DeckPaint
		local frame = platform.CFrame * CFrame.new(0, platform.Size.Y / 2, 0)
		local size = platform.Size
		local wide, long, deep = WIDE / size.X, WIDE / size.Z, DEEP / oldDepth
		local shaft
		for _, item in yard.Arena.Shafts:GetChildren() do
			local off = item:GetBoundingBox().Position - platform.Position
			if V(off.X, 0, off.Z).Magnitude < 20 then
				shaft = item
			end
		end
		for _, group in { lift, (assert(shaft, "a lift has no shaft")) } do
			local scale = V(wide, if group == shaft then deep else 1, long)
			for _, part in group:GetDescendants() do
				if part:IsA("BasePart") then
					local offset = frame:ToObjectSpace(part.CFrame)
					local old = part.Size
					part.Size = V(
						old.X * (offset.XVector * scale).Magnitude,
						old.Y * (offset.YVector * scale).Magnitude,
						old.Z * (offset.ZVector * scale).Magnitude
					)
					part.CFrame = frame * (CFrame.new(offset.Position * scale) * offset.Rotation) + BESIDE
				end
			end
		end
		grown += 1
	end
	return `flat arena, {math.round(reach)} studs to its edge, {grown} lifts of {WIDE} by {WIDE}, {DEEP} deep`
end

return function()
	local began = os.clock()
	local yard = workspace.SoloYard
	local pivot = yard:GetPivot()
	local ring = yard.HangarRing
	local said = { flatten(yard) }
	local Plan = require(Trial.giant_plan)
	-- Its upload waits for Justin's yes. Until then an unseen part takes the place of a mesh that has no id.
	local ids = table.clone(require(Trial.ids))
	for name, channels in require(Trial.dock_meshes) do
		for channel in channels do
			local key = `{name}.{channel}`
			if not ids[key] then
				ids[key] = Instance.new("MeshPart")
				table.insert(said, `no upload yet: {key}`)
			end
		end
	end
	-- The modeled pieces of the bays and the yard, once all of them are uploaded.
	local missing = {}
	for _, list in { require(Trial.bay_pieces), require(Trial.yard_pieces) } do
		for name in list.pieces do
			if not ids[name] then
				table.insert(missing, name)
			end
		end
	end
	local hasLook = #missing == 0
	table.insert(
		said,
		if hasLook then "the look is complete" else `without the look, {#missing} pieces aren't uploaded`
	)
	table.insert(
		said,
		require(Trial.giant_ring)(yard, {
			dress = if hasLook then require(Trial.bay_look)(require(Trial.bay_pieces), ids) else nil,
			dressYard = if hasLook then require(Trial.yard_look)(require(Trial.yard_pieces), ids) else nil,
			bay = require(Trial.giant_bay),
			yard = require(Trial.giant_yard),
			dock = require(Trial.dock),
			station = require(Trial.station),
			meshes = require(Trial.dock_meshes),
			ids = ids,
			plan = require(ReplicatedStorage.Shared.DockPlan),
		})
	)
	require(Trial.giant_outside)(yard)
	local moved = (yard:GetPivot().Position - pivot.Position).Magnitude
	table.insert(said, `{if moved < 0.1 then "ok" else "FAIL"}: the pivot of SoloYard moved {moved} studs`)
	-- If nobody ever set it, Roblox takes the middle of all parts.
	yard.WorldPivot = pivot
	table.insert(said, `LiftDepth {yard:GetAttribute("LiftDepth")}, HangarMiddle {yard:GetAttribute("HangarMiddle")}`)
	-- Anything of the old place that stands where a mech goes: in the yard, and from there to the wall behind each dock.
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { ring, workspace.Terrain }
	params.MaxParts = 200
	local left = {}
	for slot = 1, 32 do
		for _, box in { { 700, Plan.DOCK - 320, 1260 }, { 640, 1700, 2900 } } do
			local frame = Plan.axes(yard, slot) * CFrame.new(0, 190, box[2])
			for _, part in workspace:GetPartBoundsInBox(frame, V(box[1], 370, box[3]), params) do
				local name = string.gsub(part:GetFullName(), "%d+", "#")
				left[name] = (left[name] or 0) + 1
			end
		end
	end
	for name, times in left do
		table.insert(said, `STILL THERE: {name} x{times}`)
	end
	table.insert(said, `done in {math.round(os.clock() - began)} s`)
	return table.concat(said, "\n")
end
