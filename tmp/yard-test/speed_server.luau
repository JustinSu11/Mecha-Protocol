-- Test only, never part of the game. How fast a device draws the yard with 32 mechs (JOB6.md). Runs instead of server.luau when
-- Workspace.YardSpeed is set in Edit.
-- The same 31 mechs walk the same circles in the yard and on the flat arena, so the difference is what the hangar costs.
-- speed_into.luau puts it into any local copy that has the new hangar (SPEED.md).
if not workspace:GetAttribute("YardSpeed") then
	return
end
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Server = script.Parent.Server
local Trial = ReplicatedStorage.YardTrial
local Builds = require(Trial.builds)
local Plan = require(Trial.giant_plan)
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local Docks = require(Server.Docks)
local FirstFight = require(Server.FirstFight)
local MechAssembly = require(Server.MechAssembly)

local V = Vector3.new
local function say(text)
	print("YARDSPEED " .. text)
end
local yard = workspace.SoloYard
local docks = yard.HangarRing.Docks
local measure = Instance.new("RemoteFunction")
measure.Name = "YardMeasure"
measure.Parent = Trial

local mechs = workspace:WaitForChild("Mechs", 120)
local player = Players:GetPlayers()[1] or Players.PlayerAdded:Wait()
repeat
	task.wait(0.5)
until Docks.homeOf(player) and Docks.isDocked(player)
task.wait(6)
FirstFight.skip(player)
local own, near = nil, math.huge
for _, dock in docks:GetChildren() do
	local far = (dock.MechSpot.Position - Docks.homeOf(player)).Magnitude
	if far < near then
		own, near = dock, far
	end
end

-- One of twelve is as big as a mech gets, four are lopsided, and the rest are the size most players build.
local KINDS = {
	"giant",
	"small",
	"lopsided",
	"small",
	"small",
	"lopsided",
	"small",
	"small",
	"lopsided",
	"small",
	"lopsided",
	"small",
}
local walking, made = {}, {}
local function add(kind, frame, isParked)
	local mech = MechAssembly.create(Builds[kind], frame)
	mech.Name = "Speed" .. #made + 1
	mech.PrimaryPart.Anchored = isParked
	mech.Parent = mechs
	if not isParked then
		mech.PrimaryPart:SetNetworkOwner(nil)
	end
	table.insert(made, mech)
	task.wait()
	return mech
end
local function clear()
	walking = {}
	for _, mech in made do
		MechDrive.forget(mech)
		mech:Destroy()
	end
	made = {}
end
local function park()
	local index = 0
	for _, dock in docks:GetChildren() do
		if dock ~= own then
			index += 1
			local spot = dock.MechSpot
			add(KINDS[index % #KINDS + 1], spot.CFrame * CFrame.new(0, spot.Size.Y / 2, 0), true)
		end
	end
end
-- Three circles that miss the stage and the targets, with 8, 11 and 12 mechs.
local CIRCLES = { { 620, 8 }, { 1000, 11 }, { 1900, 12 } }
local function walk(middle)
	local index = 0
	for _, circle in CIRCLES do
		for slot = 1, circle[2] do
			index += 1
			local angle = slot * 2 * math.pi / circle[2]
			local out = V(math.cos(angle), 0, math.sin(angle))
			local along = out:Cross(Vector3.yAxis)
			-- `create` puts the feet on the frame.
			local at = middle + out * circle[1] + V(0, 10, 0)
			local mech = add(KINDS[index % #KINDS + 1], CFrame.lookAt(at, at + along), false)
			walking[mech] = { middle = middle, radius = circle[1] }
		end
	end
end
RunService.PreSimulation:Connect(function(seconds)
	for mech, path in walking do
		local root = mech.PrimaryPart
		if root and mech.Parent then
			local off = (root.Position - path.middle) * V(1, 0, 1)
			local out = off.Unit
			local way = (out:Cross(Vector3.yAxis) + out * math.clamp((path.radius - off.Magnitude) / 150, -1, 1)).Unit
			MechDrive.step(mech, way, seconds, false, way)
		end
	end
end)

-- From the middle, in the axes of bay 1: where the camera is, and what it looks at. The last one is a pilot in the hall.
local VIEWS = {
	{ "from a gate", V(0, 190, 2900), V(0, 120, 0) },
	{ "behind a big mech", V(0, 330, 2300), V(0, 60, 900) },
	{ "a pilot on the stage", V(0, 72, 290), V(0, 200, 1600) },
	{ "from the dock", V(0, 190, Plan.DOCK + 210), V(0, 100, 1500) },
}
local focus = Instance.new("Part")
focus.Name, focus.Size, focus.Transparency = "YardFocus", V(1, 1, 1), 1
focus.Anchored, focus.CanCollide, focus.CanQuery, focus.CanTouch = true, false, false, false
focus.Parent = workspace
local function look(round, middle, isBare)
	local bay = CFrame.new(middle) * CFrame.Angles(0, math.rad(Plan.turn(1)), 0)
	for _, view in VIEWS do
		-- The map loads around where the camera is, as it would around a player's mech.
		focus.CFrame = bay * CFrame.new(view[2])
		player.ReplicationFocus = focus
		local ok, text = pcall(function()
			return measure:InvokeClient(
				player,
				`{round}, {view[1]}`,
				CFrame.lookAt(bay * view[2], bay * view[3]),
				isBare
			)
		end)
		if not ok then
			say(`FAIL {round}: {text}`)
		end
		local slowest, gone = math.huge, 0
		for mech in walking do
			local root = mech.PrimaryPart
			if not root or not mech.Parent or math.abs(root.Position.Y - middle.Y) > 400 then
				gone += 1
			else
				slowest = math.min(slowest, root.AssemblyLinearVelocity.Magnitude)
			end
		end
		if next(walking) then
			say(`  {#made - gone} of {#made} mechs still walk, the slowest at {math.round(slowest)} studs a second`)
		end
	end
end
local here, away = yard:GetAttribute("HangarMiddle"), yard:GetAttribute("Middle")
for pass = 1, 2 do
	look(`{pass} empty yard`, here, false)
	look(`{pass} empty yard without the look`, here, true)
	park()
	look(`{pass} 32 parked`, here, false)
	clear()
	walk(here)
	task.wait(3)
	look(`{pass} 32 walk in the yard`, here, false)
	clear()
	-- Only in the test place with its flat arena. In the real one the circles would lead through hills and wrecks.
	if yard:GetAttribute("ArenaApothem") <= 3000 then
		walk(away)
		task.wait(3)
		look(`{pass} 32 walk on the flat arena`, away, false)
		clear()
	end
end
player.ReplicationFocus = nil
say("RESULT done")
