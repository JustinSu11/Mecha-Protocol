--!strict
-- Drives the Getaway around the hangar ring: a copy of its owner's mech walks in front and pulls the dance car. The copy
-- can't fight or be hit. See "The Getaway" in docs/DESIGN.md.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local Getaway = require(ReplicatedStorage.Shared.Getaway)
local Looks = require(ReplicatedStorage.Shared.Looks)
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local Parts = require(ReplicatedStorage.Shared.Parts)
local DanceCar = require(script.Parent.DanceCar)
local MechAssembly = require(script.Parent.MechAssembly)

local Train = {}

export type Train = {
	-- What the riders hold on to. Its middle is on the hangar floor under the car.
	car: BasePart,
	stop: () -> (),
}

-- Every build pulls equally well: its top speed here, in studs per second. It needs some room to catch up.
local TOP_SPEED = 60
-- Seconds until the train is at full speed.
local STARTS_IN = 4
-- The mech walks toward a point this far ahead of it, in studs, and each stud it is behind makes it this much faster.
local AHEAD, CATCH_UP = 60, 0.5
-- The train waits for a mech that is this far behind. One that stays there for STUCK_AFTER seconds is put back.
local BEHIND, STUCK_AFTER = 25, 6
-- The two tow lines: how far apart the car's tow eyes are, and how thick and dark the lines are.
local EYES_APART, LINE_WIDE, LINE_COLOR = 14, 1.6, Color3.fromRGB(24, 25, 28)

-- How far the mech reaches back from its middle, in studs.
local function backOf(mech: Model): number
	local frame, size = mech:GetBoundingBox()
	return mech:GetPivot():PointToObjectSpace(frame.Position).Z + size.Z / 2
end

-- Where the mech is tied up, in the space of its root: the back of the block of its body that is farthest back, and the
-- lowest one of those. Also how wide that block is.
local function tiedAt(mech: Model, root: BasePart): (Vector3, number)
	local best: Vector3?, wide = nil, 0
	for _, block in mech:GetChildren() do
		if block:IsA("BasePart") and Parts.block[block.Name] then
			local at = root.CFrame:ToObjectSpace(block.CFrame)
			local half = at:VectorToWorldSpace(block.Size):Abs() / 2
			local back = Vector3.new(at.X, at.Y, at.Z + half.Z)
			if not best or back.Z > best.Z + 0.1 or (back.Z > best.Z - 0.1 and back.Y < best.Y) then
				best, wide = back, half.X * 2
			end
		end
	end
	return best or Vector3.zero, wide
end

-- Pulled tight, so they are straight.
local function addLines(mech: Model, root: BasePart, car: BasePart)
	local tied, wide = tiedAt(mech, root)
	for _, side in { -1, 1 } do
		local from, to = Instance.new("Attachment"), Instance.new("Attachment")
		from.Position = tied + Vector3.new(side * wide / 3, 0, 0)
		to.Position = Vector3.new(side * EYES_APART / 2, Getaway.DECK - 4, -Getaway.LONG / 2)
		from.Parent, to.Parent = root, car
		local line = Instance.new("Beam")
		line.Name = "TowLine"
		line.Attachment0, line.Attachment1 = from, to
		line.Width0, line.Width1 = LINE_WIDE, LINE_WIDE
		line.FaceCamera = true
		line.Segments = 1
		line.LightInfluence = 1
		line.Color = ColorSequence.new(LINE_COLOR)
		line.Transparency = NumberSequence.new(0)
		line.Parent = car
	end
end

-- `middle` is the middle of the map on the hangar floor, and `from` where the mech sets off, such as its dock.
function Train.start(build: BuildRules.Build, look: Looks.Look?, owner: string, middle: Vector3, from: Vector3): Train
	local angle = Getaway.angle(middle, from)
	local start = Getaway.place(middle, angle, 0)
	local mech = MechAssembly.create(if look then Looks.painted(build, look) else build, start)
	local root = mech.PrimaryPart
	assert(root, "The mech has no root")
	mech.Name = "Getaway"
	mech:SetAttribute(Looks.ATTRIBUTE, if look then look.id else nil)
	mech:SetAttribute("Pilot", owner)
	mech:SetAttribute("Speed", TOP_SPEED)
	for _, part in mech:GetDescendants() do
		if part:IsA("BasePart") then
			-- MechDrive holds it above the floor, so it doesn't need to touch anything.
			part.CanCollide, part.CanTouch, part.CanQuery = false, false, false
		end
	end
	-- How the mech stands on its place on the ring.
	local lift = start:ToObjectSpace(mech:GetPivot())
	local back = backOf(mech)
	local gap = back + Getaway.HITCH + Getaway.LONG / 2
	local car = DanceCar.create(Getaway.place(middle, angle, -gap))
	addLines(mech, root, car.root)
	car.model.Parent = workspace
	mech.Parent = workspace:FindFirstChild("Mechs")
	root:SetNetworkOwner(nil)
	car.root:SetNetworkOwner(nil)

	-- How far along the ring the mech should be, and since when it is too far behind.
	local along, time, late = 0, 0, 0
	local stepping = RunService.PreSimulation:Connect(function(seconds)
		time += seconds
		local position = root.Position
		-- Between half a trip behind and half a trip ahead.
		local turned = Getaway.angle(middle, position) - angle - along / Getaway.RADIUS
		local behind = -((turned + math.pi) % (2 * math.pi) - math.pi) * Getaway.RADIUS
		local speed = Getaway.SPEED * math.min(time / STARTS_IN, 1)
		if behind < BEHIND then
			late = 0
			along += speed * seconds
		else
			late += seconds
			if late > STUCK_AFTER then
				late = 0
				MechDrive.forget(mech)
				mech:PivotTo(Getaway.place(middle, angle, along) * lift)
				root.AssemblyLinearVelocity = Vector3.zero
			end
		end
		car.move(Getaway.place(middle, angle, along - gap))
		local way = (Getaway.place(middle, angle, along - behind + AHEAD).Position - position) * Vector3.new(1, 0, 1)
		local share = math.clamp((speed + behind * CATCH_UP) / TOP_SPEED, 0, 1)
		MechDrive.getUp(mech)
		MechDrive.step(mech, way.Unit * share, seconds, false, way.Unit)
	end)
	return {
		car = car.root,
		stop = function()
			stepping:Disconnect()
			MechDrive.forget(mech)
			mech:Destroy()
			car.model:Destroy()
		end,
	}
end

return Train
