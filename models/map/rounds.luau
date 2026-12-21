--!nocheck
-- Turns wide Disc pieces back into plain cylinders, which Roblox draws round at any size. The first hangar swap made
-- the 150-stud turntables many-sided. Run it once in Studio: `require(rounds)(workspace.SoloYard.HangarRing)`.

return function(root)
	local n = 0
	for _, d in root:GetDescendants() do
		if d:IsA("MeshPart") and d:GetAttribute("YardPiece") == "Disc" and math.max(d.Size.Y, d.Size.Z) > 40 then
			local p = Instance.new("Part")
			p.Shape = Enum.PartType.Cylinder
			for _, key in { "Name", "Color", "Material", "MaterialVariant", "Reflectance", "Transparency", "Anchored", "CanCollide", "CanQuery", "CanTouch", "CastShadow", "CollisionGroup" } do
				p[key] = d[key]
			end
			p.Size = d.Size
			p.CFrame = d.CFrame
			for key, value in d:GetAttributes() do
				if key ~= "YardPiece" then
					p:SetAttribute(key, value)
				end
			end
			for _, child in d:GetChildren() do
				child.Parent = p
			end
			p.Parent = d.Parent
			d:Destroy()
			n += 1
		end
	end
	return `{n} discs made round`
end
