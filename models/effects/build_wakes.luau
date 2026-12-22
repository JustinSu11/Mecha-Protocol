-- Build the eighteen D194 Wake attachments with Lune. Run from the repo root.
local rb = require("@lune/roblox")
local fs = require("@lune/fs")
local V, C, K = rb.Vector3.new, rb.Color3.fromRGB, rb.NumberSequenceKeypoint.new
local white, gold, fire, blue, pink =
	C(255, 252, 228), C(255, 183, 57), C(255, 74, 18), C(131, 231, 255), C(255, 80, 162)
local function make(class, name, parent)
	local instance = rb.Instance.new(class)
	instance.Name = name
	instance.Parent = parent
	return instance
end
local root = make("Folder", "Parts", nil)
local function attachment(parent, name, position)
	local a = make("Attachment", name, parent)
	a.CFrame = rb.CFrame.new(position)
	return a
end
local function wake(id)
	local w = attachment(make("Folder", id, root), "Wake", V(0, 0, 0))
	w:SetAttribute("Motion", "Cycle")
	return w
end
-- Looking at the front of the part, positive x is to the viewer's right.
local function front(x, y, depth)
	return V(-x, y, -depth)
end
local function stroke(w, name, a, b, width, color, pulse, phase)
	local beam = make("Beam", name, w)
	beam.Attachment0 = attachment(w, name .. "A", a)
	beam.Attachment1 = attachment(w, name .. "B", b)
	beam.Enabled = false
	beam.FaceCamera = true
	beam.LightInfluence = 0
	beam.LightEmission = 0.84
	beam.Segments = 6
	beam.Color = rb.ColorSequence.new(white, color)
	beam.Transparency = rb.NumberSequence.new({ K(0, 0.72), K(0.22, 0.08), K(0.66, 0.22), K(1, 1) })
	beam.Width0 = width
	beam.Width1 = width * 0.45
	beam:SetAttribute("Pulse", pulse)
	beam:SetAttribute("Phase", phase)
	return beam
end
-- The two eyes flare together. Narrow white cores sit over wider amber glows.
local aegis = wake("GodPlate")
for _, side in { -1, 1 } do
	local c = front(1.3 * side, 0.4, 1.9)
	local delta = V(0.9 * side, 0, 0)
	stroke(aegis, if side < 0 then "Ribbon" else "Halo", c + delta * 0.38, c - delta, 0.44, gold, 2, 0)
	stroke(aegis, "Gaze", c + delta * 0.25, c - delta * 1.6, 0.13, white, 2, 0.36)
end
-- A hot bead breaks out of the eclipse. The light chases around the fixed rim.
local eclipse = wake("ForbiddenPlate")
for i = 0, 7 do
	local angle = 0.9 + i * math.pi / 4
	local function rim(t)
		return front(4.93 * math.cos(t), 4.93 * math.sin(t), 1.19)
	end
	local b = stroke(
		eclipse,
		if i == 0 then "Ribbon" elseif i == 1 then "Halo" else "Corona",
		rim(angle),
		rim(angle + 0.81),
		if i == 0 then 0.87 else 0.43,
		gold,
		1,
		-i * math.pi / 4
	)
	b.Color = rb.ColorSequence.new(gold, fire)
	-- Round each section to the same radius as the luminous insert.
	local handle = 4 / 3 * 4.93 * math.tan(0.81 / 4)
	b.CurveSize0, b.CurveSize1 = handle, handle
	b.Attachment0.CFrame *= rb.CFrame.Angles(0, 0, math.pi / 2 - angle)
	b.Attachment1.CFrame *= rb.CFrame.Angles(0, 0, math.pi / 2 - angle - 0.81)
end
-- Each pan answers the sword with a different timing.
local justice = wake("GodRamPlate")
stroke(justice, "Ribbon", front(0, 1.6, 4.08), front(0, -5.2, 4.08), 0.48, gold, 2, 0)
stroke(justice, "Halo", front(0, 1.6, 4.14), front(0, -5.2, 4.14), 0.14, white, 2, -0.48)
for _, side in { -1, 1 } do
	local c = front(9.4 * side, if side < 0 then -0.3 else -4.9, 2.05)
	stroke(justice, "Weigh", c + V(-1.6, 0, 0), c + V(1.6, 0, 0), 0.51, gold, 1, side * math.pi / 2)
end
-- A rupture moves up each cut face. Match the curved cross section of the globe.
local fault = wake("ForbiddenRamPlate")
for _, side in { -1, 1 } do
	local function seam(t)
		return front(side * 1.69, 7.25 * math.sin(t) - 0.1, 3.045 * math.cos(t) - 0.41)
	end
	for i = -2, 1 do
		local name = if i == 0 then (if side < 0 then "Ribbon" else "Halo") else "Fissure"
		stroke(fault, name, seam(i * 0.65), seam((i + 1) * 0.65), 0.58, fire, 2, -i * 1.24)
	end
