-- D94. Build a detached copy of the 24 primitive skins. Never replace a live template here.
-- A model that already has marks, such as the remade ColossusTrack, is left out, so it keeps its own.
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

-- The piece in one of the model's paint channels whose brightness differs most from `base`.
local function contrast(model, base)
	local function light(color)
		return 0.3 * color.R + 0.59 * color.G + 0.11 * color.B
	end
	local best, most = nil, -1
	for _, channel in { "Hardware", "Accent", "Secondary", "Primary" } do
		for _, item in model[channel]:GetChildren() do
			local far = if item:IsA("BasePart") and item.Material ~= Enum.Material.Neon
				then math.abs(light(item.Color) - light(base.Color))
				else -1
			-- Nearly the same counts as the same, so the order above decides.
			if far > most + 0.05 then
				best, most = item, far
			end
		end
	end
	return assert(best, model.Name)
end

-- Adds a piece in a color that stands out against `base`.
local function detail(model, base, name, size, at, shape)
	local root = model.PrimaryPart
	local p = Instance.new("Part")
	p.Name = name
	p.Shape = shape or Enum.PartType.Block
	p.Size = size
	p.Material = Enum.Material.Metal
	p.Anchored = false
	p.Massless = true
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = false
	p.CastShadow = false
	local like = contrast(model, base)
	p.Color = like.Color
	p.CFrame = root.CFrame * at
	p.Parent = like.Parent
	local w = Instance.new("Weld")
	w.Part0 = root
	w.Part1 = p
	w.C0 = at
	w.Parent = p
	return p
end

-- A plain round wheel looks still while it turns, so it gets four spokes. They lie on the disc that shows the widest ring
-- around a hub, and the hub covers their middle. A plate on the hub, such as a square one, turns along.
local function markWheel(model, p)
	local root = model.PrimaryPart
	local cf = root.CFrame:ToObjectSpace(p.CFrame)
	assert(p:IsA("Part") and p.Shape == Enum.PartType.Cylinder and math.abs(cf.RightVector.X) > 0.999)
	local diameter = p.Size.Y
	assert(math.abs(p.Size.Z - diameter) < 0.01)
	p:SetAttribute("Roller", true)
	p:SetAttribute("RollerDiameter", diameter)
	local discs = {}
	for _, other in model:GetDescendants() do
		if other:IsA("Part") and other.Shape == Enum.PartType.Cylinder then
			local at = root.CFrame:PointToObjectSpace(other.CFrame.Position)
			if (at - cf.Position).Magnitude < 0.8 then
				table.insert(discs, other)
			end
		elseif other:IsA("BasePart") and other ~= root then
			local at = root.CFrame:PointToObjectSpace(other.CFrame.Position)
			local isPlate = math.max(other.Size.Y, other.Size.Z) < diameter * 0.85 and other.Size.X > p.Size.X
			if isPlate and (at - cf.Position).Magnitude < 0.1 then
				other:SetAttribute("Roller", true)
				other:SetAttribute("RollerDiameter", diameter)
			end
		end
	end
	-- From the outermost disc to the innermost one.
	table.sort(discs, function(a, b)
		return a.Size.X > b.Size.X
	end)
	local covered, ring, best, front = 0, 0, discs[1], nil
	for index, disc in discs do
		local isHub = covered == 0 and #discs > 1
		if not isHub and disc.Size.Y - covered > ring and disc.Material ~= Enum.Material.Neon then
			ring, best, front = disc.Size.Y - covered, disc, discs[index - 1]
		end
		covered = math.max(covered, disc.Size.Y)
	end
	local width = if front then (best.Size.X + front.Size.X) / 2 else best.Size.X + 0.14
	for turn = 0, 1 do
		local spoke = detail(
			model,
			best,
			"Spoke",
			Vector3.new(width, best.Size.Y * 0.9, best.Size.Y * 0.13),
			CFrame.new(cf.Position) * CFrame.Angles(0.42 + turn * math.pi / 2, 0, 0)
		)
		spoke:SetAttribute("Roller", true)
		spoke:SetAttribute("RollerDiameter", diameter)
	end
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

local function isMarked(model)
	for _, item in model:GetDescendants() do
		if item:GetAttribute("Roller") or item:GetAttribute("Fan") then
			return true
		end
	end
	return false
end

local function build(source)
	local folder = Instance.new("Folder")
	folder.Name = "MovingUndercarriages"
	for _, map in { wheels, blades, vents } do
		for id, names in map do
			local original = assert(source:FindFirstChild(id), id)
			if isMarked(original) then
				continue
			end
			local m = original:Clone()
			local count = 0
			for _, p in m:GetDescendants() do
				if not p:IsA("BasePart") then
					continue
				end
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
					local at = m.PrimaryPart.CFrame:PointToObjectSpace(p.CFrame.Position)
					-- Five blades at an angle around a small hub.
					local bottom = math.min(at.Y - p.Size.X / 2, -4)
					local reach = p.Size.Y / 2 * 0.94
					for i = 1, 5 do
						local pose = CFrame.new(at.X, bottom - 0.1, at.Z)
							* CFrame.Angles(0, math.pi * 2 * i / 5, 0)
							* CFrame.Angles(0.3, 0, 0)
						local fan = detail(m, p, "ExhaustBlade", Vector3.new(reach * 0.84, 0.12, reach * 0.5), pose)
						local mesh = Instance.new("BlockMesh")
						mesh.Offset = Vector3.new(reach * 0.58, 0, 0)
						mesh.Parent = fan
						fan:SetAttribute("Fan", true)
					end
					local hub = CFrame.new(at.X, bottom - 0.2, at.Z) * CFrame.Angles(0, 0, math.pi / 2)
					detail(
						m,
						p,
						"ExhaustHub",
						Vector3.new(0.7, reach * 0.45, reach * 0.45),
						hub,
						Enum.PartType.Cylinder
					)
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
