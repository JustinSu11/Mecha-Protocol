--!strict
-- What the dance car of the Getaway looks like, around the middle of the hangar floor under it, with -z forward. The
-- server makes it drive, and the shop shows it. Until its model is in the place, it is built from plain parts at its
-- final size. See "The Getaway" in docs/DESIGN.md. src/client/PartyShow.luau finds the lights by their names.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Getaway = require("./Getaway")

local DanceCarBody = {}

local RED, STEEL, DARK = Color3.fromHex("#8f2a22"), Color3.fromHex("#565c63"), Color3.fromHex("#1d2024")
local OCHRE, LAMP = Color3.fromHex("#b77b30"), Color3.fromHex("#ffb35a")
local WHEEL, WHEEL_WIDE = 13, 6
local TILES = 6
-- The lights over the floor: how high they hang, and where.
local TRUSS = Getaway.DECK + 35
local SPOTS = {
	{ color = Color3.fromHex("#ff3d2e"), at = Vector3.new(-16, TRUSS, -32) },
	{ color = Color3.fromHex("#2ec7ff"), at = Vector3.new(16, TRUSS, -32) },
	{ color = Color3.fromHex("#ffb02e"), at = Vector3.new(-14, TRUSS, 6) },
	{ color = Color3.fromHex("#b04dff"), at = Vector3.new(14, TRUSS, 6) },
}

local function plain(car: Model, name: string, size: Vector3, at: CFrame, color: Color3, material: Enum.Material?): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.CFrame = at
	part.Color = color
	part.Material = material or Enum.Material.Metal
	part.Parent = car
	return part
end

local function sign(part: BasePart, face: Enum.NormalId, text: string)
	local gui = Instance.new("SurfaceGui")
	gui.Name = "Sign"
	gui.Face = face
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 24
	gui.LightInfluence = 0.4
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.FontFace = Font.fromName("Oswald", Enum.FontWeight.Bold)
	label.TextColor3 = Color3.fromHex("#f0e6d0")
	label.TextScaled = true
	label.Text = text
	label.Parent = gui
	gui.Parent = part
end

-- The name on both sides. The model of the car has empty plates for it, so there only the words show.
local function names(car: Model, clear: number)
	-- The plates of the model are a bit farther in than the sides of the plain car.
	local out = Getaway.WIDE / 2 + (if clear == 1 then -0.15 else 0.9)
	for _, side in { -1, 1 } do
		local at = CFrame.new(side * out, Getaway.DECK - 4, 0)
		local name = plain(car, "Name", Vector3.new(0.4, 6, 34), at, DARK)
		name.Transparency = clear
		sign(name, if side > 0 then Enum.NormalId.Right else Enum.NormalId.Left, string.upper(Getaway.NAME))
	end
end

-- The plain car, around the middle of the hangar floor under it.
local function block(car: Model)
	local deck, wide, long = Getaway.DECK, Getaway.WIDE, Getaway.LONG
	names(car, 0)
	plain(car, "Deck", Vector3.new(wide, 2, long), CFrame.new(0, deck - 2.5, 0), STEEL)
	for _, side in { -1, 1 } do
		plain(car, "Skirt", Vector3.new(1.4, 8, long), CFrame.new(side * wide / 2, deck - 4, 0), RED)
		plain(car, "Rail", Vector3.new(0.6, 0.6, long), CFrame.new(side * (wide / 2 - 1), deck + 4, 0), OCHRE)
		for _, along in { -33, -20, 20, 33 } do
			local at = CFrame.new(side * (wide / 2 - 4), WHEEL / 2, along)
			local wheel = plain(car, "Wheel", Vector3.new(WHEEL_WIDE, WHEEL, WHEEL), at, DARK)
			wheel.Shape = Enum.PartType.Cylinder
		end
		for lamp = -3, 3 do
			local at = CFrame.new(side * (wide / 2 + 0.8), deck + 0.6, lamp * 13)
			plain(car, "Lamp", Vector3.new(0.5, 1, 3.4), at, LAMP, Enum.Material.Neon)
		end
		for _, along in { -38, 40 } do
			local at = CFrame.new(side * 20, (deck + TRUSS) / 2, along)
			plain(car, "Truss", Vector3.new(1.6, TRUSS - deck, 1.6), at, DARK)
		end
		plain(car, "Truss", Vector3.new(1.6, 1.6, 78), CFrame.new(side * 20, TRUSS, 1), DARK)
		plain(car, "Speaker", Vector3.new(8, 22, 6), CFrame.new(side * 14, deck + 15, 34), DARK)
	end
	for _, along in { -38, 6, 40 } do
		plain(car, "Truss", Vector3.new(40, 1.6, 1.6), CFrame.new(0, TRUSS, along), DARK)
	end
	plain(car, "Stage", Vector3.new(36, 4.9, 22), CFrame.new(0, deck + 0.95, 30), RED)
	plain(car, "Desk", Vector3.new(16, 4, 4), CFrame.new(0, deck + 5.4, 22), DARK)
	plain(car, "DeskLight", Vector3.new(14, 0.4, 3), CFrame.new(0, deck + 7.6, 22), SPOTS[2].color, Enum.Material.Neon)
end

-- The floor that lights up under the dancers, level with the deck around it, and the lights above it. The model of the car has neither.
local function lights(car: Model, holderPart: BasePart)
	local size = Vector3.new(32 / TILES, 1.4, 36 / TILES)
	for column = 1, TILES do
		for row = 1, TILES do
			local x, z = (column - (TILES + 1) / 2) * size.X, (row - (TILES + 1) / 2) * size.Z - 9
			local at = CFrame.new(x, Getaway.DECK - 0.7, z)
			local tile = plain(car, "Tile", size - Vector3.new(0.2, 0, 0.2), at, DARK, Enum.Material.Neon)
			tile:SetAttribute("Number", (column - 1) * TILES + row)
		end
	end
	for number, spot in SPOTS do
		local holder = Instance.new("Attachment")
		holder.Name = "Spot"
		holder.CFrame = CFrame.lookAt(spot.at, Vector3.new(0, Getaway.DECK, -9))
		holder:SetAttribute("Number", number)
		holder:SetAttribute("Color", spot.color)
		holder.Parent = holderPart
	end
end

-- `root` is the hidden part that carries the car. It stays where it is, at the middle.
function DanceCarBody.build(root: BasePart): Model
	local car = Instance.new("Model")
	car.Name = "DanceCar"
	root.CFrame = CFrame.identity
	root.Parent = car
	car.PrimaryPart = root
	local looks = ReplicatedStorage:FindFirstChild("LookModels")
	local made = looks and looks:FindFirstChild("DanceCar")
	if made then
		for _, piece in made:GetChildren() do
			if piece:IsA("BasePart") then
				-- Each mesh is held by the middle of the floor under the car.
				local part = piece:Clone()
				part:PivotTo(CFrame.identity)
				part.Parent = car
			end
		end
		names(car, 1)
	else
		block(car)
	end
	lights(car, root)
	return car
end

return DanceCarBody
