--!strict
-- Local display models. Coordinates are in studs, with +Z toward the preview camera and Y=0 at the deck.
local Cases = {}
local V, at, rotation = Vector3.new, CFrame.new, CFrame.Angles
local steel, ink, alloy, slate = "24354b", "111c2a", "b7cddd", "43566d"
local white = "efffff"
local flat = rotation(0, math.pi / 2, 0)
local diamond = rotation(0, 0, math.pi / 4)
local sides = { -1, 1 }

local function piece(group: Model, color: string, size: Vector3, pose: CFrame, shape: Enum.PartType?, lamp: boolean?)
	local p = Instance.new("Part")
	p.Name = if lamp then "Cracks" else "Armor"
	p.Anchored = true
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = false
	p.CastShadow = false
	p.Material = if lamp then Enum.Material.Neon else Enum.Material.Metal
	p.Color = Color3.fromHex(color)
	if shape then
		p.Shape = shape
	end
	p.Size = size
	p.CFrame = pose
	p.Parent = group
end

local function bar(
	group: Model,
	col: string,
	x: number,
	y: number,
	z: number,
	w: number,
	h: number,
	d: number,
	turn: CFrame?,
	light: boolean?
)
	piece(group, col, V(w, h, d), at(x, y, z) * (turn or CFrame.identity), nil, light)
end

-- Extrude a clipped plate along Z. Each corner is a right triangle, with the high edge inside.
local function plate(
	group: Model,
	col: string,
	x: number,
	y: number,
	z: number,
	w: number,
	h: number,
	d: number,
	c: number,
	light: boolean?
)
	bar(group, col, x, y, z, w - 2 * c, h, d, nil, light)
	for _, sx in sides do
		local dx = x + sx * (w - c) / 2
		bar(group, col, dx, y, z, c, h - 2 * c, d, nil, light)
		for _, sy in sides do
			local center = V(dx, y + sy * (h - c) / 2, z)
			piece(
				group,
				col,
				V(d, c, c),
				CFrame.fromMatrix(center, V(0, 0, sx * sy), V(0, sy, 0)),
				Enum.PartType.Wedge,
				light
			)
		end
	end
end

local function pin(group: Model, col: string, x: number, y: number, z: number, r: number, d: number, light: boolean?)
	piece(group, col, V(d, 2 * r, 2 * r), at(x, y, z) * flat, Enum.PartType.Cylinder, light)
end

local function axle(group: Model, col: string, x: number, y: number, z: number, r: number, d: number)
	piece(group, col, V(d, 2 * r, 2 * r), at(x, y, z), Enum.PartType.Cylinder)
end

local function runners(base: Model, x: number, d: number)
	for _, s in sides do
		plate(base, ink, s * x, 0.34, 0, 1.9, 0.68, d, 0.16)
		bar(base, slate, s * x, 0.36, d / 2, 1.35, 0.21, 0.07)
	end
end

local function rivets(group: Model, x: number, y: number, z: number)
	for _, s in sides do
		for i = 0, 1 do
			pin(group, alloy, (x - i * 0.46) * s, y, z, 0.135, 0.1)
		end
	end
end

local function hinge(base: Model, lid: Model, h: number, z: number)
	for i = -2, 2 do
		local group = if i % 2 == 0 then base else lid
		local shift = if group == base then -0.46 else 0.46
		bar(group, steel, i * 1.5, h + shift, z + 0.3, 1.05, 0.85, 0.55)
		axle(group, if group == base then slate else alloy, i * 1.5, h, z, 0.27, 1.43)
	end
end

local function vents(group: Model, x: number, y: number, d: number)
	for _, s in sides do
		bar(group, ink, s * x, y, 0, 0.12, 1.46, d)
		for _, k in sides do
			bar(group, slate, s * (x + 0.08), y + k * 0.31, 0, 0.14, 0.19, d - 0.44, rotation(0.025, 0, 0))
		end
	end
