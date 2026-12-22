--!strict
-- What holds a wheel doesn't roll with it. Walk rolls a wheel by turning its whole model, so a piece that stays still hangs right
-- on the block instead. models/kit marks such a piece by its name, such as Hardware.Fork.
local Fork = {}

-- On the mesh of the fork.
Fork.ATTRIBUTE = "Fork"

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
		hold.C0 = root.CFrame:ToObjectSpace(item.CFrame)
		hold.Parent = item
	end
end

return Fork
