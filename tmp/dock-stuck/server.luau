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
	return MechAssembly.DOCKS:len()
end)
say(`code: {if isNew then "NEW, with the whole fix" else "OLD, without the second part of the fix"}`)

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

-- `turn` is how far the pilot turns the mech before driving out, in degrees to the right.
local function drive(dock, label, build, turn)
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
	local highest = start.Y
	local stepping = RunService.PreSimulation:Connect(function(seconds)
		MechDrive.step(mech, direction, seconds, false, facing)
		highest = math.max(highest, ground:PointToObjectSpace(root.Position).Y)
	end)
	local turning = math.rad(math.abs(turn)) / mech:GetAttribute("TurnRate")
	local yaw, pushed = 0, Vector3.zero
	if turn ~= 0 then
		facing = (ground * CFrame.Angles(0, -math.rad(turn), 0)).LookVector
		task.wait(turning + 3)
		local look = ground:VectorToObjectSpace(root.CFrame.LookVector)
		yaw = math.deg(math.atan2(look.X, -look.Z))
		pushed = ground:PointToObjectSpace(root.Position) - start
	end
	-- The pilot turns the view to the door and holds W.
	facing, direction = out, out
	local track = {}
	for _ = 1, math.ceil(180 / mech:GetAttribute("Speed") + turning) + 5 do
		task.wait(1)
		table.insert(track, math.round(start.Z - ground:PointToObjectSpace(root.Position).Z))
	end
	stepping:Disconnect()
	local at = ground:PointToObjectSpace(root.Position)
	local gone = start.Z - at.Z
	MechDrive.forget(mech)
	mech:Destroy()
	local missed = math.abs((yaw - turn + 180) % 360 - 180)
	say(
		`{if inside == 0 and gone > 150 and missed < 10 then "PASS" else "STUCK"} {dock.Name} {label}, turns {turn}: `
			.. `stands in {inside} solid pieces{if inside > 0 then ` ({names})` else ""}, `
			.. `turned {math.round(yaw)} and moved {math.round(pushed.X)} aside, {math.round(-pushed.Z)} out while turning, `
			.. `drove {math.round(gone)} studs out, {math.round(at.X - start.X)} aside, rose {math.round(
				highest - start.Y
			)}. `
			.. `Each second: {table.concat(track, " ")}`
	)
	task.wait(0.5)
end

local function driveAll(dock)
	drive(dock, "starter mech", StarterKit.build, 0)
	drive(dock, "starter mech", StarterKit.build, 90)
	drive(dock, "120 wide, even", Builds.big(0, 0), 45)
	drive(dock, "120 wide, 4 right 4 back (trapped before)", Builds.big(4, 4), 45)
	for _, aside in { 6, -6 } do
		for _, along in { 6, -6 } do
			for _, turn in { 0, 45, -45, 90, -90, 180 } do
				local name = `120 wide, {if aside > 0 then "right" else "left"} {if along > 0 then "back" else "front"}`
				drive(dock, name, Builds.big(aside, along), turn)
			end
		end
	end
end
-- Both docks at once, about 12 minutes.
local running = 0
for _, dock in { old, new } do
	running += 1
	task.spawn(function()
		local ok, problem = pcall(driveAll, dock)
		if not ok then
			say(`STUCK the test itself broke in {dock.Name}: {problem}`)
		end
		running -= 1
	end)
end
repeat
	task.wait(1)
until running == 0

-- Pilots still stand on every catwalk.
local function stands(dock, name, x, y, z)
	local character = player.Character
	local body = character and character:FindFirstChild("HumanoidRootPart")
	local ground = dock.MechSpot.CFrame * CFrame.new(0, dock.MechSpot.Size.Y / 2, 0)
	player:RequestStreamAroundAsync((ground * CFrame.new(x, y, z)).Position, 5)
	character:PivotTo(ground * CFrame.new(x, y + 4, z))
	task.wait(5)
	local height = ground:PointToObjectSpace(body.Position).Y
	say(
		`{if height > y and height < y + 6 then "PASS" else "FELL"} {dock.Name}: pilot on the {name}, {math.round(
			height
		)} studs up`
	)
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
	stands(new, "landing of the stairs", -113, 22, -5)
end

-- The real thing: the player's own dock, with a mech that is built to one side.
local save = PlayerData.get(player)
save.builds[save.selected] = Builds.big(6, 6)
Docks.dock(player)
Docks.bringHome(player)
task.wait(3)
local mech = mechs:FindFirstChild(tostring(player.UserId))
local inside, names = touching(mech, own)
say(
	`{if inside == 0 then "PASS" else "STUCK"} {own.Name}: the player's own lopsided mech stands in {inside} solid pieces ({names})`
)
workspace:SetAttribute("DockTestReady", true)
say("RESULT done with the automatic part. Now plug in with E and drive")
while mech.Parent do
	task.wait(1)
	local at = own.MechSpot.CFrame:PointToObjectSpace(mech:GetPivot().Position)
	if mech:GetAttribute("Piloted") then
		say(`own mech: {math.round(-at.Z)} out, {math.round(at.X)} aside`)
	end
end
