--!strict
-- Builds the repeated parts of the map, such as docks, rigs and airlocks, from one original of each.
-- The originals are models in ServerStorage.MapPieces. In the map, an anchored part with the attribute `Piece` set to
-- the name of an original marks where a copy goes and which way it faces. Originals can hold markers for other ones.
local ServerStorage = game:GetService("ServerStorage")

local MapPieces = {}

-- `inside` has the originals that `root` is part of, so one that holds itself can't go on forever.
local function fill(root: Instance, inside: { string })
	for _, marker in root:GetDescendants() do
		local name = marker:GetAttribute("Piece")
		if not marker:IsA("BasePart") or typeof(name) ~= "string" then
			continue
		end
		local originals = ServerStorage:FindFirstChild("MapPieces")
		local original = originals and originals:FindFirstChild(name)
		assert(original and original:IsA("Model"), `{marker:GetFullName()} needs the map piece {name}`)
		assert(not table.find(inside, name), `The map piece {name} holds itself`)
		local copy = original:Clone()
		-- The rest of the game finds each copy by the name and the numbers of its marker.
		copy.Name = marker.Name
		for attribute, value in marker:GetAttributes() do
			if attribute ~= "Piece" then
				copy:SetAttribute(attribute, value)
			end
		end
		copy:PivotTo(marker.CFrame)
		local within = table.clone(inside)
		table.insert(within, name)
		fill(copy, within)
		copy.Parent = marker.Parent
		marker:Destroy()
	end
end

-- Call before anything reads the map. A map without markers stays as it is.
function MapPieces.place(yard: Model)
	fill(yard, {})
end

return MapPieces
