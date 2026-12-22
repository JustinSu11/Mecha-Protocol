--!strict
-- What holds a wheel doesn't roll with it. Walk rolls a wheel by turning its whole model, so a piece that stays still hangs right
-- on the block instead. models/kit marks such a piece by its name, such as Hardware.Fork.
--
-- What holds the wheel is on one side of it, and has to be on the side of the mech. The mirrored wheel has the same turn, so that it
-- rolls the same way, and its model gets turned around instead.
local Fork = {}

-- On the mesh of the fork.
Fork.ATTRIBUTE = "Fork"
-- On the block of a wheel whose model is turned around.
Fork.FLIPPED = "Flipped"

-- Whether the open side of a wheel, its right, looks to the middle of the mech. `frame` is where it sits in the mech.
function Fork.isInward(frame: CFrame): boolean
	return frame.RightVector.X * frame.Position.X < -0.01
end

-- How the model of this block is turned, seen from the block.
function Fork.turn(block: BasePart): CFrame
	return if block:GetAttribute(Fork.FLIPPED) == true then CFrame.Angles(0, math.pi, 0) else CFrame.new()
end

-- Hangs every fork in this model on the block. `root` is the middle of the model.
function Fork.hold(block: BasePart, model: Model, root: BasePart)
	for _, item in model:GetDescendants() do
		if not item:IsA("BasePart") or item:GetAttribute(Fork.ATTRIBUTE) ~= true then
			continue
		end
		for _, joint in item:GetChildren() do
			if joint:IsA("JointInstance") or joint:IsA("WeldConstraint") then
				joint:Destroy()
			end
		end
		local hold = Instance.new("Weld")
		hold.Part0, hold.Part1 = block, item
		hold.C0 = Fork.turn(block) * root.CFrame:ToObjectSpace(item.CFrame)
		hold.Parent = item
	end
end

return Fork