end

-- The transverse band is split at the seal. The diamond and clasp travel with the lid.
local function contraband(b: Model, l: Model)
	local teal, mint = "159d9b", "69ffda"
	runners(b, 3.5, 6.5)
	for _, s in sides do
		local g = if s == 1 then l else b
		local y = 4.08 + s * 1.77
		plate(g, teal, 0, y, 0, 11.4, 3.22, 7.34, 0.7)
		for _, endSign in sides do
			plate(g, steel, 5.16 * endSign, y, 0, 1.4, 3.29, 7.59, 0.59)
		end
		vents(g, 5.84, y, 4.5)
		rivets(g, 4.07, y + 0.69 * s, 3.7)
		-- A 0.68 stud run for each stud of rise.
		bar(g, ink, -s * 1.17, y, 3.81, 2.0, 3.8, 0.29, rotation(0, 0, 0.596))
		bar(g, steel, -s * 1.17, y, 3.966, 1.68, 3.71, 0.05, rotation(0, 0, 0.596))
	end
	bar(l, ink, -2.29, 7.55, 0, 2.32, 0.34, 7.49)
	for _, s in sides do
		for i = 0, 2 do
			bar(l, steel, 2.9 + i * 0.35, 7.49, s * 1.86, 0.16, 0.17, 1.31)
		end
	end
	bar(b, steel, 0, 4.04, 0, 11.52, 0.41, 7.37)
	bar(b, mint, 0, 4.06, 0, 11.68, 0.19, 7.54, nil, true)
	plate(l, ink, 0, 4.08, 4.12, 3.3, 2.91, 0.245, 1.09)
	plate(l, slate, 0, 4.08, 4.26, 2.98, 2.6, 0.105, 0.96)
	plate(l, ink, 0, 4.08, 4.35, 2.54, 2.18, 0.1, 0.78)
	bar(l, mint, 0, 4.08, 4.44, 0.98, 0.98, 0.1, diamond, true)
	hinge(b, l, 4.29, -4.08)
end

local function rustbox(b: Model, l: Model)
	local oxide, cream = "bc552b", "ffd18b"
	runners(b, 3.96, 6.47)
	plate(b, oxide, 0, 2.55, 0, 11.62, 4.08, 6.95, 0.56)
	bar(b, ink, 0, 4.62, 0, 11.56, 0.34, 6.93)
	bar(b, "92e7ff", 0, 4.63, 3.5, 10.96, 0.14, 0.1, nil, true)
	plate(l, cream, 0, 5.46, 0, 11.85, 1.35, 7.05, 0.43)
	plate(l, oxide, 0, 6.1, 0, 9.42, 0.42, 5.84, 0.15)
	for _, s in sides do
		bar(l, steel, s * 2.15, 6.79, 0, 0.59, 1.47, 1.12)
		axle(l, slate, s * 2.14, 7.48, 0, 0.43, 0.68)
		plate(b, steel, s * 5.22, 2.58, 3.42, 0.9, 3.66, 0.34, 0.22)
		plate(l, ink, s * 3.87, 4.46, 3.67, 1.32, 2.42, 0.42, 0.23)
		bar(l, alloy, s * 3.87, 4.58, 3.91, 0.88, 0.69, 0.16)
		pin(l, slate, s * 3.87, 5.34, 3.89, 0.18, 0.16)
	end
	axle(l, ink, 0, 7.48, 0, 0.35, 4.14)
	plate(b, steel, 0, 2.46, 3.53, 5.87, 2.35, 0.2, 0.31)
	for i = 0, 4 do
		bar(b, ink, -2.29 + i * 0.63, 2.47, 3.68, 0.34, 1.51, 0.14, rotation(0, 0, -0.21))
	end
	pin(b, ink, 1.65, 2.45, 3.69, 0.85, 0.2)
	pin(b, "92e7ff", 1.65, 2.45, 3.82, 0.57, 0.13, true)
	bar(b, slate, 1.65, 2.58, 3.91, 0.12, 0.81, 0.09, rotation(0, 0, -0.55))
	rivets(b, 5.35, 1.12, 3.64)
	vents(b, 5.81, 2.57, 4.18)
	hinge(b, l, 4.86, -3.71)
