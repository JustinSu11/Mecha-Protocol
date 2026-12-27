-- Edit, command bar, only in the test copy, after foot.luau: the far hills with a thin neck (Stack, StackFlat, StackSplit) turn into buttes and walls,
-- because one of them looked as if it floated over the stands.
local PLAIN_LOW, LOW, FOOT_IN, FOOT_WIDE, LARGEST = 700, 225, 90, 1.25, 2048
local ring = workspace.SoloYard.Arena:FindFirstChild("Horizon", true)
local donors, thin = {}, {}
for _, mesa in ring:GetChildren() do
	if mesa:IsA("Model") and mesa:FindFirstChild("Foot") then
		local first = mesa:GetChildren()[1]
		if first.Name:find("^Stack") then
			table.insert(thin, { mesa = mesa, wide = first.Size.X })
		else
			donors[first.Name] = donors[first.Name] or mesa
		end
	end
end
assert(donors.Butte and donors.Wall, "no butte or no wall among the hills")
for index, item in thin do
	local donor = donors[if index % 3 == 0 then "Wall" else "Butte"]
	local first = donor:GetChildren()[1]
	local factor = math.min(item.wide / first.Size.X, LARGEST / first.Size.X)
	local at, from = item.mesa.WorldPivot, donor.WorldPivot
	item.mesa:ClearAllChildren()
	for _, part in donor:GetChildren() do
		local copy = part:Clone()
		local offset = from:ToObjectSpace(part.CFrame)
		if part.Name == "Foot" then
			local drop, high = PLAIN_LOW - LOW, PLAIN_LOW - LOW + FOOT_IN
			local size = first.Size * factor * FOOT_WIDE
			copy.Size = Vector3.new(size.X, high, size.Z):Min(Vector3.one * LARGEST)
			copy.CFrame = at * CFrame.new(offset.X * factor, high / 2 - drop, offset.Z * factor) * offset.Rotation
		else
			copy.Size = part.Size * factor
			copy.CFrame = at * CFrame.new(offset.Position * factor) * offset.Rotation
		end
		copy.Parent = item.mesa
	end
	item.mesa.WorldPivot = at
end
print("ARENAHILLS", #thin, "hills with a thin neck are buttes and walls now")