end
-- Trace the outer feather eyes in pairs from the crest to the edges.
local plume = wake("GodShield")
for i = 0, 10 do
	local angle = (i - 5) * 0.3
	local radius = 0.8 * math.min(8.1, 6.75 / math.max(math.abs(math.sin(angle)), 0.01))
	local depth = -1.1 + 0.12 * (i % 2) + 0.055 * (radius - 3) ^ 2 + 0.52
	local function eye(r)
		return front(math.sin(angle) * r, math.cos(angle) * r - 1.3, depth)
	end
	local name = if i == 4 then "Ribbon" elseif i == 6 then "Halo" else "Eye"
	stroke(plume, name, eye(radius - 0.48), eye(radius + 0.63), 0.54, blue, 1, -math.abs(i - 5) * 0.92)
end
-- A double heartbeat sends a pink arc around the jellyfish skirt.
local bell = wake("ForbiddenShield")
for _, side in { -1, 1 } do
	local centre = V(side * 1.98, 3.2, 0)
	stroke(bell, if side < 0 then "Ribbon" else "Halo", centre + V(0, 0.76, 0), centre - V(0, 1, 0), 0.66, pink, 2, 0)
end
for i = 0, 3 do
	local arc = stroke(bell, "Skirt", V(0, 1.75, -6.24), V(2, 1.75, -6.07), 0.34, pink, 2, -0.3 * i)
	arc:SetAttribute("Turns", 1)
	local turn = rb.CFrame.Angles(0, -0.34 * i, 0)
	for _, a in { arc.Attachment0, arc.Attachment1 } do
		a.CFrame = turn * a.CFrame
	end
end

-- The twelve gun mounts use kit x directly. In front of the pivot is negative Z.
local function muzzle(angle, radius, depth)
	return V(math.cos(angle) * radius, math.sin(angle) * radius, -depth)
end
local function layer(i, extra)
	return if i == 1 then "Ribbon" elseif i == 2 then "Halo" else extra
end
local function glint(w, name, c, v, color, phase, width)
	return stroke(w, name, c - v, c + v, width, color, 1, phase)
end

-- Bounty Hunter. Trace the four edges of the paper on top of the revolver.
local poster = wake("WarlordSeeker")
local corners = { V(-1.35, 3.75, 2.9), V(1.4, 3.75, 2.9), V(1.4, 3.75, -3.2), V(-1.35, 3.75, -3.2) }
for i, c in corners do
	stroke(poster, layer(i, "Fuse"), c, corners[i % 4 + 1], 0.24, fire, 1, -(i - 1) * math.pi / 2)
end

-- Long Shadow. The two thin streaks flare before the rear blade catches the light.
local shadow = wake("ColossusSeeker")
for _, s in { -1, 1 } do
	stroke(shadow, if s < 0 then "Ribbon" else "Halo", V(s * 0.71, 0, -5.3), V(s * 0.68, 0, -8.9), 0.26, gold, 2, 0)
end
stroke(shadow, "Blade", V(0, 2.46, 8.9), V(0, 3.86, 5.1), 0.21, gold, 2, -1.6)

-- Plague of Locusts. A staggered pulse spreads across three rows of facets.
local locust = wake("CataclysmSeeker")
for i, row in { { 1.4, 9, 0 }, { 2.05, 13, 0.5 }, { 2.65, 17, 0 } } do
	local r, n, offset = row[1], row[2], row[3]
	for j = 0, 2 do
		local a = math.pi * 2 * (math.floor(n * j / 3) + offset) / n
		local c = muzzle(a, r, 7.5 - 0.31 * (r - 0.9) ^ 2)
		local ray = muzzle(a, 0.6 * (r - 0.9), 1).Unit
		stroke(
			locust,
			layer((i - 1) * 3 + j + 1, "Facet"),
			c + ray * 0.16,
			c + ray * 0.86,
			0.35,
			C(201, 240, 49),
			2,
			-i * 1.1 - j * 0.26
		)
	end
end

-- Carrion Swarm. A wandering blink picks out the six cells around the centre.
local nest = wake("ExtinctionSeeker")
for i = 0, 5 do
	local a = math.pi / 6 + i * math.pi / 3
	local c = muzzle(a, 0.82 * math.sqrt(3), 9.9)
	glint(nest, layer(i + 1, "Wasp"), c, V(0, 0.29, 0), fire, -i * math.pi / 3, 0.43)
end

-- Fathom. The top valve vents twice. The other ports answer below the crown.
local diver = wake("GodSeeker")
local bonnet = V(0, 0.5, 6.5)
for i, dir in { V(0, 1, 0.12), V(0, 0.12, 1), V(1, 0.1, 0.1), V(-1, 0.1, 0.1) } do
	local c = bonnet + dir.Unit * 3.29
	stroke(diver, layer(i, "Port"), c, c + V(0, if i == 1 then 1.12 else 0.6, 0), 0.39, blue, 2, -i * 0.96)
