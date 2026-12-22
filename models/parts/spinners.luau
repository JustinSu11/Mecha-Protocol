-- D94. Build a detached copy of the 24 primitive skins. Never replace a live template here.
-- `build(models, belts)`: `belts` is the model models/looks/TrackBelts.py makes, for the belts that run around the tracks.
-- A model that already has marks, such as the remade ColossusTrack, keeps its own and only gets its belt. One that has all of
-- it is left out.
-- Use the returned folder in a private fixture. PartBlock reads Roller, Fan and Belt from these copies.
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
-- These pads have fan blades only on top, and the block above hides those. The disc underneath gets blades as well, because Danny's
-- agent saw a solid disc from below (D94).
local undersides = {
	JunkHoverPad = "Blower",
	SalvageHoverPad = "Blower",
	StreetHoverPad = "Well",
	MilitaryHoverPad = "Exhaust",
	SiegeHoverPad = "Exhaust",
}

-- Where the belt goes: around two wheels `y` up and `z` from the middle, `r` from there to the outside of the still belt. The
-- moving links lie half a stud higher, `wide` studs across, and `over` studs where they run under the armor on top. They get the
-- channel, color and material of the piece called `like`. The still links in `gone` make way for them.
local belts = {
	JunkTrack = { y = 0, z = 14.5, r = 9.5, wide = 13.4, over = 12.4, like = "IdlerShoe1", gone = { "%a+Shoe%d" } },
	SalvageTrack = { y = 0, z = 14.5, r = 9.5, wide = 13.4, over = 12.4, like = "IdlerShoe1", gone = { "%a+Shoe%d" } },
	StreetTrack = { y = 0, z = 14, r = 10, wide = 13.9, over = 12.6, like = "Skirt", gone = { "Shoe" } },
	RiotTrack = { y = -1, z = 15, r = 9, wide = 14, over = 12.6, like = "SteppedHub", gone = {} },
	SiegeTrack = { y = -0.69, z = 15.47, r = 8.8, wide = 13.9, over = 12.4, like = "Plate", gone = { "Plate" } },
	WarlordTrack = {
		y = 0,
		z = 14.38,
		r = 9.6,
		wide = 12.6,
		over = 11.4,
		like = "Shoe",
		gone = { "Tread", "Shoe", "TreadShoe" },
	},
	CataclysmTrack = {
		y = 0,
		z = 14.39,
		r = 9.7,
		wide = 12.6,
		over = 11.6,
		like = "Grouser",
		gone = { "Grouser", "Ripper" },
	},
	ExtinctionTrack = {
		y = -1.83,
		z = 16,
		r = 8,
		wide = 13.6,
		over = 10.6,
		like = "FusedTread",
		gone = { "FusedTread" },
	},
	ForbiddenTrack = { y = 0, z = 14.29, r = 9.7, wide = 12.4, over = 11.4, like = "Shoe", gone = { "Shoe", "Cleat" } },
	GodTrack = { y = -0.26, z = 14.26, r = 9.74, wide = 12, over = 10.8, like = "Shoe", gone = { "Shoe" } },
}
-- Two tracks have a belt of their own shape. The wheels are { how far to the front, height, radius }, as in TrackBelts.py.
local shaped = {
	MilitaryTrack = {
		like = "UpperRun",
		gone = {},
		wheels = { { -18.3, 2.6, 6.3 }, { 18.3, 2.6, 6.3 }, { 14.8, -7.9, 2.6 }, { -14.8, -7.9, 2.6 } },
		pitch = 3.8,
	},
	ColossusTrack = {
		like = "Body_Hardware",
		gone = {},
		wheels = { { -17, -4.6, 4 }, { 5.6, -5, 3.6 } },
		pitch = 2.5,
	},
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

-- Five blades at an angle around a small hub, `drop` studs under the disc `p`.
local function addExhaust(model, p, drop)
	local at = model.PrimaryPart.CFrame:PointToObjectSpace(p.CFrame.Position)
	local bottom = math.min(at.Y - p.Size.X / 2, -4)
	local reach = p.Size.Y / 2 * 0.94
	-- Wide blades lie flatter, so they don't hang down far.
	local tilt = math.min(0.3, 1.5 / reach)
	for i = 1, 5 do
		local pose = CFrame.new(at.X, bottom - drop, at.Z)
			* CFrame.Angles(0, math.pi * 2 * i / 5, 0)
			* CFrame.Angles(tilt, 0, 0)
		local fan = detail(model, p, "ExhaustBlade", Vector3.new(reach * 0.84, 0.12, reach * 0.5), pose)
		local mesh = Instance.new("BlockMesh")
		mesh.Offset = Vector3.new(reach * 0.58, 0, 0)
		mesh.Parent = fan
		fan:SetAttribute("Fan", true)
	end
	local hub = CFrame.new(at.X, bottom - drop - 0.1, at.Z) * CFrame.Angles(0, 0, math.pi / 2)
	detail(model, p, "ExhaustHub", Vector3.new(0.7, reach * 0.45, reach * 0.45), hub, Enum.PartType.Cylinder)
end

local function has(model, ...)
	for _, item in model:GetDescendants() do
		for _, mark in { ... } do
			if item:GetAttribute(mark) then
				return true
			end
		end
	end
	return false
end

-- The same sum as `sections` in models/kit/track.py: the straight runs and the bends of a belt around `wheels`, in order.
local function sections(wheels)
	local lines, found = {}, {}
	for i, a in wheels do
		local b = wheels[i % #wheels + 1]
		local far = math.sqrt((b[1] - a[1]) ^ 2 + (b[2] - a[2]) ^ 2)
		local out = math.atan2(b[2] - a[2], b[1] - a[1]) + math.acos((a[3] - b[3]) / far)
		lines[i] = { out = out, long = math.sqrt(far ^ 2 - (a[3] - b[3]) ^ 2) }
	end
	for i, a in wheels do
		local b, line, after = wheels[i % #wheels + 1], lines[i], lines[i % #wheels + 1]
		local tilt = CFrame.Angles(line.out - math.pi / 2, 0, 0)
		local start = CFrame.new(0, a[2] + math.sin(line.out) * a[3], -a[1] - math.cos(line.out) * a[3])
		table.insert(found, { at = start * tilt, slide = line.long, turn = 0, r = 1 })
		local around = (line.out - after.out) % (2 * math.pi)
		table.insert(found, { at = CFrame.new(0, b[2], -b[1]) * tilt, slide = 0, turn = around, r = b[3] })
	end
	return found
end

-- Puts a moving belt on a track. Each piece is a row of links. Walk moves it on by up to one link and back, so `BeltSlide` studs or
-- `BeltTurn` radians are one link, and `BeltPitch` is the ground the belt covers meanwhile.
local function addBelt(model, templates)
	local own, plain = shaped[model.Name], belts[model.Name]
	local spec = own or plain
	local root, like = model.PrimaryPart, nil
	for _, item in model:GetDescendants() do
		if item.Name == spec.like and item:IsA("BasePart") then
			like = item
			break
		end
	end
	assert(like, model.Name)
	local channel, color, material = like.Parent, like.Color, like.Material
	for _, item in model:GetDescendants() do
		for _, name in spec.gone do
			if item:IsA("BasePart") and item.Name:match("^" .. name .. "$") then
				item:Destroy()
				break
			end
		end
	end
	local wheels = if own
		then own.wheels
		else { { -plain.z, plain.y, plain.r + 0.5 }, { plain.z, plain.y, plain.r + 0.5 } }
	local list = sections(wheels)
	-- The run on the ground, which goes back, sets the speed.
	local pitch
	for index, section in list do
		local isRun = section.slide > 0
		local name, count
		local stretch = Vector3.one
		if own then
			name = model.Name:gsub("Track$", "") .. index
			count = math.max(1, math.round((section.slide + section.turn * section.r) / own.pitch))
		else
			name, count = if isRun then "Run7" else "Bend7", 7
			if isRun and section.slide > 31 then
				name, count = "Run9", 9
			end
			-- The first run is the one on top.
			local across = (if index == 1 then plain.over else plain.wide) / 13
			stretch = if isRun
				then Vector3.new(across, 1, section.slide / count / 4.1)
				else Vector3.new(across, section.r / 10, section.r / 10)
		end
		local p = assert(templates:FindFirstChild(name), name):Clone()
		local pivot = CFrame.new(p.PivotOffset.Position * stretch)
		p.Name = "Belt"
		p.Size *= stretch
		p.PivotOffset = pivot
		p.Color, p.Material = color, material
		p.Anchored, p.Massless = false, true
		p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = false, false, false, false
		p:SetAttribute("Belt", true)
		p:SetAttribute("BeltSlide", section.slide / count)
		p:SetAttribute("BeltTurn", section.turn / count)
		-- The lowest run is the one that lies on the ground.
		if isRun and section.at.UpVector.Y < -0.99 then
			pitch = section.slide / count
		end
		local at = section.at * pivot:Inverse()
		p.CFrame = root.CFrame * at
		p.Parent = channel
		local w = Instance.new("Weld")
		w.Part0 = root
		w.Part1 = p
		w.C0 = at
		w.Parent = p
	end
	assert(pitch, model.Name)
	for _, item in channel:GetChildren() do
		if item:GetAttribute("Belt") then
			item:SetAttribute("BeltPitch", pitch)
		end
	end
end

local function build(source, templates)
	local folder = Instance.new("Folder")
	folder.Name = "MovingUndercarriages"
	for _, map in { wheels, blades, vents } do
		for id, names in map do
			local original = assert(source:FindFirstChild(id), id)
			if has(original, "Belt", "Fan") or map ~= wheels and has(original, "Roller") then
				continue
			end
			local m = original:Clone()
			if map == wheels then
				-- A track that brought its own marks only lacks the belt.
				local isDone = has(original, "Roller")
				addBelt(m, templates)
				if isDone then
					m.Parent = folder
					continue
				end
			end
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
					addExhaust(m, p, 0.1)
					count += 1
				end
			end
			for _, p in m:GetDescendants() do
				if map == blades and p:IsA("BasePart") and p.Name == undersides[id] then
					addExhaust(m, p, 0.4)
				end
			end
			assert(count > 0, id)
			m.Parent = folder
		end
	end
	return folder
end
return build
