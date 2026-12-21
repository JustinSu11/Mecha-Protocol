-- D94. Build a detached copy of the 24 primitive skins. Never replace a live template here.
-- Use the returned folder in a private fixture. PartBlock reads Roller and Fan from these copies.
local wheels = {
	JunkTrack = { "DriveTread", "IdlerTread", "DriveRoller", "IdlerRoller" },
	SalvageTrack = { "DriveTread", "IdlerTread", "DriveRoller", "IdlerRoller", "Bogie" },
	StreetTrack = { "EndRoll", "LoadWheel" },
	RiotTrack = { "Drum" },
	MilitaryTrack = { "RoadTire", "Sprocket" },
	SiegeTrack = { "EndRunner", "LowerWheel" },
	WarlordTrack = { "Chain", "Transfer" },
	ColossusTrack = { "Tread", "Roller" },
	CataclysmTrack = { "Guide" },
	ExtinctionTrack = { "Return" },
	ForbiddenTrack = { "Crawler" },
	GodTrack = { "Tread", "Reliquary" },
}
-- Off-axis blades and their painted edges turn together. Siege has two independent intakes.
local blades = {
	JunkHoverPad = { "Vane%d" },
	SalvageHoverPad = { "Vane%d" },
	StreetHoverPad = { "Impeller" },
	MilitaryHoverPad = { "Rotor" },
	SiegeHoverPad = { "Vane" },
	WarlordHoverPad = { "Vane", "Streak" },
	ColossusHoverPad = { "Vane" },
}
-- The enclosed pads have fixed grille work. Fit paired blades inside the lower nozzle.
local vents = {
	RiotHoverPad = "InnerVent",
	CataclysmHoverPad = "Guide",
	ExtinctionHoverPad = "Bell",
	ForbiddenHoverPad = "Eye",
	GodHoverPad = "Heart",
}

local function detail(model, base, name, size, at)
	local root = model.PrimaryPart
	local p = Instance.new("Part")
	p.Name = name
	p.Size = size
	p.Material = Enum.Material.Metal
	p.Anchored = false
	p.Massless = true
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = false
	p.CastShadow = false
	local channel = if base.Parent.Name == "Accent" then model.Hardware else model.Accent
	p.Color = assert(channel:FindFirstChildWhichIsA("BasePart")).Color
	p.CFrame = root.CFrame * at
	p.Parent = channel
	local w = Instance.new("Weld")
	w.Part0 = root
	w.Part1 = p
	w.C0 = at
	w.Parent = p
	return p
end

local function markWheel(model, p)
	local root = model.PrimaryPart
	local cf = root.CFrame:ToObjectSpace(p.CFrame)
	assert(p:IsA("Part") and p.Shape == Enum.PartType.Cylinder and math.abs(cf.RightVector.X) > 0.999)
	local diameter = p.Size.Y
	assert(math.abs(p.Size.Z - diameter) < 0.01)
	local width = p.Size.X
	local cap = p
	for _, other in model:GetDescendants() do
		if other:IsA("Part") and other.Shape == Enum.PartType.Cylinder then
			local pos = root.CFrame:PointToObjectSpace(other.Position)
			if (pos - cf.Position).Magnitude < 0.8 and other.Size.X > width then
				width = other.Size.X
				cap = other
			end
		end
	end
	-- Walk uses the longest dimension as rolling diameter. Scale only the visible index stripe.
	local roll = diameter
	local stripe = detail(
		model,
		cap,
		"AxleIndex",
		Vector3.new(roll, roll, 0.35),
		CFrame.new(cf.Position) * CFrame.Angles(0.42, 0, 0)
	)
	local mesh = Instance.new("BlockMesh")
	mesh.Scale = Vector3.new((width + 0.14) / roll, math.min(diameter * 0.65, cap.Size.Y * 0.85) / roll, 1)
	mesh.Parent = stripe
	stripe:SetAttribute("Roller", true)
	p:SetAttribute("Roller", true)
	p:SetAttribute("RollerDiameter", diameter)
end

local function centerBlade(model, p)
	local root = model.PrimaryPart
	local at = root.CFrame:ToObjectSpace(p.CFrame)
	local x = if model.Name == "SiegeHoverPad" then math.sign(at.X) * 5.12 else 0
	local center = CFrame.new(x, at.Y, 0) * at.Rotation
	local w = p:FindFirstChildOfClass("Weld")
	assert(w and w.Part0 == root and w.Part1 == p and not p:FindFirstChildWhichIsA("DataModelMesh"))
	local mesh = Instance.new("BlockMesh")
	mesh.Offset = center:PointToObjectSpace(at.Position)
	mesh.Parent = p
	w.C0 = center
	w.C1 = CFrame.identity
	p.CFrame = root.CFrame * center
	p:SetAttribute("Fan", true)
end

local function build(source)
	local folder = Instance.new("Folder")
	folder.Name = "MovingUndercarriages"
	for _, map in { wheels, blades, vents } do
		for id, names in map do
			local m = assert(source:FindFirstChild(id), id):Clone()
			local count = 0
			for _, p in m:GetDescendants() do
				if not p:IsA("BasePart") then
					continue
				end
				assert(not p:GetAttribute("Roller") and not p:GetAttribute("Fan"), "Already marked: " .. id)
				if map == wheels and table.find(names, p.Name) then
					markWheel(m, p)
					count += 1
				elseif map == blades then
					for _, pattern in names do
						if p.Name:match("^" .. pattern .. "$") then
							centerBlade(m, p)
							count += 1
							break
						end
					end
				elseif map == vents and p.Name == names then
					local at = m.PrimaryPart.CFrame:PointToObjectSpace(p.Position)
					for i = 0, 1 do
						local pose = CFrame.new(at.X, math.min(at.Y - p.Size.X / 2, -4) - 0.025 - i * 0.012, at.Z)
							* CFrame.Angles(0, math.pi * i / 2 + 0.2, 0)
						local fan = detail(
							m,
							p,
							"ExhaustBlade",
							Vector3.new(p.Size.Y * 0.88, if id == "ForbiddenHoverPad" then 0.46 else 0.12, 0.8),
							pose
						)
						fan:SetAttribute("Fan", true)
					end
					count += 1
				end
			end
			assert(count > 0, id)
			m.Parent = folder
		end
	end
	return folder
end
return build
