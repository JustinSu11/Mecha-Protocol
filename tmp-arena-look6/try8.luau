-- Three small corrections of color, tried in the open window after the build. Run it once in Studio (Edit).
local tops, cores = 0, 0
for _, part in workspace:GetDescendants() do
	if not part:IsA("MeshPart") then
		continue
	end
	-- The tops of rocks in the shade of a cliff: nearly black next to the camera.
	if string.find(part.Name, "^Face.+Top$") and part.Color.R < 0.3 then
		part.Color = Color3.new(part.Color.R / 0.45 * 0.72, part.Color.G / 0.45 * 0.72, part.Color.B / 0.45 * 0.72)
		tops += 1
	end
	-- What one sees between the crushed cars of a stack: dark and calm, or the cars in front of it get lost in it.
	local paint = string.match(part.Name, "_auto_(%a+)")
	local look = part:FindFirstChildOfClass("SurfaceAppearance")
	if look and paint == "core" then
		look.Color, part.Color = Color3.fromHex("372C23"), Color3.fromHex("2A221B")
		cores += 1
	elseif look and paint == "shade" then
		look.Color = Color3.fromHex("5E4F42")
	end
end
-- Dry grass like straw instead of olive.
workspace.Terrain:SetMaterialColor(Enum.Material.Grass, Color3.fromRGB(125, 101, 63))
print(`ALOOK try8: {tops} tops, {cores} cores`)
