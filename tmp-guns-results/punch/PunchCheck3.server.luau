-- Test only, never in the repo's src. ServerScriptService.PunchCheck, in the local copy, with the Workspace attributes
-- MechTest = 0 and PunchCheckCenter (a Vector3 on flat, open ground with 300 studs free around it).
-- Gives the player a mech with two punching arms, puts one enemy at a time near it, holds the trigger with the crosshair
-- where the normal camera has it, and prints what happened. PunchCheck.client.luau does the player's part.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Server = game:GetService("ServerScriptService"):WaitForChild("Server")
local BotBrain = require(Server.BotBrain)
local BotBuilds = require(Server.BotBuilds)
local Bots = require(Server.Bots)
local Collisions = require(Server.Collisions)
local MechAssembly = require(Server.MechAssembly)
local MechHealth = require(Server.MechHealth)
local MoveGuard = require(Server.MoveGuard)
local Barrel = require(ReplicatedStorage.Shared.Barrel)
local StarterKit = require(ReplicatedStorage.Shared.StarterKit)

local ask = Instance.new("RemoteFunction")
ask.Name = "PunchCheck"
ask.Parent = ReplicatedStorage
local CENTER = workspace:GetAttribute("PunchCheckCenter") or Vector3.new(0, 0, 0)
local folder = workspace:WaitForChild("Mechs")

local withArms
for _, build in BotBuilds.list do
	for _, placed in build do
		if placed.id == "JunkFist" then
			withArms = build
		end
	end
end
assert(withArms, "No bot has fists")

local function ground(at: Vector3): Vector3
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { folder }
	local down = workspace:Raycast(Vector3.new(at.X, CENTER.Y + 300, at.Z), -Vector3.yAxis * 1500, params)
	return if down then down.Position else at
end

local function spawnMech(build, name: string, at: CFrame): Model
	local mech = MechAssembly.create(build, at)
	mech.Name = name
	mech:SetAttribute("Armed", true)
	MechHealth.add(mech, build, function() end)
	Collisions.add(mech)
	mech.Parent = folder
	return mech
end

local function blocksOf(mech: Model): { BasePart }
	local blocks = {}
	for _, block in mech:GetChildren() do
		if block:IsA("BasePart") and block:GetAttribute("Index") ~= nil then
			table.insert(blocks, block)
		end
	end
	return blocks
end

-- How far a mech reaches from its pivot along a direction.
local function extent(mech: Model, way: Vector3): number
	local far = -math.huge
	for _, block in blocksOf(mech) do
		local frame, half = block.CFrame, block.Size / 2
		local wide = math.abs(frame.RightVector:Dot(way)) * half.X
			+ math.abs(frame.UpVector:Dot(way)) * half.Y
			+ math.abs(frame.LookVector:Dot(way)) * half.Z
		far = math.max(far, (frame.Position - mech:GetPivot().Position):Dot(way) + wide)
	end
	return far
end

-- The shortest way from a shoulder to a mech, in studs.
local function nearest(fighter: Model, enemy: Model): number
	local best = math.huge
	for _, arm in blocksOf(fighter) do
		if Barrel.isPunch(arm) then
			local from = Barrel.base(arm)
			for _, block in blocksOf(enemy) do
				local inside, half = block.CFrame:PointToObjectSpace(from), block.Size / 2
				local spot = Vector3.new(
					math.clamp(inside.X, -half.X, half.X),
					math.clamp(inside.Y, -half.Y, half.Y),
					math.clamp(inside.Z, -half.Z, half.Z)
				)
				best = math.min(best, (spot - inside).Magnitude)
			end
		end
	end
	return best
end

local function count(mech: Model, key: string): number
	local value = mech:GetAttribute(key)
	return if typeof(value) == "number" then value else 0
end

local player = Players:GetPlayers()[1] or Players.PlayerAdded:Wait()
local own = folder:WaitForChild(tostring(player.UserId), 60)
task.wait(3)
if own then
	own:Destroy()
end
local fighter = spawnMech(withArms, tostring(player.UserId), CFrame.new(ground(CENTER)))
fighter.PrimaryPart:SetNetworkOwner(player)
player.ReplicationFocus = fighter.PrimaryPart
MoveGuard.watch(fighter)
fighter:SetAttribute("Weapon", "Fist")
fighter:SetAttribute("Piloted", true)
task.wait(8)

-- The lowest of the bots, which the crosshair passes over the most.
local low, lowest = nil, math.huge
local long, longest = nil, 0
for index, build in BotBuilds.list do
	local try = MechAssembly.create(build, CFrame.new(0, 5000, 0))
	local _, size = try:GetBoundingBox()
	if size.Y < lowest then
		low, lowest = build, size.Y
	end
	if size.Z > longest then
		long, longest = build, size.Z
	end
	try:Destroy()
end

