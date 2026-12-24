-- Test only, never part of the game. Lets the player's device ride the lift (client.luau), then drives mechs out of the new bay.
-- Set the attribute BayMech on Workspace to "small", "giant" or "lopsided" to put that mech in the player's dock.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Server = script.Parent.Server
local Builds = require(ReplicatedStorage.BayTrial.builds)
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local Docks = require(Server.Docks)
local MechAssembly = require(Server.MechAssembly)
local PlayerData = require(Server.PlayerData)

local function say(text)
	print("BAYTEST " .. text)
end
if not workspace:GetAttribute("BayTrial") then
	say("FAIL the bay isn't built: run setup in Edit first")
	return
end
local mechs = workspace:WaitForChild("Mechs", 120)
local player = Players:GetPlayers()[1] or Players.PlayerAdded:Wait()
repeat
	task.wait(0.5)
until Docks.homeOf(player) and Docks.isDocked(player)
task.wait(5)
local ring = workspace.SoloYard.HangarRing
local dock = ring.Docks.Dock22
local ground = dock.MechSpot.CFrame * CFrame.new(0, dock.MechSpot.Size.Y / 2, 0)
say(
	`{if (dock.MechSpot.Position - Docks.homeOf(player)).Magnitude < 5 then "PASS" else "FAIL"} the player got the new dock`
)

-- The solid pieces that a mech stands in now.
local function touching(mech)
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { ring }
	params.RespectCanCollide = true
	params.CollisionGroup = "Mechs"
	local names, count = {}, 0
	for _, block in mech:GetChildren() do
		if block:IsA("BasePart") and block:GetAttribute("Index") then
			for _, hit in workspace:GetPartsInPart(block, params) do
				if not names[hit] then
					names[hit] = true
					count += 1
				end
			end
		end
	end
	local list = {}
	for part in names do
		table.insert(list, part.Name)
	end
	return count, table.concat(list, ", ")
end

local TO_PLATFORM = 784
local function drive(name, turn)
	local mech = MechAssembly.create(Builds[name], ground)
	mech.Name = "BayTest"
	mech.Parent = mechs
	local root = mech.PrimaryPart
	root.Anchored = true
	task.wait(0.5)
	local inside, names = touching(mech)
	local box, size = mech:GetBoundingBox()
	local low = ground:PointToObjectSpace(box.Position).Y - size.Y / 2
	root.Anchored = false
	root:SetNetworkOwner(nil)
	local start = ground:PointToObjectSpace(root.Position)
	local out = ground.LookVector
	local direction, facing = Vector3.zero, out
	local highest, lowest, tilt = start.Y, start.Y, 0
	local stepping = RunService.PreSimulation:Connect(function(seconds)
		MechDrive.step(mech, direction, seconds, false, facing)
		local y = ground:PointToObjectSpace(root.Position).Y
		highest, lowest = math.max(highest, y), math.min(lowest, y)
		tilt = math.max(tilt, math.deg(math.acos(math.clamp(root.CFrame.UpVector.Y, -1, 1))))
	end)
	local turning = math.rad(math.abs(turn)) / mech:GetAttribute("TurnRate")
	if turn ~= 0 then
		facing = (ground * CFrame.Angles(0, -math.rad(turn), 0)).LookVector
		task.wait(turning + 3)
	end
	facing, direction = out, out
	local began, most, gone = os.clock(), TO_PLATFORM / mech:GetAttribute("Speed") * 2 + turning + 5, 0
	repeat
		task.wait(0.1)
		gone = start.Z - ground:PointToObjectSpace(root.Position).Z
	until gone >= TO_PLATFORM or os.clock() - began > most
	local took = os.clock() - began
	stepping:Disconnect()
	local at = ground:PointToObjectSpace(root.Position)
	MechDrive.forget(mech)
	mech:Destroy()
	say(
		`{if inside == 0 and gone >= TO_PLATFORM and tilt < 20 then "PASS" else "FAIL"} {name}, turns {turn}: `
			.. `{math.round(size.X)} wide, {math.round(size.Y)} high, {math.round(size.Z)} long, feet at {math.round(
				low * 10
			) / 10}, `
			.. `stands in {inside} solid pieces ({names}), {math.round(gone)} studs out in {math.round(took * 10) / 10} s, `
			.. `{math.round(at.X - start.X)} aside, height {math.round(lowest - start.Y)} to {math.round(
				highest - start.Y
			)}, `
			.. `leans {math.round(tilt)} degrees at most`
	)
	task.wait(0.5)
end

local function give(name, stays)
	local save = PlayerData.get(player)
	save.builds[save.selected] = table.clone(Builds[name])
	Docks.dock(player)
	if not stays then
		Docks.bringHome(player)
	end
	say(`the player's mech is now the {name} one`)
end

-- What the player's device asks for: another mech, with the pilot at the rig or left where they are, or the end of the rides.
local asked = Instance.new("RemoteFunction")
asked.Name = "BayAsk"
local ridden = false
asked.OnServerInvoke = function(_, what, name)
	if what == "mech" then
		give(name)
	elseif what == "swap" then
		give(name, true)
	elseif what == "ridden" then
		ridden = true
	end
	return true
end
asked.Parent = ReplicatedStorage.BayTrial

-- Closes the door for a picture, with the numbers of the game (src/server/ArenaLaunch.luau).
local DockPlan = require(ReplicatedStorage.Shared.DockPlan)
workspace:GetAttributeChangedSignal("BayDoor"):Connect(function()
	local leaves = {}
	for _, item in ring.Airlocks.Airlock22:GetChildren() do
		if item.Name == "DoorLeaf" or item.Name == "HangarDoor" then
			table.insert(leaves, item)
		end
	end
	for _, leaf in leaves do
		local home = leaf:GetAttribute("BayHome") or leaf.CFrame
		leaf:SetAttribute("BayHome", home)
		local drop =
			DockPlan.leafDrop(leaf:GetAttribute("Leaf"), #leaves, leaf.Size.Y, workspace:GetAttribute("BayDoor"))
		local move = (home - Vector3.yAxis * drop) * leaf.CFrame:Inverse()
		for _, side in leaf:GetChildren() do
			if side:IsA("BasePart") then
				side.CFrame = move * side.CFrame
			end
		end
		leaf.CFrame = home - Vector3.yAxis * drop
	end
	say(`the door's {#leaves} leaves are moved`)
end)

workspace:SetAttribute("BayRide", true)
local waited = os.clock()
repeat
	task.wait(1)
until ridden or os.clock() - waited > 1800
if not ridden then
	say("FAIL the rides took over 30 minutes")
end

local own = mechs:FindFirstChild(tostring(player.UserId))
if own then
	own.Parent = nil
end
for _, run in { { "lopsided", 90 }, { "giant", 0 } } do
	local ok, problem = pcall(drive, run[1], run[2])
	if not ok then
		say(`FAIL {run[1]}, turns {run[2]}: {problem}`)
	end
end
give("small")
workspace:GetAttributeChangedSignal("BayMech"):Connect(function()
	give(workspace:GetAttribute("BayMech"))
end)
say("RESULT done")
