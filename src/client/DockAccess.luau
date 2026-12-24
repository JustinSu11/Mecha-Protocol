--!strict
-- Moves the lift of each dock on this player's device. The server says where it goes (src/server/DockAccess.luau). It never
-- moves the parts itself, so a part that streams in always arrives at the place it was built in: on the ground, with the
-- platform pulled in.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local DockPlan = require(ReplicatedStorage.Shared.DockPlan)

local DockAccess = {}

-- What moves, by its name in the dock, and how far it slides out when the platform slides 1 stud. The arm has two sections.
local SLIDES: { [string]: number } = { LiftCarriage = 0, LiftArm = 0.5, LiftPlatform = 1, LiftGate = 1, GroundGate = 0 }
-- These are only there while the platform is off the ground.
local GATES: { [string]: boolean } = { LiftGate = true, GroundGate = true }

-- Parts that move together, and where each one was built.
type Group = { folder: Instance, rest: { [BasePart]: CFrame }, fresh: boolean }
type Dock = {
	model: Instance,
	-- The middle of the lift's tower, looking at the mech.
	tower: CFrame,
	groups: { [string]: Group },
	height: number,
	reach: number,
}

local docks: { [Instance]: Dock } = {}

local function groupOf(folder: Instance): Group
	local group: Group = { folder = folder, rest = {}, fresh = true }
	local function add(item: Instance)
		if item:IsA("BasePart") then
			group.rest[item] = item.CFrame
			group.fresh = true
		end
	end
	for _, item in folder:GetDescendants() do
		add(item)
	end
	folder.DescendantAdded:Connect(add)
	folder.DescendantRemoving:Connect(function(item)
		if item:IsA("BasePart") then
			group.rest[item] = nil
		end
	end)
	return group
end

-- Whether this player stands on the platform now.
local function rider(dock: Dock): BasePart?
	local character = Players.LocalPlayer.Character
	local root = character and character.PrimaryPart
	if not root or root.Anchored then
		return nil
	end
	local at = dock.tower:PointToObjectSpace(root.Position) - Vector3.new(0, dock.height, -dock.reach)
	local isOn = math.abs(at.X) < DockPlan.LIFT_HALF and math.abs(at.Z) < DockPlan.LIFT_HALF and at.Y > 0 and at.Y < 12
	return if isOn then root else nil
end

local function moveLift(dock: Dock)
	local model = dock.model
	local stop, out, since =
		model:GetAttribute("LiftHeight"), model:GetAttribute("LiftReach"), model:GetAttribute("LiftSince")
	local height, reach = 0, 0
	if typeof(stop) == "number" and typeof(out) == "number" and typeof(since) == "number" then
		local elapsed = workspace:GetServerTimeNow() - since
		height, reach = DockPlan.liftAt(stop, out, model:GetAttribute("LiftUp") == true, elapsed)
	end
	local moved = height ~= dock.height or reach ~= dock.reach
	local root = if moved then rider(dock) else nil
	for name, group in dock.groups do
		if not moved and not group.fresh then
			continue
		end
		local slide = if name == "GroundGate" then CFrame.identity else CFrame.new(0, height, -reach * SLIDES[name])
		local by = dock.tower * slide * dock.tower:Inverse()
		for part, rest in group.rest do
			part.CFrame = by * rest
			if GATES[name] then
				if part:IsA("MeshPart") then
					part.Transparency = if height > 0 then 0 else 1
				else
					part.CanCollide = height > 0
				end
			end
		end
		group.fresh = false
	end
	if root then
		-- Physics alone would leave them behind when it slides, and hopping on the way down.
		root.CFrame += dock.tower:VectorToWorldSpace(Vector3.new(0, height - dock.height, dock.reach - reach))
	end
	dock.height, dock.reach = height, reach
end

local function watch(model: Instance)
	if docks[model] then
		return
	end
	local dock: Dock?
	local function look()
		local spot = model:FindFirstChild("MechSpot")
		if not dock and spot and spot:IsA("BasePart") then
			local middle = Vector3.new(DockPlan.LIFT_X, 0, DockPlan.LIFT_Z)
			dock = {
				model = model,
				tower = spot.CFrame * CFrame.lookAt(middle, Vector3.zero),
				groups = {},
				height = 0,
				reach = 0,
			}
			docks[model] = dock
		end
		for name in if dock then SLIDES else {} do
			local folder = model:FindFirstChild(name)
			if dock and folder and (not dock.groups[name] or dock.groups[name].folder ~= folder) then
				dock.groups[name] = groupOf(folder)
			end
		end
	end
	look()
	local arriving = model.ChildAdded:Connect(look)
	model.Destroying:Once(function()
		arriving:Disconnect()
		docks[model] = nil
	end)
end

function DockAccess.start()
	local ring = workspace:WaitForChild("SoloYard"):WaitForChild("HangarRing")
	local folder = ring:WaitForChild("Docks")
	folder.ChildAdded:Connect(watch)
	for _, model in folder:GetChildren() do
		watch(model)
	end
	-- Before physics, so nobody stands where the floor was a moment ago.
	RunService.PreSimulation:Connect(function()
		for _, dock in docks do
			moveLift(dock)
		end
	end)
end

return DockAccess