end

local function lockbox(b: Model, l: Model)
	local blue, ice = "2664ad", "bce5ff"
	runners(b, 3.04, 5.84)
	plate(b, steel, 0, 5.14, -0.91, 10.69, 9.51, 6.02, 1.9)
	plate(b, blue, 0, 5.14, -0.84, 10.94, 9.03, 4.57, 1.87)
	plate(b, ice, 0, 5.14, 2.12, 8.82, 7.64, 0.14, 1.39, true)
	plate(l, ink, 0, 5.14, 2.43, 9.66, 8.61, 0.41, 1.59)
	plate(l, blue, 0, 5.14, 2.79, 9.11, 8.03, 0.42, 1.38)
	for _, s in sides do
		axle(b, slate, s * 5.31, 5.14, -0.82, 1.67, 0.29)
		for i = -1, 1 do
			bar(b, ink, s * 5.37, 5.14 + i * 0.53, -0.82, 0.26, 0.24, 2.2)
		end
		bar(l, steel, -4.18, 5.14 + s * 1.58, 3.12, 0.62, 1.17, 0.43)
		piece(
			b,
			alloy,
			V(1.68, 0.67, 0.67),
			at(5.05, 5.14 + s * 2.18, 2.83) * rotation(0, 0, math.pi / 2),
			Enum.PartType.Cylinder
		)
		bar(l, slate, 4.34, 5.14 + s * 2.18, 2.86, 1.34, 0.77, 0.33)
		for _, t in sides do
			pin(l, alloy, 3.31 * s, 5.14 + t * 2.68, 3.05, 0.17, 0.16)
		end
	end
	pin(l, steel, 0, 5.14, 3.08, 3.56, 0.34)
	pin(l, ice, 0, 5.14, 3.32, 3.17, 0.29)
	pin(l, ink, 0, 5.14, 3.48, 2.61, 0.12)
	for i = 0, 1 do
		bar(l, ice, 0, 5.14, 3.61, 0.58, 5.8, 0.23, rotation(0, 0, i * math.pi / 2))
	end
	pin(l, blue, 0, 5.14, 3.79, 1.15, 0.26)
	pin(l, ink, 0, 5.14, 3.91, 0.78, 0.11)
	bar(l, white, 0, 5.14, 3.97, 0.82, 0.82, 0.05, diamond, true)
end

local function warden(b: Model, l: Model)
	local ivory, amber = "e7e1c9", "ffb440"
	runners(b, 4.23, 7.14)
	plate(b, ink, 0, 4, 0, 10.3, 6.96, 6.24, 0.82)
	plate(b, "ffda84", 0, 4.12, 3.14, 5.47, 5.95, 0.08, 0.4, true)
	for _, s in sides do
		local x = 4.38 * s
		plate(b, ivory, x, 5.22, 0, 3.14, 9.45, 7.71, 0.52)
		for _, y in { 1.5, 6.62, 8.42 } do
			bar(b, steel, x, y, 0, 3.23, 0.57, 7.89)
		end
		plate(b, ink, x, 8.39, 3.94, 2.72, 1.35, 0.28, 0.31)
		bar(b, amber, x, 8.39, 4.13, 2.07, 0.68, 0.2, nil, true)
		bar(b, slate, x, 4.25, 3.89, 0.91, 3.82, 0.13)
		for i = -1, 1 do
			bar(b, ink, x, 4.25 + i * 0.64, 4, 0.58, 0.28, 0.13)
		end
	end
	for i = -1, 1 do
		bar(l, steel, i * 1.76, 4.1, 3.59, 0.74, 6.38, 0.76)
		bar(l, slate, i * 1.76, 4.1, 4, 0.35, 5.84, 0.09)
		for _, y in { 1.31, 6.92 } do
			bar(l, ivory, i * 1.76, y, 3.65, 1.08, 0.59, 0.85)
		end
	end
	for _, y in { 1.18, 7.06 } do
		bar(l, steel, 0, y, 3.65, 5.49, 0.37, 0.92)
	end
	plate(l, amber, 0, 4.1, 4.14, 5.45, 1, 0.31, 0.22)
	plate(l, ink, 0, 4.1, 4.32, 1.95, 1.95, 0.23, 0.42)
	bar(l, "fff1a2", 0, 4.1, 4.46, 0.78, 0.78, 0.08, diamond, true)
	rivets(l, 2.35, 4.1, 4.31)