local CASES = {
	{ name = "starter 5 ahead", build = StarterKit.build, gap = 5 },
	{ name = "starter 25 ahead", build = StarterKit.build, gap = 25 },
	{ name = "low mech 5 ahead, a", build = low, gap = 5 },
	{ name = "low mech 5 ahead, b", build = low, gap = 5 },
	{ name = "low mech 5 ahead, c", build = low, gap = 5 },
	{ name = "low mech 10 ahead", build = low, gap = 10 },
	{ name = "low mech 15 ahead, a", build = low, gap = 15 },
	{ name = "low mech 15 ahead, b", build = low, gap = 15 },
	{ name = "low mech 20 ahead, a", build = low, gap = 20 },
	{ name = "low mech 20 ahead, b", build = low, gap = 20 },
	{ name = "low mech 10 ahead behind a wall: NO punch", build = low, gap = 10, wall = true },
	{ name = "low mech 10 ahead, wall gone", build = low, gap = 10 },
	{ name = "longest mech 10 ahead, a", build = long, gap = 10 },
	{ name = "longest mech 10 ahead, b", build = long, gap = 10 },
}
print(`PUNCHCHECK lowest mech {math.round(lowest)} studs high, longest mech {math.round(longest)} studs long`)
for _, case in CASES do
	local look: Vector3 = ask:InvokeClient(player, "look")
	local way = CFrame.Angles(0, math.rad(case.turn or 0), 0) * look
	local enemy: Model? = nil
	local wall: Part? = nil
	local pivot = fighter:GetPivot().Position
	if case.build then
		local made = spawnMech(case.build, "PunchTarget", CFrame.new(ground(pivot + way * 600)))
		-- Faces the fighter.
		made:PivotTo(CFrame.lookAlong(made:GetPivot().Position, -way))
		local far = extent(fighter, way) + case.gap + extent(made, -way)
		local floor = ground(pivot + way * far)
		local was = ground(made:GetPivot().Position)
		local at = pivot + way * far
		made:PivotTo(CFrame.lookAlong(Vector3.new(at.X, made:GetPivot().Position.Y - was.Y + floor.Y, at.Z), -way))
		made.PrimaryPart.Anchored = true
		enemy = made
		if case.wall then
			local block = Instance.new("Part")
			block.Name = "PunchWall"
			block.Anchored = true
			block.Size = Vector3.new(260, 260, 4)
			local spot = pivot + way * (extent(fighter, way) + case.gap / 2)
			block.CFrame = CFrame.lookAlong(spot, way)
			block.Parent = workspace
			wall = block
		end
	end
	fighter:SetAttribute("Squad", if case.squad then "Red" else nil)
	if enemy and case.squad then
		enemy:SetAttribute("Squad", "Red")
	end
	task.wait(1.5)
	local punches = count(fighter, "Punches")
	local left: RBXScriptConnection? = nil
	if enemy and case.leaves then
		left = fighter:GetAttributeChangedSignal("Punches"):Once(function()
			task.wait(0.1)
			enemy:PivotTo(enemy:GetPivot() + way * 150)
		end)
	end
	local close = if enemy then nearest(fighter, enemy) else -1
	local answer = ask:InvokeClient(player, if case.leaves then "tap" else "hold", case.name)
	task.wait(0.6)
	print(
		`PUNCHCHECK {case.name} | shoulder to mech {math.round(close)} | crosshair {answer.mark} | aim {math.round(answer.aim)} studs away`
			.. ` | punches {count(fighter, "Punches") - punches} | hits {if enemy then count(enemy, "Hits") else 0}`
			.. ` | marks {answer.log} | find {string.format("%.3f", answer.cost)} ms, slowest single {string.format("%.3f", answer.worst)} ms`
	)
	if left then
		left:Disconnect()
	end
	if enemy then
		enemy:Destroy()
	end
	if wall then
		wall:Destroy()
	end
	task.wait(0.5)
end
fighter:SetAttribute("Squad", nil)

-- The stage for the pictures: a low mech 20 ahead that comes back whenever PunchAgain changes.
local look: Vector3 = ask:InvokeClient(player, "look")
local function stage()
	local old = folder:FindFirstChild("PunchTarget")
	if old then
		old:Destroy()
	end
	fighter:SetAttribute("Punches", 0)
	local pivot = fighter:GetPivot().Position
	local made = spawnMech(low, "PunchTarget", CFrame.new(ground(pivot + look * 600)))
	made:PivotTo(CFrame.lookAlong(made:GetPivot().Position, -look))
	local at = pivot + look * (extent(fighter, look) + 20 + extent(made, -look))
	made:PivotTo(CFrame.lookAlong(Vector3.new(at.X, made:GetPivot().Position.Y, at.Z), -look))
	made.PrimaryPart.Anchored = true
end
workspace:GetAttributeChangedSignal("PunchAgain"):Connect(stage)
stage()
print("PUNCHCHECK stage ready")
