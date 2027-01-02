--!strict
-- Drives the two service arms of each hangar bay up to the mech in its dock, and back out of the way when it leaves. They are
-- only there to look at, so each player's device moves them by itself. models/map/bay_look.luau places them, with the tag and
-- the attributes. The numbers are in docs/maps/hangar-look.md.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local DockPlan = require(ReplicatedStorage.Shared.DockPlan)

local ServiceArms = {}

-- How far from the middle of the dock an arm waits, and how close the middle of its cart comes to the mech.
local REST, BESIDE = 292, 54
-- What an arm could touch: this far to both sides of the middle, and this high.
local LANE, TALL = 18, 90
-- Studs per second, and seconds between two looks at who is in the docks.
local SPEED, EVERY = 40, 0.5

type Arm = {
	part: BasePart,
	-- Where it waits, the middle of the floor under the mech, and on which side of it the arm is: 1 for right, -1 for left.
	rest: CFrame,
	dock: CFrame,
	side: number,
	-- How far from the middle of the dock it is, and where it goes.
	x: number,
	goal: number,
	-- The mech that the goal is for, and how many parts of it were there.
	mech: Model?,
	count: number,
	works: boolean,
}

local arms: { [Instance]: Arm } = {}

-- How far from the middle of the dock the arm on this side stops for a parked mech.
local function goalFor(arm: Arm, mech: Model): number
	local edge: number? = nil
	for _, item in mech:GetChildren() do
		if item:IsA("BasePart") and item:GetAttribute("Index") then
			local frame, size = arm.dock:ToObjectSpace(item.CFrame), item.Size
			local right, up, back = frame.RightVector * size.X, frame.UpVector * size.Y, frame.LookVector * size.Z
			local x = (math.abs(right.X) + math.abs(up.X) + math.abs(back.X)) / 2
			local y = (math.abs(right.Y) + math.abs(up.Y) + math.abs(back.Y)) / 2
			local z = (math.abs(right.Z) + math.abs(up.Z) + math.abs(back.Z)) / 2
			local at = frame.Position
			if math.abs(at.Z) - z < LANE and at.Y - y < TALL then
				edge = math.max(edge or 0, at.X * arm.side + x)
			end
		end
	end
	return if edge then math.min(edge + BESIDE, REST) else REST
end

local function look()
	local parked: { [Model]: BasePart } = {}
	local mechs = workspace:FindFirstChild("Mechs")
	for _, mech in if mechs then mechs:GetChildren() else {} do
		local root = if mech:IsA("Model") then mech.PrimaryPart else nil
		-- Parked mechs are anchored.
		if mech:IsA("Model") and root and root.Anchored then
			parked[mech] = root
		end
	end
	for _, arm in arms do
		local guest: Model? = nil
		for mech, root in parked do
			local long = mech:GetAttribute("Size")
			if
				DockPlan.isNear(arm.dock:PointToObjectSpace(root.Position), if type(long) == "number" then long else 0)
			then
				guest = mech
			end
		end
		local count = if guest then #guest:GetChildren() else 0
		if guest ~= arm.mech or count ~= arm.count then
			arm.mech, arm.count = guest, count
			arm.goal = if guest then goalFor(arm, guest) else REST
		end
	end
end

local function move(seconds: number)
	for _, arm in arms do
		local way = arm.goal - arm.x
		-- At the mech it welds (WorldLife.luau).
		local works = way == 0 and arm.goal < REST
		if works ~= arm.works then
			arm.works = works
			arm.part:SetAttribute("Works", works)
		end
		if way == 0 then
			continue
		end
		-- It slows down over the last studs.
		local step = math.clamp(math.abs(way) * 2, 3, SPEED) * seconds
		arm.x = if math.abs(way) <= step then arm.goal else arm.x + math.sign(way) * step
		arm.part.CFrame = arm.rest + arm.dock.RightVector * arm.side * (arm.x - REST)
	end
end

local function add(part: Instance)
	local side, dock = part:GetAttribute("Side"), part:GetAttribute("Dock")
	if part:IsA("BasePart") and type(side) == "number" and typeof(dock) == "CFrame" then
		arms[part] = {
			part = part,
			rest = part.CFrame,
			dock = dock,
			side = side,
			x = REST,
			goal = REST,
			mech = nil,
			count = 0,
			works = false,
		}
	end
end

function ServiceArms.start()
	CollectionService:GetInstanceAddedSignal("ServiceArm"):Connect(add)
	CollectionService:GetInstanceRemovedSignal("ServiceArm"):Connect(function(part)
		arms[part] = nil
	end)
	for _, part in CollectionService:GetTagged("ServiceArm") do
		add(part)
	end
	RunService.PreRender:Connect(move)
	while true do
		look()
		task.wait(EVERY)
	end
end

return ServiceArms