end

local function doomsday(b: Model, l: Model)
	local wine, heat = "802442", "ff5427"
	runners(b, 2.88, 6.62)
	axle(b, wine, 0, 5.08, 0, 3.37, 9.18)
	for _, s in sides do
		local x = 2.98 * s
		axle(b, ink, x, 5.08, 0, 4.53, 1.82)
		axle(b, heat, x, 5.08, 0, 4.88, 1.32)
		axle(b, "ffb749", x, 5.08, 0, 4.913, 0.35)
		axle(b, steel, 4.38 * s, 5.08, 0, 3.83, 0.88)
		axle(b, wine, 4.84 * s, 5.08, 0, 2.89, 0.18)
		axle(b, ink, 4.94 * s, 5.08, 0, 1.68, 0.1)
		for i = 0, 7 do
			local a = math.pi * i / 4
			axle(b, alloy, 4.969 * s, 5.08 + math.cos(a) * 2.32, math.sin(a) * 2.32, 0.16, 0.04)
		end
	end
	plate(b, steel, 0, 5.21, 3.11, 4.11, 5.11, 1.13, 0.7)
	plate(b, "fff09c", 0, 5.21, 3.71, 3.48, 4.37, 0.1, 0.5, true)
	plate(l, heat, 0, 5.21, 4.07, 3.98, 4.83, 0.45, 0.64)
	plate(l, ink, 0, 5.21, 4.37, 3.58, 4.4, 0.23, 0.53)
	plate(l, wine, 0, 5.21, 4.57, 3.19, 4.03, 0.19, 0.45)
	for _, s in sides do
		bar(l, "fff09c", s * 0.61, 5.41, 4.76, 0.32, 2.64, 0.17, rotation(0, 0, s * 0.48), true)
		axle(b, slate, s * 1.28, 2.77, 4.06, 0.25, 0.83)
	end
	bar(l, "fff09c", 0, 4.29, 4.76, 2.54, 0.32, 0.17, nil, true)
	pin(l, heat, 0, 5.13, 4.78, 0.32, 0.17)
end

