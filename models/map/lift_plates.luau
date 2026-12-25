--!strict
-- Dresses the floor and the lid of every lift in the arena with the picture of lift_plate.py, and writes the lift's number into the
-- ring on it. A bare plate was the brightest thing on the map. Run it in Studio once the lifts have their size:
-- require(lift_plates)(workspace.SoloYard, <the ID of LiftPlate>).

-- The steel that shows at the sides, where the picture doesn't reach.
local STEEL = Color3.fromRGB(66, 72, 80)
-- How wide the number's square is, as a share of the plate, and from how far away it can be read, in studs.
local SHARE, FAR = 0.3, 1500

return function(yard: Instance, picture: number): number
	local points = yard:FindFirstChild("SpawnPoints")
	assert(points, "The yard has no SpawnPoints")
	local lifts = points:GetChildren()
	table.sort(lifts, function(a, b)
		return a.Name < b.Name
	end)
	for index, lift in lifts do
		for _, name in { "Platform", "Hatch" } do
			local plate = lift:FindFirstChild(name)
			assert(plate and plate:IsA("BasePart"), `{lift.Name} has no {name}`)
			assert(plate.CFrame.UpVector.Y > 0.999, `{lift.Name}.{name} doesn't lie flat`)
			for _, old in plate:GetChildren() do
				if old:IsA("Decal") or old:IsA("SurfaceGui") then
					old:Destroy()
				end
			end
			plate.Material = Enum.Material.Metal
			plate.Color = STEEL
			local top = Instance.new("Decal")
			top.Name = "LiftPlate"
			top.Texture = `rbxassetid://{picture}`
			top.Face = Enum.NormalId.Top
			top.Parent = plate

			local sign = Instance.new("SurfaceGui")
			sign.Name = "LiftNumber"
			sign.Face = Enum.NormalId.Top
			sign.CanvasSize = Vector2.new(400, 400)
			sign.MaxDistance = FAR
			-- It takes the light of the arena, like the paint around it.
			sign.LightInfluence = 1
			local number = Instance.new("TextLabel")
			number.AnchorPoint = Vector2.new(0.5, 0.5)
			number.Position = UDim2.fromScale(0.5, 0.5)
			number.Size = UDim2.fromScale(SHARE, SHARE)
			number.BackgroundTransparency = 1
			number.Font = Enum.Font.Oswald
			number.Text = string.format("%02d", index)
			number.TextColor3 = Color3.fromRGB(168, 122, 34)
			number.TextScaled = true
			number.TextTransparency = 0.15
			number.Parent = sign
			sign.Parent = plate
		end
	end
	return #lifts
end
