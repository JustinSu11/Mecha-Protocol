-- Run once in the Edit session of the local copy: builds the whole new hangar out of the old one.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Trial = script.Parent

return function()
	local began = os.clock()
	local yard = workspace.SoloYard
	local function count(item)
		local parts = 0
		for _, part in item:GetDescendants() do
			parts += if part:IsA("BasePart") then 1 else 0
		end
		return parts
	end
	local said = { `before: {count(yard.HangarRing)} parts in the ring` }
	-- Without `dress` yet: the modeled walls come from the hangar look thread.
	local dress = Trial:FindFirstChild("dress")
	require(Trial.giant_ring)(yard, {
		bay = require(Trial.giant_bay),
		practice = require(Trial.giant_practice),
		dock = require(Trial.dock),
		meshes = require(Trial.dock_meshes),
		ids = require(Trial.ids),
		plan = require(ReplicatedStorage.Shared.DockPlan),
		dress = if dress then require(dress) else nil,
	})
	table.insert(said, require(Trial.giant_outside)(yard))
	table.insert(said, `after: {count(yard.HangarRing)} parts in the ring, {math.round(os.clock() - began)} s`)
	-- Anything else that still stands where a mech goes: from the lane to the wall, and out through the airlocks.
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { yard.HangarRing, workspace.Terrain }
	params.MaxParts = 200
	local left = {}
	for slot = 1, 32 do
		local bay = CFrame.new(yard:GetPivot().Position) * CFrame.Angles(0, math.rad((slot - 1) * 11.25), 0)
		for _, part in workspace:GetPartBoundsInBox(bay * CFrame.new(0, 190, 3850), Vector3.new(700, 370, 1260), params) do
			local name = part:GetFullName()
			left[name] = (left[name] or 0) + 1
		end
	end
	for name, times in left do
		table.insert(said, `STILL THERE: {name} x{times}`)
	end
	return table.concat(said, "\n")
end
