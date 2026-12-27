-- Edit, command bar, only in the test copy, after cars.luau: the sheet metal behind the crushed cars shows its own color instead of the dark
-- picture, in the arena and in the pieces that each match puts there.
local COLOR = Color3.fromRGB(45, 37, 30)
local count = 0
for _, folder in { workspace.SoloYard.Arena, game:GetService("ServerStorage").ScrapyardKit } do
	for _, part in folder:GetDescendants() do
		if part:IsA("MeshPart") and part.Name:find("_auto_core") then
			local look = part:FindFirstChildOfClass("SurfaceAppearance")
			if look then
				look:Destroy()
			end
			part.Material, part.MaterialVariant, part.Color = Enum.Material.CorrodedMetal, "", COLOR
			count += 1
		end
	end
end
print("ARENACORES", count, "pieces of sheet metal in", COLOR)
