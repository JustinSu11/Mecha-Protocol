-- Calmer crushed cars, tried in the open window. Run it in Studio (Edit) with TRY = 1, 2 or 3; 1 is how the kit built them.
-- The cars deep inside of a stack (shade, core) stop showing their windows: with Overlay, what isn't paint shows the part's own color.
local TRY = 2
local COLORS = {
	{
		bone = "AFA595",
		gray = "81786B",
		slate = "646C72",
		blue = "5D788A",
		rust = "85492E",
		shade = "40382F",
		core = "291E18",
	},
	{
		bone = "978A78",
		gray = "776B5B",
		slate = "5B6063",
		blue = "4F6A7C",
		rust = "7C452C",
		shade = "3A3029",
		core = "2A211B",
		glass = "202224",
	},
	{
		bone = "978A78",
		gray = "776B5B",
		slate = "5B6063",
		blue = "4F6A7C",
		rust = "7C452C",
		shade = "57483B",
		core = "463A30",
		glass = "35322F",
	},
}
local set, count = COLORS[TRY], 0
for _, root in { workspace, game:GetService("ReplicatedStorage"), game:GetService("ServerStorage") } do
	for _, look in root:GetDescendants() do
		if not (look:IsA("SurfaceAppearance") and look.Parent and look.Parent:IsA("BasePart")) then
			continue
		end
		local paint = string.match(look.Parent.Name, "_auto_(%a+)")
		if paint and set[paint] then
			local inside = paint == "shade" or paint == "core"
			look.Color = Color3.fromHex(set[paint])
			look.AlphaMode = if inside and set.glass then Enum.AlphaMode.Overlay else Enum.AlphaMode.TintMask
			look.Parent.Color = Color3.fromHex(if inside and set.glass then set.glass else set[paint])
			count += 1
		end
	end
end
print(`ALOOK cars try {TRY}: {count} meshes`)
