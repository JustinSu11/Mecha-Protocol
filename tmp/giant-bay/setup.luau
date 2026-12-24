-- Run once in the Edit session of the local copy: builds bay 22 whole and the shells of 21 and 23 beside it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Trial = script.Parent

return function()
	local said = {}
	local function say(text)
		table.insert(said, text)
	end
	local yard = workspace.SoloYard
	local ring = yard.HangarRing
	local bay = CFrame.new(yard:GetPivot().Position) * ring.Docks.Dock22.MechSpot.CFrame.Rotation
	say(`old mech spot: {bay:PointToObjectSpace(ring.Docks.Dock22.MechSpot.Position)}`)
	local step = bay:PointToObjectSpace(ring.Docks.Dock23.MechSpot.Position)
	assert(step.X > 0, "Dock23 is on the left of Dock22, the docs say right")

	local parts, count = require(Trial.meshes)(Trial.Jobs)
	say(`{count} meshes made`)
	local giantBay = require(Trial.giant_bay)
	say(giantBay(yard, 21, { shell = true, ends = { "Left" } }))
	say(giantBay(yard, 23, { shell = true, ends = { "Right" } }))
	say(giantBay(yard, 22))
	say(
		require(Trial.dock)(
			ring.Docks.Dock22,
			require(Trial.dock_meshes),
			parts,
			require(ReplicatedStorage.Shared.DockPlan)
		)
	)

	-- Until the lift has its model, its solid shapes are shown, and bars where its arm will be.
	if not require(Trial.dock_meshes).LiftPlatform then
		local dock, plan = ring.Docks.Dock22, require(ReplicatedStorage.Shared.DockPlan)
		local tower = dock.MechSpot.CFrame * CFrame.lookAt(Vector3.new(plan.LIFT_X, 0, plan.LIFT_Z), Vector3.zero)
		local function bar(parent, at, size, color)
			local part = Instance.new("Part")
			part.Name = "Stand-in"
			part.Anchored, part.CanCollide = true, false
			part.CFrame, part.Size, part.Color = tower * CFrame.new(at), size, color
			part.Parent = parent
		end
		local V, white, yellow = Vector3.new, Color3.fromHex("#D9DCDD"), Color3.fromHex("#E0A21B")
		bar(dock.LiftCarriage, V(0, 18, 14), V(30, 8, 8), white)
		bar(dock.LiftArm, V(0, 18.2, 40), V(8, 6, 120), yellow)
		bar(dock.LiftPlatform, V(0, 18.2, 45.5), V(5, 4, 109), white)
		for _, x in { -7, 7 } do
			bar(dock.LiftPlatform, V(x, 9, 8), V(1, 16, 1), white)
		end
		for _, name in { "LiftTower", "LiftPlatform" } do
			for _, part in dock[name]:GetChildren() do
				if part.Transparency == 1 then
					part.Transparency, part.Color =
						if part.Name == "Post" or part.Name == "Floor" then 0 else 0.7, white
				end
			end
		end
		say("the lift is made of plain bars")
	end

	-- Whatever else of today's place stands in the three bays goes away, and the ground too.
	local ours = { ring.Docks.Dock22 }
	for _, two in { "21", "22", "23" } do
		table.insert(ours, ring[`Shell{two}`])
		table.insert(ours, ring.Airlocks[`Airlock{two}`])
	end
	local away = Instance.new("Folder")
	away.Name = "In the way"
	away.Parent = ServerStorage.HangarLeftovers
	local names = {}
	for _, item in workspace:GetDescendants() do
		if not item:IsA("BasePart") or item:IsA("Terrain") then
			continue
		end
		local at = bay:PointToObjectSpace(item.Position)
		local far, angle = math.sqrt(at.X ^ 2 + at.Z ^ 2), math.deg(math.atan2(at.X, at.Z))
		if far < 3204 or far > 4700 or math.abs(angle) > 16.8 or at.Y < -400 or at.Y > 460 then
			continue
		end
		local own = false
		for _, mine in ours do
			own = own or item:IsDescendantOf(mine)
		end
		if not own then
			local path = string.gsub(item:GetFullName(), "%d+", "#")
			names[path] = (names[path] or 0) + 1
			item.Parent = away
		end
	end
	for path, times in names do
		say(`moved away: {times}x {path}`)
	end
	-- Dock01 has an older dock with one lift stop less, which the new lift code refuses.
	local oldStops = ring.Docks.Dock01:FindFirstChild("LiftStops")
	if oldStops and not oldStops:FindFirstChild("4") then
		oldStops.Parent = away
		say("moved away: the old LiftStops of Dock01")
	end
	local Air, V = Enum.Material.Air, Vector3.new
	for _, turn in { -1, 0, 1 } do
		local frame = bay * CFrame.Angles(0, turn * math.pi / 16, 0)
		workspace.Terrain:FillBlock(frame * CFrame.new(0, 226, 4030), V(900, 460, 960), Air)
		workspace.Terrain:FillBlock(frame * CFrame.new(0, 40, 3388), V(700, 840, 380), Air)
	end
	workspace:SetAttribute("BayTrial", true)
	return table.concat(said, "\n")
end