end

-- Fate. The rear die is rotated like the mesh. Six pips count down to one.
local fate = wake("ForbiddenSeeker")
local die = rb.CFrame.new(0, 0, 7.35)
	* rb.CFrame.Angles(0, 0.5, 0)
	* rb.CFrame.Angles(0.42, 0, 0)
	* rb.CFrame.Angles(0, 0, -0.3)
local violet = C(181, 94, 255)
glint(fate, "Ribbon", V(2.55, 2.45, -7.94), V(0.64, 0, 0), violet, 0, 0.47)
for i = 0, 5 do
	local c = die * V(if i < 3 then -0.9045 else 0.9045, (i % 3 - 1) * 0.9045, 1.77)
	glint(fate, if i == 0 then "Halo" else "Pip", c, die.UpVector * 0.27, violet, (i + 1) * 0.87, 0.38)
end

-- Lifeline. Green flashes run down the rope through the three life rings.
local line = wake("WarlordRepairBeam")
for i = 0, 4 do
	local a = i * math.pi * 0.8
	local c = muzzle(a, 0.78, 5.42 + 0.84 * i)
	glint(line, layer(i + 1, "Knot"), c, V(0, 0, 0.37), C(53, 222, 111), 1.18 - i * 1.18, 0.34)
end

-- Heart of the Mountain. A second, delayed beat lights the crystal's side facets.
local heart = wake("ColossusRepairBeam")
for i = 0, 3 do
	local a = i * math.pi / 2
	stroke(
		heart,
		layer(i + 1, "Facet"),
		muzzle(a, 1.16, 8.05),
		muzzle(a, 0.21, 9.42),
		0.46,
		C(255, 61, 127),
		2,
		-(i % 2) * 1.15
	)
end

-- Phoenix Thread. Sparks converge along the nine actual thread paths.
local phoenix = wake("CataclysmRepairBeam")
for i = 0, 8 do
	local a = math.pi * 2 * (i + 0.5) / 9
	stroke(phoenix, layer(i + 1, "Ember"), muzzle(a + 0.05, 2.73, 6.6), muzzle(a + 0.2, 1.49, 9), 0.21, fire, 1, -a)
end

-- Last Rites. The wick projects forward between the petals.
local wick = wake("ExtinctionRepairBeam")
stroke(wick, "Ribbon", V(0, 0.07, -8.1), V(0, 0.03, -10.24), 0.56, blue, 3, 0)
stroke(wick, "Halo", V(0.05, 0.16, -8.9), V(-0.23, 0.38, -9.93), 0.31, white, 2, -0.7)
stroke(wick, "Tongue", V(-0.09, 0.12, -8.9), V(0.29, -0.24, -9.82), 0.28, blue, 2, 1.4)

-- Aqua Vitae. Tint the windows on the spirit safe and vent the cap above the pot.
local still = wake("GodRepairBeam")
local mint = C(134, 230, 168)
for _, s in { -1, 1 } do
	local drop = stroke(
		still,
		if s < 0 then "Ribbon" else "Halo",
		V(1.19 * s, -3.13, -5.2),
		V(1.19 * s, -3.48, -5.2),
		0.36,
		mint,
		2,
		0
	)
	drop:SetAttribute("Drop", 0.26)
end
for i = -1, 1 do
	stroke(still, "Steam", V(0, 3.46, 6.6), V(i * 0.68, 4.7 - 0.3 * math.abs(i), 6.6), 0.23, mint, 2, i * 1.3)
end

-- Lazarus. The rear eyes open first, followed by the rings and the mouth.
local linen = wake("ForbiddenRepairBeam")
for _, s in { -1, 1 } do
	glint(linen, if s < 0 then "Ribbon" else "Halo", V(0.7 * s, 0.8, 9.51), V(0.33, 0, 0), gold, 0, 0.37)
	for i, z in { 5.1, 6 } do
		glint(linen, "Seam", V(s * 2.69, 0, -z), V(0, 0.81, 0), white, -i * 1.08, 0.29)
	end
end
stroke(linen, "Breath", V(0, 0, -7.7), V(0, 0, -10.1), 0.81, gold, 1, -3.3)

local bytes = rb.serializeModel({ root })
local copy = rb.deserializeModel(bytes)[1]
assert(#copy:GetChildren() == 18)
for _, part in copy:GetChildren() do
	local w = part.Wake
	assert(w.Ribbon and w.Halo and w:GetAttribute("Motion") == "Cycle")
	for _, b in w:GetChildren() do
		assert(b:IsA("Beam") or b:IsA("Attachment"))
		if b:IsA("Beam") then
			assert(not b.Enabled and b.Attachment0.Parent == w and b.Attachment1.Parent == w)
		end
	end
end
fs.writeFile("models/effects/PartWakes.rbxm", bytes)
