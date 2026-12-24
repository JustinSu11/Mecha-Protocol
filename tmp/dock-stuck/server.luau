-- Test only, never part of the game. Stands big mechs in an old and a new dock, turns them and drives them out, and says
-- where they get stuck. Then puts the player's own pilot on the catwalks, and gives the player a lopsided mech to drive.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Server = script.Parent.Server
local Builds = require(script.Builds)
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local StarterKit = require(ReplicatedStorage.Shared.StarterKit)
local Docks = require(Server.Docks)
local MechAssembly = require(Server.MechAssembly)
local PlayerData = require(Server.PlayerData)

local function say(text)
	print("DOCKTEST " .. text)
end
local mechs = workspace:WaitForChild("Mechs", 120)
local player = Players:GetPlayers()[1] or Players.PlayerAdded:Wait()
repeat
	task.wait(0.5)
until Docks.homeOf(player) and Docks.isDocked(player)
task.wait(5)
local folder = workspace.SoloYard.HangarRing.Docks
local isNew = pcall(function()
	return MechAssembly.WALKWAYS:len()
end)
say(`code: {if isNew then "NEW, with the fix" else "OLD, before the fix"}`)

local home = Docks.homeOf(player)
local old, new, own
for _, dock in folder:GetChildren() do
	local spot = dock:FindFirstChild("MechSpot")
	if (spot.Position - home).Magnitude < 5 then
		own = dock
	elseif dock:FindFirstChild("BridgeLeft") then
		new = dock
	elseif not old then
		old = dock
	end
end
say(`the player got {own.Name}, which is {if own:FindFirstChild("BridgeLeft") then "a new dock" else "an old dock"}`)
if not new and own:FindFirstChild("BridgeLeft") then
	say("the new dock is the player's own, so the driven mechs only use an old one")
end

-- The solid pieces of the dock that a mech stands in now.
local function touching(mech, dock)
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { dock }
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
		list[part.Name] = (list[part.Name] or 0) + 1
	end
	local text = {}
	for name, times in list do
		table.insert(text, `{times}x {name}`)
	end
	return count, table.concat(text, ", ")
end

local function drive(dock, label, build, turnFirst)
	local ground = dock.MechSpot.CFrame * CFrame.new(0, dock.MechSpot.Size.Y / 2, 0)
	local mech = MechAssembly.create(build, ground)
	mech.Name = "DockTest"
	mech.Parent = mechs
	local root = mech.PrimaryPart
	root.Anchored = true
	task.wait(0.3)
	local inside, names = touching(mech, dock)
	root.Anchored = false
	root:SetNetworkOwner(nil)
	local start = ground:PointToObjectSpace(root.Position)
	local out = ground.LookVector
	local direction, facing = Vector3.zero, out
	local stepping = RunService.PreSimulation:Connect(function(seconds)
		MechDrive.step(mech, direction, seconds, false, facing)
	end)
	local yaw = 0
	if turnFirst then
		facing = (ground * CFrame.Angles(0, -math.rad(45), 0)).LookVector
		task.wait(6)
		local look = ground:VectorToObjectSpace(root.CFrame.LookVector)
		yaw = math.deg(math.atan2(look.X, -look.Z))
	end
	-- The pilot turns the view to the door and holds W.
	facing, direction = out, out
	local track = {}
	local speed = mech:GetAttribute("Speed")
	for _ = 1, math.ceil(180 / speed) + 6 do
		task.wait(1)
		local at = ground:PointToObjectSpace(root.Position)
		table.insert(track, math.round(start.Z - at.Z))
	end
	stepping:Disconnect()
	local at = ground:PointToObjectSpace(root.Position)
	local gone = start.Z - at.Z
	MechDrive.forget(mech)
	mech:Destroy()
	local turned = not turnFirst or yaw > 40
	say(
		`{if inside == 0 and gone > 150 and turned then "PASS" else "STUCK"} {dock.Name} {label}: `
			.. `stands in {inside} solid pieces{if inside > 0 then ` ({names})` else ""}, `
			.. `{if turnFirst then `turned {math.round(yaw)} of 45 degrees, ` else ""}`
			.. `drove {math.round(gone)} studs out, {math.round(at.X - start.X)} aside. Each second: {table.concat(track, " ")}`
	)
	task.wait(0.5)
end

for _, dock in { old, new } do
	drive(dock, "starter mech, straight out", StarterKit.build, false)
	for label, aside in { ["120 wide, even"] = 0, ["120 wide, lopsided"] = 4 } do
		drive(dock, `{label}, straight out`, Builds.big(aside), false)
		drive(dock, `{label}, turns first`, Builds.big(aside), true)
	end
end

-- Pilots still stand on every catwalk.
local function stands(dock, name, x, y, z)
	local character = player.Character
	local body = character and character:FindFirstChild("HumanoidRootPart")
	local ground = dock.MechSpot.CFrame * CFrame.new(0, dock.MechSpot.Size.Y / 2, 0)
	player:RequestStreamAroundAsync((ground * CFrame.new(x, y, z)).Position, 5)
	character:PivotTo(ground * CFrame.new(x, y + 4, z))
	task.wait(5)
	local height = ground:PointToObjectSpace(body.Position).Y
	say(`{if height > y and height < y + 6 then "PASS" else "FELL"} {dock.Name}: pilot on the {name}, {math.round(height)} studs up`)
end
if old then
	stands(old, "side walkway", 89, 99.8, 20)
end
if new then
	stands(new, "lower walkway", 73, 44, 0)
	stands(new, "upper walkway", 73, 80, 0)
	-- They stood upstairs for 5 seconds, so the bridge is closed.
	stands(new, "bridge", 30, 80, -73)
	stands(new, "walkway behind the mech", 0, 80, 73)
end

-- The real thing: the player's own dock, with a mech that is built to one side.
local save = PlayerData.get(player)
save.builds[save.selected] = Builds.big(4)
Docks.dock(player)
Docks.bringHome(player)
task.wait(3)
local mech = mechs:FindFirstChild(tostring(player.UserId))
local inside, names = touching(mech, own)
say(`{if inside == 0 then "PASS" else "STUCK"} {own.Name}: the player's own lopsided mech stands in {inside} solid pieces ({names})`)
workspace:SetAttribute("DockTestReady", true)
say("RESULT done with the automatic part. Now plug in with E and drive")
while mech.Parent do
	task.wait(1)
	local at = own.MechSpot.CFrame:PointToObjectSpace(mech:GetPivot().Position)
	if mech:GetAttribute("Piloted") then
		say(`own mech: {math.round(-at.Z)} out, {math.round(at.X)} aside`)
	end
end
