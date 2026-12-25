--!nocheck
-- Test only. Run once in the Edit session of the local copy: moves the old arena out of the middle, builds the whole new hangar
-- with its yard there and dresses it. What isn't uploaded yet is made in memory, see make.luau.
local ServerStorage = game:GetService("ServerStorage")
local Trial = script.Parent
-- As far away as docs/maps/giant-bay.md puts the arenas. Its ground doesn't come along, so no match can be played here.
local AWAY = Vector3.new(16200, 0, 0)
local STAYS = { HangarRing = true, Perimeter = true, ["Distant foundry"] = true, Elevator = true }

return function(withPlugin)
	local began = os.clock()
	local yard = workspace.SoloYard
	assert(not yard:GetAttribute("HangarPlay"), "This copy is already built")
	yard:SetAttribute("HangarPlay", true)
	local said = {}
	local moved = 0
	-- The pivot of the yard is the middle of the hangar, so it has to stay when the arena goes.
	local pivot = yard:GetPivot()
	for _, group in yard:GetChildren() do
		if STAYS[group.Name] then
			continue
		end
		local parts = group:GetDescendants()
		table.insert(parts, group)
		for _, part in parts do
			if part:IsA("BasePart") then
				part.CFrame += AWAY
				moved += 1
			end
		end
	end
	yard.PrimaryPart = nil
	yard.WorldPivot = pivot
	workspace.Terrain:Clear()
	-- Flat ground right under the floor. Roblox may still draw it at a low graphics level, where parts far away vanish.
	local WIDE = 512
	for x = -9, 8 do
		for z = -9, 8 do
			local at = Vector3.new(x + 0.5, 0, z + 0.5) * WIDE
			if at.Magnitude < 4300 then
				workspace.Terrain:FillBlock(
					CFrame.new(pivot.Position + at - Vector3.new(0, 10, 0)),
					Vector3.new(WIDE, 8, WIDE),
					Enum.Material.Concrete
				)
			end
		end
	end
	table.insert(said, `moved {moved} parts of the arena, the middle is at {yard:GetPivot().Position}`)

	-- For the rehearsal with the package of tmp/hangar-place, which builds everything else and has every piece by its ID.
	if withPlugin then
		yard.Arena:SetAttribute("Middle", pivot.Position + AWAY)
		workspace:SetAttribute("MechaHangarCopy", true)
		return table.concat(said, "\n")
	end

	local ids, pieces = require(Trial.make)()
	table.insert(said, pieces)
	require(Trial.giant_ring)(yard, {
		bay = require(Trial.giant_bay),
		yard = require(Trial.giant_yard),
		dock = require(Trial.dock),
		station = require(Trial.station),
		meshes = require(Trial.dock_meshes),
		ids = ids,
		plan = require(game:GetService("ReplicatedStorage").Shared.DockPlan),
		dress = require(Trial.bay_look)(require(Trial.bay_pieces), ids),
		dressYard = require(Trial.yard_look)(require(Trial.yard_pieces), ids),
	})
	local outside, problem = pcall(require(Trial.giant_outside), yard)
	table.insert(said, if outside then "the foundry stands behind the ring" else `giant_outside failed: {problem}`)
	local parts, meshes, plain = 0, 0, 0
	for _, part in yard.HangarRing:GetDescendants() do
		if part:IsA("MeshPart") then
			meshes += 1
		elseif part:IsA("BasePart") then
			parts += 1
			plain += if part.Transparency < 1 then 1 else 0
		end
	end
	table.insert(said, `{meshes} meshes and {parts} plain parts in the ring, {plain} of the plain ones can be seen`)
	table.insert(said, `HangarMiddle {yard:GetAttribute("HangarMiddle")}, {math.round(os.clock() - began)} s`)
	-- Something of the old place that still stands in the yard or in a mech's way out.
	local box = OverlapParams.new()
	box.FilterType = Enum.RaycastFilterType.Exclude
	box.FilterDescendantsInstances = { yard.HangarRing, ServerStorage }
	box.MaxParts = 200
	local left = {}
	for _, part in workspace:GetPartBoundsInRadius(yard:GetAttribute("HangarMiddle"), 4300, box) do
		left[part:GetFullName()] = (left[part:GetFullName()] or 0) + 1
	end
	for name, times in left do
		table.insert(said, `STILL THERE: {name} x{times}`)
	end
	return table.concat(said, "\n")
end
