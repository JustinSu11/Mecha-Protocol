-- Command bar, only in the test copy (Edit, or the server in Play): the crushed cars cast no shadow on each other any more, only the sheet
-- metal behind them does, and that gets lighter. HOLLOW 42, 34, 27 is what the arena has now.
local HOLLOW = Color3.fromRGB(62, 51, 41)
local cars, cores = 0, 0
for _, part in workspace.SoloYard.Arena:GetDescendants() do
	if part:IsA("MeshPart") and part.Name:find("_auto_core") then
		part.CastShadow, part.Color = true, HOLLOW
		cores += 1
	elseif part:IsA("MeshPart") and part.Name:find("_auto_") then
		part.CastShadow = false
		cars += 1
	end
end
print("ARENACARS", cars, "meshes of cars without a shadow,", cores, "of sheet metal in", HOLLOW)
