--!nocheck
-- Darkens the test track behind the dock gates (SoloYard.Practice). It is open to the sky, so after the hangar's
-- grimdark palette its floor still read pale grey from every dock. Floors become dark asphalt with oil stains of
-- color, walls stay as the palette left them. Claude's choice, for Danny's agent to judge (D124).
-- Run it once in Studio: `require(track)(workspace.SoloYard.Practice)`.

local FLOOR = { Color3.fromRGB(38, 37, 35), Color3.fromRGB(44, 42, 39), Color3.fromRGB(33, 33, 32) }

return function(root)
	local n = 0
	for _, d in root:GetDescendants() do
		if d:IsA("BasePart") and d.Material ~= Enum.Material.Neon and d.Transparency < 1 then
			local s = d.Size
			local flat = d.CFrame.UpVector.Y > 0.95 and s.Y < math.min(s.X, s.Z) * 0.2
			local h, sat, v = d.Color:ToHSV()
			if flat and math.min(s.X, s.Z) > 20 and v > 0.3 then
				local k = math.floor(d.Position.X * 3 + d.Position.Z * 7) % #FLOOR + 1
				d.Color = FLOOR[k]
				d.Material = Enum.Material.Asphalt
				n += 1
			end
		end
	end
	return `{n} floor parts darkened`
end
