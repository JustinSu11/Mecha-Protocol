-- Edit, command bar, only in the test copy: gives the mesas behind the stadium the foot that models/map/wrecks.luau gives them from now on.
local LOW, PLAIN_LOW, FOOT_IN, FOOT_WIDE, LARGEST = 225, 700, 90, 1.25, 2048
local arena = workspace.SoloYard.Arena
local ring = arena:FindFirstChild("Horizon", true)
local middle = arena:GetAttribute("Middle")
local count = 0
for _, mesa in ring:GetChildren() do
	if
		mesa:IsA("Model")
		and math.abs(mesa.WorldPivot.Position.Y - (middle.Y - LOW)) < 5
		and not mesa:FindFirstChild("Foot")
	then
		local foot = mesa:GetChildren()[1]:Clone()
		local pivot = mesa.WorldPivot
		local flat = pivot:ToObjectSpace(foot.CFrame)
		local drop, high = PLAIN_LOW - LOW, PLAIN_LOW - LOW + FOOT_IN
		foot.Name = "Foot"
		foot.Size = Vector3.new(foot.Size.X * FOOT_WIDE, high, foot.Size.Z * FOOT_WIDE):Min(Vector3.one * LARGEST)
		foot.CFrame = pivot * CFrame.new(flat.X, high / 2 - drop, flat.Z) * flat.Rotation
		foot.Parent = mesa
		count += 1
	end
end
print("ARENAFOOT", count, "of 30 mesas have a foot now")
