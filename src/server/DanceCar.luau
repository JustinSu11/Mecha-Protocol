--!strict
-- Makes the dance car of the Getaway drive: one solid body that nothing can push, held on its way by two constraints.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local DanceCarBody = require(ReplicatedStorage.Shared.DanceCarBody)

local DanceCar = {}

export type Car = { model: Model, root: BasePart, move: (at: CFrame) -> () }

-- Heavy enough that the riders on it don't matter.
local ROOT_SIZE, DENSITY = Vector3.new(20, 6, 60), 20
-- How closely it follows where it is told to be.
local RESPONSE = 60

-- The car, standing at `at` on the hangar floor. Call `move` every physics step with where it should be.
function DanceCar.create(at: CFrame): Car
	local root = Instance.new("Part")
	root.Name = "Root"
	root.Size = ROOT_SIZE
	root.Transparency = 1
	root.RootPriority = 127
	root.CustomPhysicalProperties = PhysicalProperties.new(DENSITY, 0.3, 0)
	local car = DanceCarBody.build(root)
	-- Everyone sees it from far away, and a rider who hops on from the other side of the ring needs it at once.
	car.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	for _, part in car:GetDescendants() do
		if part:IsA("BasePart") then
			-- It passes through mechs and people, so it can't push anyone or get stuck.
			part.Anchored, part.CanCollide, part.CanTouch, part.CanQuery = false, false, false, false
			if part ~= root then
				part.Massless = true
				local weld = Instance.new("Weld")
				weld.Part0, weld.Part1 = root, part
				weld.C0 = part.CFrame
				weld.Parent = part
			end
		end
	end
	car:PivotTo(at)
	local middle = Instance.new("Attachment")
	middle.Name = "Middle"
	middle.Parent = root
	local position = Instance.new("AlignPosition")
	position.Mode = Enum.PositionAlignmentMode.OneAttachment
	position.Attachment0 = middle
	position.ForceLimitMode = Enum.ForceLimitMode.Magnitude
	position.MaxForce = math.huge
	position.MaxVelocity = math.huge
	position.Responsiveness = RESPONSE
	position.Position = at.Position
	position.Parent = root
	local turn = Instance.new("AlignOrientation")
	turn.Mode = Enum.OrientationAlignmentMode.OneAttachment
	turn.Attachment0 = middle
	turn.MaxTorque = math.huge
	turn.Responsiveness = RESPONSE
	turn.CFrame = at.Rotation
	turn.Parent = root
	return {
		model = car,
		root = root,
		move = function(to: CFrame)
			position.Position = to.Position
			turn.CFrame = to.Rotation
		end,
	}
end

return DanceCar