local function kingpin(b: Model, l: Model)
	local gold, violet = "ffac28", "53168e"
	runners(b, 4.38, 7.42)
	plate(b, steel, 0, 2.72, -0.28, 11.52, 4.42, 7.26, 0.72)
	plate(b, violet, 0, 2.84, -0.23, 11.93, 3.51, 6.76, 0.62)
	bar(b, gold, 0, 1.1, 0, 11.41, 0.31, 7.11)
	bar(b, "d941ff", 0, 4.99, -0.22, 10.39, 0.15, 6.71, nil, true)
	plate(l, violet, 0, 5.97, -0.28, 11.46, 1.6, 7.19, 0.52)
	bar(l, gold, 0, 5.48, -0.28, 11.57, 0.33, 7.24)
	hinge(b, l, 5.12, -4.2)
	plate(b, gold, 0, 3.43, 3.64, 11.93, 4.66, 0.48, 0.59)
	plate(b, ink, 0, 3.49, 3.94, 10.99, 3.89, 0.22, 0.43)
	-- Three separate jaws leave two valleys in the silhouette.
	for i = -1, 1 do
		local x = 4.62 * i
		local top = if i == 0 then 9.95 else 8.82
		local w = if i == 0 then 4.18 else 2.72
		local h = top - 4.85
		bar(b, gold, x, 4.85 + h * 0.25, 3.67, w, h * 0.51, 0.48)
		for _, s in sides do
			local center = V(x + s * w / 4, top - h * 0.25, 3.67)
			piece(
				b,
				gold,
				V(0.48, h * 0.5, w * 0.5),
				CFrame.fromMatrix(center, V(0, 0, s), Vector3.yAxis),
				Enum.PartType.Wedge
			)
		end
		if i ~= 0 then
			bar(b, violet, x, 5.03, 4.02, 1.65, 2.94, 0.2)
			pin(b, gold, x, 2.44, 4.16, 0.36, 0.24)
		end
	end
	-- Blackened blade faces with violet cutting edges and two fangs below the eye.
	for _, s in sides do
		bar(b, ink, s * 4.62, 6.42, 4.15, 1.32, 2.44, 0.12, rotation(0, 0, -s * 0.29))
		bar(b, "e04cff", s * 4.65, 6.56, 4.25, 0.21, 2.25, 0.12, rotation(0, 0, -s * 0.29), true)
		bar(b, violet, s * 2.74, 3.25, 4.13, 1.15, 3.55, 0.14, rotation(0, 0, -s * 0.45))
		bar(b, "fa67ff", s * 2.75, 3.24, 4.23, 0.24, 3.25, 0.12, rotation(0, 0, -s * 0.45), true)
		bar(b, gold, s * 2.82, 5.16, 4.31, 3.3, 0.34, 0.15, rotation(0, 0, s * 0.34))
	end
	bar(b, ink, 0, 7.51, 3.98, 1.36, 2.71, 0.13)
	bar(b, "d53cff", 0, 7.58, 4.1, 0.32, 2.52, 0.11, nil, true)
	for i, col in { ink, "af22ff", ink, "ffcfff" } do
		local w = 5.01 - i * 0.86
		bar(b, col, 0, 4.86, 4.03 + i * 0.1, w, w, 0.116, diamond, i == 2 or i == 4)
	end
end

local builds: { [string]: (Model, Model) -> () } = {
	Rustbox = rustbox,
	Lockbox = lockbox,
	Warden = warden,
	Doomsday = doomsday,
	Contraband = contraband,
	Kingpin = kingpin,
}

-- All motions are relative to the closed position, so a skipped reveal cannot alter another copy.
function Cases.motion(id: string, t: number): CFrame
	if id == "Warden" then
		return at(0, 6.72 * t, 0)
	end
	local pivot, turn
	if id == "Lockbox" then
		pivot = at(5.05, 5.14, 2.83)
		turn = rotation(0, math.rad(105) * t, 0)
	elseif id == "Doomsday" then
		pivot = at(0, 2.77, 4.06)
		turn = rotation(math.rad(100) * t, 0, 0)
	else
		pivot = if id == "Kingpin"
			then at(0, 5.12, -4.2)
			elseif id == "Rustbox" then at(0, 4.86, -3.71)
			else at(0, 4.29, -4.08)
		turn = rotation(math.rad(if id == "Rustbox" then -72 else -70) * t, 0, 0)
	end
	return pivot * turn * pivot:Inverse()
end

function Cases.create(id: string): (Model, Model)
	local model = Instance.new("Model")
	model.Name = id
	local base = Instance.new("Model")
	base.Name = "Body"
	base.Parent = model
	local lid = Instance.new("Model")
	lid.Name = "Lid"
	lid.Parent = model
	builds[id](base, lid)
	model.WorldPivot = CFrame.identity
	lid.WorldPivot = CFrame.identity
	return model, lid
end
return Cases
