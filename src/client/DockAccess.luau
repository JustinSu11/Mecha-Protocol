--!strict
-- Moves the bridge and the lift of each dock on this player's device. The server says where they should be
-- (src/server/DockAccess.luau). It never moves their parts itself, so a part that streams in always arrives at the place
-- it was built in: the bridge closed, and the car on the hangar floor.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local DockPlan = require(ReplicatedStorage.Shared.DockPlan)

local DockAccess = {}

type Group = { folder: Instance, rest: { [BasePart]: CFrame }, fresh: boolean }
type Dock = {
	model: Instance,
	ground: CFrame,
	left: Group?,
	right: Group?,
	car: Group?,
	-- One gate for each stop of the lift, named after it. It is open while the car stands there.
	gates: Group?,
	-- The gates at the ends of the upper walkway. They are open while the bridge is closed.
	barriers: Group?,
	-- 0 is closed and 1 is open.
	open: number,
	height: number,
}

local docks: { [Instance]: Dock } = {}

-- A folder of parts that move together, and where each one was built.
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

local function move(group: Group, by: CFrame)
	group.fresh = false
	for part, rest in group.rest do
		part.CFrame = by * rest
	end
end

-- Shuts or opens gates. They are built shut, so one that streams in late never leaves a drop open.
local function setGates(group: Group, isShut: (part: BasePart) -> boolean)
	group.fresh = false
	for part in group.rest do
		local shut = isShut(part)
		if part:IsA("MeshPart") then
			part.Transparency = if shut then 0 else 1
		else
			part.CanCollide = shut
		end
	end
end

-- The turn of one half of the bridge about its post, as a move in the world.
local function swing(ground: CFrame, side: number, open: number): CFrame
	local post = ground * CFrame.new(side * DockPlan.HINGE_X, 0, DockPlan.HINGE_Z)
	return post * CFrame.Angles(0, DockPlan.bridgeTurn(side, open), 0) * post:Inverse()
end

local function moveBridge(dock: Dock, seconds: number)
	local goal = if dock.model:GetAttribute("BridgeClosed") == true then 0 else 1
	local step = seconds / DockPlan.SWING
	local open = dock.open + math.clamp(goal - dock.open, -step, step)
	local moved = open ~= dock.open
	dock.open = open
	for side, half in { [-1] = dock.left, [1] = dock.right } :: { [number]: Group } do
		if half.fresh then
			-- It is built without collision, for the server's bots.
			for part in half.rest do
				part.CanCollide = not part:IsA("MeshPart")
			end
		end
		if moved or half.fresh then
			move(half, swing(dock.ground, side, open))
		end
	end
	local barriers = dock.barriers
	if barriers and (moved or barriers.fresh) then
		setGates(barriers, function()
			return open > 0
		end)
	end
end

-- Whether this player stands in the car while it is at `height`.
local function rider(dock: Dock, height: number): BasePart?
	local character = Players.LocalPlayer.Character
	local root = character and character.PrimaryPart
	if not root or root.Anchored then
		return nil
	end
	local at = dock.ground:PointToObjectSpace(root.Position)
	local inside = math.abs(at.X - DockPlan.LIFT_X) < DockPlan.LIFT_HALF
		and math.abs(at.Z - DockPlan.LIFT_Z) < DockPlan.LIFT_HALF
		and at.Y > height
		and at.Y < height + 12
	return if inside then root else nil
end

local function moveGates(dock: Dock, gates: Group)
	setGates(gates, function(part)
		local gate = part.Parent
		local stop = gate and tonumber(gate.Name)
		return not stop or math.abs(dock.height - DockPlan.STOPS[stop]) > 0.5
	end)
end

local function moveLift(dock: Dock)
	local car, model = dock.car, dock.model
	local from, to, since =
		model:GetAttribute("LiftFrom"), model:GetAttribute("LiftTo"), model:GetAttribute("LiftSince")
	if not car or typeof(from) ~= "number" or typeof(to) ~= "number" or typeof(since) ~= "number" then
		return
	end
	local height = DockPlan.liftHeight(from, to, workspace:GetServerTimeNow() - since)
	local gates = dock.gates
	if height == dock.height and not car.fresh then
		if gates and gates.fresh then
			moveGates(dock, gates)
		end
		return
	end
	local root = rider(dock, dock.height)
	move(car, CFrame.new(0, height, 0))
	if root then
		-- Physics alone would leave them hopping on the way down.
		root.CFrame += Vector3.new(0, height - dock.height, 0)
	end
	dock.height = height
	if gates then
		moveGates(dock, gates)
	end
end

local function watch(model: Instance)
	if docks[model] then
		return
	end
	local dock: Dock?
	local function look()
		local spot = model:FindFirstChild("MechSpot")
		if not dock and spot and spot:IsA("BasePart") then
			local open = if model:GetAttribute("BridgeClosed") == true then 0 else 1
			dock = {
				model = model,
				ground = spot.CFrame,
				left = nil,
				right = nil,
				car = nil,
				gates = nil,
				barriers = nil,
				open = open,
				height = 0,
			}
			docks[model] = dock
		end
		if not dock then
			return
		end
		local left, right, car =
			model:FindFirstChild("BridgeLeft"), model:FindFirstChild("BridgeRight"), model:FindFirstChild("LiftCar")
		if left and (not dock.left or dock.left.folder ~= left) then
			dock.left = groupOf(left)
		end
		if right and (not dock.right or dock.right.folder ~= right) then
			dock.right = groupOf(right)
		end
		if car and (not dock.car or dock.car.folder ~= car) then
			dock.car = groupOf(car)
		end
		local gates, barriers = model:FindFirstChild("LiftGates"), model:FindFirstChild("BridgeGates")
		if gates and (not dock.gates or dock.gates.folder ~= gates) then
			dock.gates = groupOf(gates)
		end
		if barriers and (not dock.barriers or dock.barriers.folder ~= barriers) then
			dock.barriers = groupOf(barriers)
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
	RunService.PreSimulation:Connect(function(seconds)
		for _, dock in docks do
			moveBridge(dock, seconds)
			moveLift(dock)
		end
	end)
end

return DockAccess
