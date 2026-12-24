--!nocheck
-- Test only, in the Edit session: require(scene)("gunner") puts that mech into dock 22, runs the lift up to its head with a pilot on
-- it, and the two service arms up to its sides. "small" and "giant" are other mechs, "empty" clears the dock.
-- require(scene)("gunner", 1) also closes the door, and 0 opens it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local V = Vector3.new
local rests, arms, stage, homes = nil, {}, nil, {}

return function(name, shut)
	local ring = workspace.SoloYard.HangarRing
	local dock, plan = ring.Docks.Dock22, require(ReplicatedStorage.Shared.DockPlan)
	local ground = dock.MechSpot.CFrame
	local tower = ground * CFrame.lookAt(V(plan.LIFT_X, 0, plan.LIFT_Z), V(0, 0, 0))
	if stage then
		stage:Destroy()
	end
	stage = Instance.new("Model")
	stage.Name = "Test scene"
	stage.Parent = workspace
	if not rests then
		rests = {}
		for group, share in { LiftCarriage = 0, LiftArm = 0.5, LiftPlatform = 1, LiftGate = 1 } do
			for _, part in dock[group]:GetDescendants() do
				if part:IsA("BasePart") then
					rests[part] = { part.CFrame, share }
				end
			end
		end
		for _, part in ring.Look22:GetChildren() do
			if part:GetAttribute("Service") then
				arms[part] = ground:ToObjectSpace(part.CFrame)
			end
		end
	end
	local height, reach, half = 0, 0, nil
	local said = "no mech"
	if name ~= "empty" then
		local build = if name == "gunner"
			then require(script.Parent.gunner)
			else require(ReplicatedStorage.BayTrial.builds)[name]
		local mech = require(game:GetService("ServerScriptService").Server.MechAssembly).create(build, ground)
		mech.Name = name
		for _, part in mech:GetDescendants() do
			if part:IsA("BasePart") then
				part.Anchored = true
			end
		end
		mech.Parent = stage
		local box, size = mech:GetBoundingBox()
		local middle = ground:PointToObjectSpace(box.Position)
		half = math.abs(middle.X) + size.X / 2
		-- As stopFor() in DockAccess.luau.
		local blocks = {}
		for _, item in mech:GetChildren() do
			if item:IsA("BasePart") and item:GetAttribute("Index") then
				local frame, wide = ground:ToObjectSpace(item.CFrame), item.Size
				local right, up, back = frame.RightVector * wide.X, frame.UpVector * wide.Y, frame.LookVector * wide.Z
				table.insert(blocks, {
					at = frame.Position,
					half = (right:Abs() + up:Abs() + back:Abs()) / 2,
				})
				-- Only a player's own device puts the legs' models on, so here they are set by hand.
				local id = build[item:GetAttribute("Index")].id
				local model = ReplicatedStorage.PartModels:FindFirstChild(id)
				if string.find(id, "Leg") and model then
					local leg = model:Clone()
					leg.Parent = mech
					leg:PivotTo(item.CFrame)
					for _, piece in leg:GetDescendants() do
						if piece:IsA("BasePart") then
							piece.Anchored = true
						end
					end
					item.Transparency = 1
				end
			end
		end
		height, reach = plan.liftStop(blocks)
		said = `{name}: {size}, lift {height} up and {reach} out`
	end
	if shut then
		local leaves = {}
		for _, leaf in ring.Airlocks.Airlock22:GetChildren() do
			if leaf:GetAttribute("Leaf") then
				table.insert(leaves, leaf)
			end
		end
		for _, leaf in leaves do
			local drop = V(0, plan.leafDrop(leaf:GetAttribute("Leaf"), #leaves, leaf.Size.Y, shut), 0)
			for _, part in { leaf, unpack(leaf:GetChildren()) } do
				if part:IsA("BasePart") then
					homes[part] = homes[part] or part.CFrame
					part.CFrame = homes[part] - drop
				end
			end
		end
	end
	for part, rest in rests do
		part.CFrame = tower * CFrame.new(0, height, -reach * rest[2]) * tower:Inverse() * rest[1]
	end
	for part, rest in arms do
		local s = part:GetAttribute("Service")
		local x = if half then math.min(292, half + 54) else 292
		part.CFrame = ground * CFrame.new(s * (x - 292), 0, if half then 6 else 0) * rest
	end
	-- Pilots of 5 studs: on the platform, at the rig and at the desk.
	local ok, problem = pcall(function()
		local figure = Players:CreateHumanoidModelFromDescriptionAsync(
			Instance.new("HumanoidDescription"),
			Enum.HumanoidRigType.R15
		)
		for _, place in
			{
				tower * CFrame.new(1, height + plan.LIFT_FLOOR + 2.8, -reach - 4),
				dock.Rig.CFrame * CFrame.Angles(0, math.pi, 0),
				dock.BuilderControls.BuildHere.CFrame,
			}
		do
			local copy = figure:Clone()
			copy.Parent = stage
			copy:PivotTo(place)
			for _, part in copy:GetDescendants() do
				if part:IsA("BasePart") then
					part.Anchored = true
				end
			end
		end
	end)
	return said .. (if ok then "" else `; no pilots: {problem}`)
end
