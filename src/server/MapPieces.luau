--!strict
-- Builds the repeated parts of the map, such as docks, rigs and airlocks, from one original of each.
-- The originals are models in ServerStorage.MapPieces. In the map, an anchored part with the attribute `Piece` set to
-- the name of an original marks where a copy goes and which way it faces. Originals can hold markers for other ones.
local ServerStorage = game:GetService("ServerStorage")
local SignText = require(script.Parent.SignText)

local MapPieces = {}

-- Gives a copy its own numbers and colors. In an original, a TextLabel with the attribute `NumberFrom` and a part with
-- `ColorFrom` name the attribute of the copy that has the number or the color.
local function finish(copy: Model)
	for _, item in copy:GetDescendants() do
		local numberFrom, colorFrom = item:GetAttribute("NumberFrom"), item:GetAttribute("ColorFrom")
		if item:IsA("TextLabel") and typeof(numberFrom) == "string" then
			local number = SignText.number(copy:GetAttribute(numberFrom))
			if number then
				item.Text = SignText.add(item.Text, number)
				-- A piece around this one must not add it again.
				item:SetAttribute("NumberFrom", nil)
			end
		elseif item:IsA("BasePart") and typeof(colorFrom) == "string" then
			local color = copy:GetAttribute(colorFrom)
			if typeof(color) == "Color3" then
				item.Color = color
				item:SetAttribute("ColorFrom", nil)
			end
		end
	end
end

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
		finish(copy)
		copy.Parent = marker.Parent
		marker:Destroy()
	end
end

-- Call before anything reads the map. A map without markers stays as it is.
function MapPieces.place(yard: Model)
	fill(yard, {})
end

return MapPieces
