--!nonstrict
-- LOCAL COPY ONLY. Sets up one still picture of a theme for the crate openings. Set workspace attribute "Still" on the client to
-- salvage1..4, stars1..4 or show1..4. It answers with attribute "StillReady" = the same name after about 3 seconds.
local Players = game:GetService("Players")
local Lighting = game:GetService("Lighting")
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")
local player = Players.LocalPlayer
local Shared = RS:WaitForChild("Shared")
local Cases = require(script.Parent:WaitForChild("CrateModels"))
local PartBlock = require(Shared:WaitForChild("PartBlock"))
local ShowpiecePlayer = require(script.Parent:WaitForChild("ShowpiecePlayer"))
local yard = workspace:WaitForChild("SoloYard", math.huge)

local V, CF, A = Vector3.new, CFrame.new, CFrame.Angles
local hex, rad = Color3.fromHex, math.rad
local GRADE, WHITE, INK, CREAM = hex("#FF3B3B"), Color3.new(1, 1, 1), hex("#0B0C10"), hex("#F6EFDC")
local RADIUS, SIDES, BASE, HIGH, RINGS = 3222, 24, 180, 1500, { 0, 12, 26, 42, 58, 72 }

local folder, gui, page, undo, step = nil, nil, nil, {}, nil
local random = Random.new(7)

-- ---------- small helpers
local function make(class, props, parent)
	local it = Instance.new(class)
	for key, value in props do
		it[key] = value
	end
	it.Parent = parent or folder
	return it
end
local function set(item, key, value)
	local was = item[key]
	table.insert(undo, function()
		item[key] = was
	end)
	item[key] = value
end
local function block(size, frame, color, material, clear)
	return make("Part", {
		Size = size, CFrame = frame, Color = color, Material = material or Enum.Material.Neon, Transparency = clear or 0,
		Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false,
	})
end
local function rod(a, b, thick, color, clear, material)
	return block(V(thick, thick, (b - a).Magnitude), CFrame.lookAt((a + b) / 2, b), color, material, clear)
end
local function ball(at, size, color, clear)
	local it = block(V(size, size, size), CF(at), color, nil, clear)
	it.Shape = Enum.PartType.Ball
	return it
end
local function spot(at)
	local holder = block(V(1, 1, 1), CF(at), WHITE, nil, 1)
	return make("Attachment", {}, holder), holder
end
local function light(at, color, bright, range)
	local _, holder = spot(at)
	return make("PointLight", { Color = color, Brightness = bright, Range = range, Shadows = false }, holder)
end
local function seq(...)
	local keys = {}
	for i, pair in { ... } do
		keys[i] = NumberSequenceKeypoint.new(pair[1], pair[2])
	end
	return NumberSequence.new(keys)
end
local SMOKE, SPARK = "rbxasset://textures/particles/smoke_main.dds", "rbxasset://textures/particles/sparkles_main.dds"
local function air(size, frame, props)
	local holder = block(size, frame, WHITE, nil, 1)
	local it = make("ParticleEmitter", props, holder)
	it:Emit(props.Rate and math.min(props.Rate * 2, 200) or 40)
	return it
end
local function strip(a, b, w0, w1, color, clear, glow, curve0, curve1)
	local from, to = spot(a), spot(b)
	return make("Beam", {
		Attachment0 = from, Attachment1 = to, Width0 = w0, Width1 = w1, Color = ColorSequence.new(color), Transparency = clear,
		LightEmission = glow or 1, LightInfluence = 0, FaceCamera = true, Segments = 40, CurveSize0 = curve0 or 0, CurveSize1 = curve1 or 0,
	}, from.Parent)
end
local rays = RaycastParams.new()
rays.FilterType = Enum.RaycastFilterType.Include
rays.FilterDescendantsInstances = { workspace.Terrain }
local function ground(at)
	local hit = workspace:Raycast(V(at.X, 900, at.Z), V(0, -2000, 0), rays)
	return if hit then hit.Position else V(at.X, 0, at.Z)
end
local function flat(v)
	return V(v.X, 0, v.Z).Unit
end
local function look(from, to, fov, roll)
	local camera = workspace.CurrentCamera
	camera.CameraType = Enum.CameraType.Scriptable
	local frame = CFrame.lookAt(from, to) * A(0, 0, roll or 0)
	step = function()
		camera.CameraType = Enum.CameraType.Scriptable
		camera.FieldOfView = fov
		camera.CFrame = frame
		camera.Focus = CF(to)
	end
	step()
	return frame
end

-- ---------- the sky of the arena, put on by hand
local function sky(word)
	local skies = RS:FindFirstChild("FilmSkies")
	for _, preset in skies and skies:GetChildren() or {} do
		if string.find(string.lower((string.gsub(preset.Name, "[%s_]", ""))), word) then
			for _, name in { "YardSky", "YardAir", "YardGrade" } do
				local old = Lighting:FindFirstChild(name)
				if old then
					old:Destroy()
				end
				preset[name]:Clone().Parent = Lighting
			end
			Lighting.ClockTime = preset:GetAttribute("ClockTime")
			Lighting.Brightness = preset:GetAttribute("Brightness")
			Lighting.Ambient = preset:GetAttribute("Ambient")
			Lighting.OutdoorAmbient = preset:GetAttribute("OutdoorAmbient")
			local clouds = workspace.Terrain:FindFirstChild("YardClouds")
			if clouds then
				clouds.Cover = preset:GetAttribute("CloudCover")
				clouds.Density = preset:GetAttribute("CloudDensity")
				clouds.Color = preset:GetAttribute("CloudColor")
				clouds.Enabled = clouds.Cover > 0
			end
			return
		end
	end
	warn("STILL no sky", word)
end
local function lens(bloom, size, threshold, sunRays, blur, focus, room)
	make("BloomEffect", { Name = "FilmFx", Intensity = bloom, Size = size, Threshold = threshold }, Lighting)
	if sunRays then
		make("SunRaysEffect", { Name = "FilmFx", Intensity = sunRays, Spread = 0.9 }, Lighting)
	end
	if blur then
		make("DepthOfFieldEffect", { Name = "FilmFx", FarIntensity = blur, NearIntensity = blur, FocusDistance = focus, InFocusRadius = room }, Lighting)
	end
end

-- ---------- crate and weapon
local function crate(frame, scale, open, glow)
	local model, lid = Cases.create("Kingpin")
	for _, piece in model:GetDescendants() do
		if piece:IsA("BasePart") then
			piece.CastShadow = true
			if piece.Name == "Cracks" then
				piece.Color, piece.Material = GRADE, Enum.Material.Neon
			end
		end
	end
	model.Parent = folder
	model:ScaleTo(scale)
	model:PivotTo(frame)
	local turn = Cases.motion("Kingpin", open)
	lid:PivotTo(frame * (CF(turn.Position * scale) * turn.Rotation))
	light((frame * CF(0, 7 * scale, 0)).Position, GRADE, glow or 3, 11 * scale)
	return model, lid
end
local ID = "ForbiddenRailgun"
local function weapon(frame, isOutline)
	local own = Instance.new("Model")
	own.Name = "FilmWeapon"
	local body = PartBlock.create(ID, 1, frame)
	body.Anchored = true
	body.Parent = own
	own.PrimaryPart = body
	own.Parent = if isOutline then folder else workspace:WaitForChild("Mechs")
	table.insert(undo, function()
		own:Destroy()
	end)
	if isOutline then
		make("Highlight", { FillColor = Color3.new(), FillTransparency = 0, OutlineTransparency = 1, DepthMode = Enum.HighlightDepthMode.Occluded, Adornee = own }, own)
	end
	return own
end

-- ---------- flat pictures on top, drawn on a page of 1920 x 1080
local function face(name, weight, italic)
	return Font.new(`rbxasset://fonts/families/{name}.json`, Enum.FontWeight[weight or "Bold"], if italic then Enum.FontStyle.Italic else Enum.FontStyle.Normal)
end
local function rect(x, y, w, h, color, turn, clear, z, parent)
	return make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(x + w / 2, y + h / 2), Size = UDim2.fromOffset(w, h), Rotation = turn or 0,
		BackgroundColor3 = color, BackgroundTransparency = clear or 0, BorderSizePixel = 0, ZIndex = z or 1,
	}, parent or page)
end
local function words(text, x, y, size, color, font, z, turn, align, parent)
	return make("TextLabel", {
		AnchorPoint = Vector2.new(if align == "Center" then 0.5 elseif align == "Right" then 1 else 0, 0), Position = UDim2.fromOffset(x, y),
		Size = UDim2.fromOffset(1700, size * 1.2), BackgroundTransparency = 1, Text = text, TextSize = size, TextColor3 = color, FontFace = font,
		TextXAlignment = Enum.TextXAlignment[align or "Left"], Rotation = turn or 0, ZIndex = z or 2,
	}, parent or page)
end
local function big(label, size)
	-- Text over 100 pixels has to be scaled up.
	label.TextSize = 100
	make("UIScale", { Scale = size / 100 }, label)
	return label
end
local function edge(label, color, thick)
	make("UIStroke", { Color = color, Thickness = thick, LineJoinMode = Enum.LineJoinMode.Miter }, label)
	return label
end
local function fade(frame, from, to, turn)
	make("UIGradient", { Transparency = NumberSequence.new(from, to), Rotation = turn or 0 }, frame)
	return frame
end
local function dots(x, y, across, down, gap, from, to, color, z, turn, parent)
	local holder = make("Frame", { Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(across * gap, down * gap), BackgroundTransparency = 1, Rotation = turn or 0, ZIndex = z or 1 }, parent or page)
	for i = 0, across - 1 do
		for j = 0, down - 1 do
			local size = from + (to - from) * (j / math.max(down - 1, 1))
			if size > 1 then
				local dot = make("Frame", {
					AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset((i + if j % 2 == 0 then 0.25 else 0.75) * gap, (j + 0.5) * gap),
					Size = UDim2.fromOffset(size, size), BackgroundColor3 = color, BorderSizePixel = 0, ZIndex = z or 1,
				}, holder)
				make("UICorner", { CornerRadius = UDim.new(1, 0) }, dot)
			end
		end
	end
	return holder
end
local function bars(x, y, w, h, gap, color, z, turn)
	for i = 0, 11 do
		rect(x + i * (w + gap), y, w, h, color, turn or 0, 0, z)
	end
end
local function skip(color, font)
	words("TAP TO SKIP  >>", 1870, 34, 26, color, font, 9, 0, "Right")
end

-- ---------- places
local function crane()
	local sun = flat(Lighting:GetSunDirection())
	local best, least = nil, math.huge
	for _, model in yard.Arena.Landmarks:GetChildren() do
		local base = model.Slab.CFrame * CF(0, -4, 0)
		local hook = base * V(322, 280, 0)
		local side = math.abs(flat(base.RightVector):Dot(sun))
		-- How far the wall is behind it.
		local along = hook:Dot(sun)
		local wall = 3200 - along
		local score = side + wall / 5200
		if score < least then
			best, least = { model = model, base = base, hook = hook, sun = sun }, score
		end
	end
	print("STILL crane", best.model.Name, best.hook, "sun", sun)
	return best
end
local function hideWreck(which)
	for _, piece in which.model:GetDescendants() do
		if piece:IsA("BasePart") and (piece.Name == "Armor" or piece.Name == "Drum" or piece.Name == "SheetA") and ((piece.Position - which.hook) * V(1, 0, 1)).Magnitude < 120 and piece.Position.Y < which.hook.Y + 90 then
			set(piece, "Transparency", 1)
		end
	end
end
local function dust(at, wide, color, clear, size, wind, count)
	return air(V(wide, 6, wide), CF(at), {
		Texture = SMOKE, Rate = count or 18, Lifetime = NumberRange.new(6, 9), Speed = NumberRange.new(2, 8), Acceleration = wind,
		Size = seq({ 0, size * 0.5 }, { 1, size }), Transparency = seq({ 0, 1 }, { 0.3, clear }, { 1, 1 }), Color = ColorSequence.new(color),
		LightInfluence = 0.6, LightEmission = 0.1, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-8, 8), SpreadAngle = Vector2.new(60, 60),
	})
end
local function grit(at, wide, color, wind, count)
	return air(V(wide, wide * 0.4, wide), CF(at), {
		Texture = SPARK, Rate = count or 60, Lifetime = NumberRange.new(2, 4), Speed = NumberRange.new(4, 14), Acceleration = wind, Size = seq({ 0, 0.5 }, { 1, 0.2 }),
		Transparency = seq({ 0, 1 }, { 0.2, 0.1 }, { 1, 1 }), Color = ColorSequence.new(color), LightEmission = 1, LightInfluence = 0, SpreadAngle = Vector2.new(180, 180),
	})
end

local scenes = {}

-- ==================== 1. SALVAGE: the yard's own crane, at sunset
local GOLD, SAND = hex("#FFC46B"), hex("#D9935A")
local function salvageType(small, large, y)
	words(small, 122, y, 34, GRADE, face("Oswald", "Bold"), 4)
	big(words(large, 118, y + 40, 100, CREAM, face("Oswald", "Bold"), 4), 128)
	bars(122, y + 208, 40, 9, 8, GRADE, 4)
end
function scenes.salvage1()
	sky("sunset")
	lens(0.7, 30, 1.1, 0.16)
	local c = crane()
	hideWreck(c)
	local right = c.sun:Cross(Vector3.yAxis)
	local body = CFrame.lookAlong(c.hook - V(0, 46, 0), -c.sun) * A(0, rad(24), rad(-4))
	crate(body, 8, 0, 6)
	for _, x in { -40, 40 } do
		for _, z in { -24, 24 } do
			rod((body * CF(x, 62, z)).Position, c.hook + V(0, 78, 0), 2.2, hex("#2A2320"), 0, Enum.Material.Metal)
		end
	end
	local from = ground(c.hook - c.sun * 470 + right * 60) + V(0, 20, 0)
	look(from, c.hook + V(0, -40, 0) + right * -40, 52, rad(-3))
	dust(ground(c.hook + c.sun * 60), 500, SAND, 0.72, 160, c.sun:Cross(Vector3.yAxis) * 6, 14)
	dust(from + c.sun * 90 - V(0, 14, 0), 160, SAND, 0.8, 50, right * 8, 12)
	grit(from + c.sun * 60, 90, GOLD, right * 6, 40)
	-- Its light falls on the ground under it.
	strip(c.hook - V(0, 46, 0), ground(c.hook), 60, 150, GRADE, seq({ 0, 0.55 }, { 1, 1 }), 1)
	skip(CREAM, face("Oswald", "Medium"))
end
function scenes.salvage2()
	sky("sunset")
	lens(0.8, 28, 1.05, 0.14, 0.25, 120, 60)
	local c = crane()
	local right = c.sun:Cross(Vector3.yAxis)
	local at = ground(c.hook - c.sun * 90)
	local frame = CFrame.lookAlong(at - V(0, 3, 0), -c.sun) * A(rad(4), rad(-28), rad(3))
	crate(frame, 6, 0.42, 14)
	look(at - c.sun * 108 + right * 34 + V(0, 20, 0), at + V(0, 34, 0) - right * 6, 46, rad(4))
	light(at - c.sun * 70 + right * 50 + V(0, 40, 0), hex("#FFD9A8"), 3, 120)
	light(at + V(0, 50, 0), hex("#FF7A5A"), 6, 70)
	for i = 1, 7 do
		local x = (i - 4) * 9
		strip((frame * CF(x, 38, 8)).Position, (frame * CF(x * 3.4, 120, -20)).Position, 5, 34, if i % 2 == 0 then GRADE else hex("#FFB38A"), seq({ 0, 0.35 }, { 0.5, 0.75 }, { 1, 1 }), 1)
	end
	dust(at, 130, SAND, 0.75, 46, right * 10, 16)
	grit(at + V(0, 44, 0), 60, hex("#FFB08A"), V(0, 14, 0) + right * 6, 120)
	skip(CREAM, face("Oswald", "Medium"))
end
function scenes.salvage3()
	sky("sunset")
	lens(0.6, 40, 1.2)
	local c = crane()
	local eye = ground(c.hook - c.sun * 300) + V(0, 60, 0)
	local ahead = (c.sun + V(0, 0.17, 0)).Unit
	-- The sun, as big as it feels. It hangs behind the wall.
	local sun = ball(eye + ahead * 3900, 1500, hex("#FFB45E"), 0)
	sun.Material = Enum.Material.Neon
	local at = eye + ahead * 74
	weapon(CFrame.lookAlong(at, c.sun:Cross(Vector3.yAxis)) * A(0, rad(12), rad(9)), true)
	look(eye, eye + ahead * 100, 44, rad(-2))
	dust(eye + c.sun * 60 - V(0, 26, 0), 150, SAND, 0.7, 44, c.sun:Cross(Vector3.yAxis) * 10, 20)
	grit(at, 60, GOLD, c.sun:Cross(Vector3.yAxis) * 14, 90)
	skip(CREAM, face("Oswald", "Medium"))
end
function scenes.salvage4()
	sky("sunset")
	lens(0.55, 26, 1.2, 0.08, 0.2, 60, 40)
	local c = crane()
	local right = c.sun:Cross(Vector3.yAxis)
	local home = ground(c.hook - c.sun * 90)
	local frame = CFrame.lookAlong(home, -c.sun) * A(0, rad(-28), 0)
	crate(frame, 5, 1, 8)
	local at = home + V(0, 78, 0)
	weapon(CFrame.lookAlong(at, (right + c.sun * 0.35).Unit) * A(rad(8), 0, rad(4)))
	look(at - c.sun * 62 - right * 10 + V(0, -14, 0), at + right * -13 + V(0, -3, 0), 48, rad(-3))
	light(at - c.sun * 40 + V(0, 20, 0) - right * 20, hex("#FFD2A0"), 5, 70)
	light(at - c.sun * 20 + V(0, -20, 0) + right * 30, hex("#8FB8FF"), 2, 60)
	for i = 0, 8 do
		local a = i / 9 * math.pi * 2
		local far = at + (right * math.cos(a) + Vector3.yAxis * math.sin(a) * 0.6) * 60 + c.sun * 12
		strip(far, at + c.sun * 2, 0.5, 5, SAND, seq({ 0, 1 }, { 0.5, 0.5 }, { 1, 0.9 }), 0.6, 26, 12)
	end
	dust(home, 160, SAND, 0.72, 50, right * 10, 16)
	fade(rect(0, 0, 980, 1080, hex("#1A0D06"), 0, 0, 1), 0.35, 1)
	salvageType("FORBIDDEN  ·  RAILGUN", "EVENT HORIZON", 700)
	rect(100, 700, 5, 226, GRADE, 0, 0, 4)
	skip(CREAM, face("Oswald", "Medium"))
end

-- ==================== 2. STARS: the dome over the arena at night
local ICE, DEEP = hex("#9FE8FF"), hex("#12265E")
local function corner(side, ring)
	local a = rad(RINGS[ring])
	local out = RADIUS * math.cos(a) / math.cos(math.pi / SIDES)
	return CFrame.Angles(0, (side + 0.5) * 2 * math.pi / SIDES, 0) * V(0, BASE + HIGH * math.sin(a), -out)
end
local function domeLight(center, reach, strength)
	-- The dome's own panels light up around a place, brightest in the middle.
	local dome = yard:FindFirstChild("Dome")
	for _, piece in dome and dome:GetChildren() or {} do
		local far = (piece.Position - center).Magnitude / reach
		if piece.Name == "Rib" then
			set(piece, "Color", if far < 1 then GRADE:Lerp(ICE, far) else ICE)
			set(piece, "Transparency", if far < 1 then 0 else 0.35)
		elseif far < 1 then
			set(piece, "Material", Enum.Material.Neon)
			set(piece, "Color", GRADE:Lerp(hex("#4B2BFF"), far))
			set(piece, "Transparency", 1 - strength * (1 - far) ^ 1.4)
		end
	end
end
local function stars(count, around)
	local own = Lighting:FindFirstChild("YardSky")
	if own then
		own.StarCount = 5000
	end
	for i = 1, count do
		local a, h = random:NextNumber(0, math.pi * 2), random:NextNumber(0.06, 1)
		local way = V(math.cos(a) * math.sqrt(1 - h * h), h, math.sin(a) * math.sqrt(1 - h * h))
		-- A band of them is the Milky Way.
		if i % 2 == 0 then
			local side = V(0.55, 0.35, -0.76).Unit
			way = (way - side * way:Dot(side) * 0.86).Unit
			way = V(way.X, math.abs(way.Y), way.Z)
		end
		ball(around + way * 4300, random:NextNumber(3, 9) ^ 1.15, if i % 5 == 0 then hex("#FFD9B0") else hex("#DCEBFF"), random:NextNumber(0, 0.5))
	end
end
local function glint(at, size, color)
	local holder = make("BillboardGui", { Adornee = ball(at, 0.1, color, 1), Size = UDim2.fromOffset(size, size), LightInfluence = 0, AlwaysOnTop = false, MaxDistance = 1e5 })
	for _, turn in { 0, 90 } do
		local line = rect(0, 0, 1, 1, color, 0, 0, 1, holder)
		line.Position, line.Size, line.Rotation = UDim2.fromScale(0.5, 0.5), UDim2.new(1, 0, 0, math.max(1, size * 0.035)), turn
		make("UIGradient", { Transparency = seq({ 0, 1 }, { 0.5, 0 }, { 1, 1 }) }, line)
	end
	return holder
end
-- The outline of this weapon from the side, in studs, made from its own model: along the barrel, and up.
local SHAPE = {
	{ { -23.9, 1.8 }, { -22.9, 3.1 }, { -18.4, 3.6 }, { -13.4, 3.8 }, { -7.4, 4.1 }, { -1, 4.1 }, { 1.9, 5.8 }, { 2.4, 8.4 }, { 5.6, 8.9 }, { 10.9, 10.6 }, { 13.9, 6.6 }, { 18.2, 4.7 }, { 17, 2.7 }, { 23.1, 2.3 }, { 23.6, 0 }, { 22.4, -2.7 }, { 17, -2.7 }, { 18.2, -4.7 }, { 13.9, -6.6 }, { 10.9, -10.6 }, { 5.6, -8.9 }, { 2.4, -8.4 }, { 1.9, -5.8 }, { -1, -4.1 }, { -7.4, -4.1 }, { -13.4, -3.8 }, { -18.4, -3.6 }, { -22.9, -3.1 }, { -23.9, -1.8 } },
	{ { -23.9, 0 }, { -21, 0 }, { -21, 3.3 } }, { { -21, 0 }, { -21, -3.3 } }, { { -15.5, 3.7 }, { -15.5, -3.7 } }, { { -9.5, 4 }, { -9.5, -4 } },
	{ { -1, 4.1 }, { 2.7, 0 }, { -1, -4.1 } }, { { 2.7, 0 }, { -4.8, 0 }, { -9.5, 0 } }, { { 14.6, 0 }, { 23.6, 0 } },
}
local function constellation(frame, scale, strength, glints)
	local seen = {}
	for _, line in SHAPE do
		for i, point in line do
			local at = frame * V(point[1] * scale, point[2] * scale, 0)
			local key = `{point[1]},{point[2]}`
			if not seen[key] then
				seen[key] = true
				ball(at, scale * 0.42, WHITE, 1 - strength)
				if glints then
					glint(at, if i % 3 == 1 then glints * 1.7 else glints, hex("#E8F6FF"))
				end
			end
			local from = line[i - 1]
			if from then
				rod(frame * V(from[1] * scale, from[2] * scale, 0), at, scale * 0.09, ICE, 1 - strength * 0.8)
			end
		end
	end
	-- The black hole in its middle: rings of light, the inner one in the color of the grade.
	for _, ring in { { 4.2, GRADE, 0.13 }, { 5.0, hex("#FF9A8A"), 0.05 }, { 7.2, ICE, 0.04 } } do
		local last = nil
		for i = 0, 48 do
			local a = i / 48 * math.pi * 2
			local at = frame * V((8.6 + math.cos(a) * ring[1]) * scale, math.sin(a) * ring[1] * scale, 0)
			if last then
				rod(last, at, scale * ring[3], ring[2], 1 - strength)
			end
			last = at
		end
	end
end
function scenes.stars1()
	sky("night")
	lens(0.9, 34, 1)
	local eye = ground(V(0, 0, -900)) + V(0, 26, 0)
	local hit = (corner(0, 3) + corner(1, 4)) / 2
	hit = V(hit.X, hit.Y, hit.Z)
	stars(420, V(0, 0, 0))
	domeLight(hit, 1500, 0.62)
	local fallen = hit * 0.62 + V(0, 60, 0)
	strip(hit * 1.35 + V(500, 900, 0), fallen, 4, 90, hex("#FFE7DE"), seq({ 0, 1 }, { 0.6, 0.6 }, { 1, 0 }), 1)
	strip(hit * 1.35 + V(500, 900, 0), fallen, 30, 260, GRADE, seq({ 0, 1 }, { 0.5, 0.85 }, { 1, 0.45 }), 1)
	ball(fallen, 60, hex("#FFF4EE"), 0)
	light(fallen, GRADE, 40, 60)
	glint(fallen, 700, hex("#FFD0C4"))
	look(eye, V(fallen.X * 0.5 - 180, 560, fallen.Z), 62, rad(3))
	skip(hex("#DDEBFF"), face("Michroma", "Regular"))
end
function scenes.stars2()
	sky("night")
	lens(0.9, 30, 1)
	local at = V(0, 520, -300)
	local frame = CFrame.lookAlong(at, V(0, 0, 1)) * A(rad(-10), rad(24), rad(-6))
	stars(420, V(0, 0, 0))
	domeLight(V(-300, 1500, -1900), 1700, 0.5)
	crate(frame, 6, 0.6, 16)
	for turn = 0, 2 do
		local last = nil
		for i = 0, 60 do
			local q = i / 60
			local a = turn * math.pi * 2 / 3 + q * 7
			local out = 8 + q ^ 1.4 * 120
			local spotAt = (frame * CF(0, 40, 0)).Position + V(math.cos(a) * out, q * 190, math.sin(a) * out)
			if last then
				rod(last, spotAt, 0.5 + 1.1 * (1 - q), if turn == 0 then GRADE else ICE, 0.15 + q * 0.75)
			end
			if i % 4 == 0 then
				ball(spotAt, 1.6 + random:NextNumber(0, 1.6), WHITE, 0.05 + q * 0.4)
			end
			last = spotAt
		end
	end
	light(at + V(30, 30, 90), hex("#A9CCFF"), 5, 130)
	light(at + V(-60, 0, 60), hex("#6C7BFF"), 4, 110)
	light(at + V(0, 60, 0), hex("#FF8A7A"), 8, 80)
	grit(at + V(0, 80, 0), 90, hex("#FFE3DC"), V(0, 10, 0), 150)
	look(at + V(26, -26, 122), at + V(0, 42, 0), 50, rad(-5))
	skip(hex("#DDEBFF"), face("Michroma", "Regular"))
end
function scenes.stars3()
	sky("night")
	lens(1.1, 26, 0.95)
	stars(420, V(0, 0, 0))
	domeLight(V(0, 1300, -2600), 900, 0.22)
	local eye = ground(V(0, 0, 200)) + V(0, 40, 0)
	local at = V(0, 1040, -1750)
	constellation(CFrame.lookAt(at, eye) * A(0, math.pi, rad(-10)) * CF(0, 0, 0), 38, 1, 74)
	look(eye, at - V(0, 120, 0), 56)
	skip(hex("#DDEBFF"), face("Michroma", "Regular"))
end
function scenes.stars4()
	sky("night")
	lens(0.8, 28, 1.05)
	stars(420, V(0, 0, 0))
	domeLight(V(0, 1100, -2500), 1500, 0.4)
	local eye = V(0, 420, 0)
	local at = eye + V(8, 14, -58)
	weapon(CFrame.lookAlong(at, V(-1, 0.12, 0.28).Unit) * A(0, 0, rad(6)))
	constellation(CFrame.lookAt(eye + V(60, 260, -1500), eye) * A(0, math.pi, rad(-7)), 34, 0.4)
	light(at + V(-10, 20, 30), hex("#CFE2FF"), 5, 70)
	light(at + V(24, -14, 16), GRADE, 4, 50)
	light(at + V(-26, -10, -10), hex("#6C7BFF"), 5, 50)
	grit(at, 60, hex("#FFE3DC"), V(0, 4, 0), 90)
	look(eye, eye + V(0, 8, -58), 50, rad(2))
	local thin = face("Michroma", "Regular")
	fade(rect(0, 700, 1920, 380, hex("#05070F"), 0, 0, 1), 1, 0.15, 90)
	words("FORBIDDEN  ·  RAILGUN", 960, 806, 26, GRADE, thin, 4, 0, "Center")
	words("EVENT HORIZON", 960, 842, 78, WHITE, thin, 4, 0, "Center")
	rect(560, 960, 800, 2, ICE, 0, 0.3, 4)
	for i = 0, 11 do
		rect(692 + i * 48, 976, 14, 14, GRADE, 45, 0, 4)
	end
	skip(hex("#DDEBFF"), thin)
end

-- ==================== 3. SHOW: the player's own dock, live on air
local YELLOW = hex("#FFE500")
local DOCK = CF(0, 0.5, 3656)
local loud, plainFace = face("Montserrat", "Heavy", true), face("Montserrat", "Bold")
local function clearDock()
	for _, mech in workspace:WaitForChild("Mechs"):GetChildren() do
		for _, piece in mech:GetDescendants() do
			if piece:IsA("BasePart") and (piece.Position - DOCK.Position).Magnitude < 260 then
				set(piece, "Transparency", 1)
			elseif piece:IsA("ParticleEmitter") or piece:IsA("Beam") or piece:IsA("Light") then
				set(piece, "Enabled", false)
			end
		end
	end
	for _, who in Players:GetPlayers() do
		for _, piece in who.Character and who.Character:GetDescendants() or {} do
			if piece:IsA("BasePart") or piece:IsA("Decal") then
				set(piece, "Transparency", 1)
			end
		end
	end
end
-- Big letters that stand in the dock behind whatever is in front of them.
local function backdrop(text, at, wide, high, color, stroke)
	local wall = block(V(wide, high, 0.2), DOCK * at, WHITE, Enum.Material.SmoothPlastic, 1)
	local surface = make("SurfaceGui", { Face = Enum.NormalId.Front, LightInfluence = 0, Brightness = 1.3, SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud, PixelsPerStud = 12 }, wall)
	local label = make("TextLabel", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = text, TextScaled = true, FontFace = loud, TextColor3 = color }, surface)
	make("UIStroke", { Color = stroke, Thickness = 14, LineJoinMode = Enum.LineJoinMode.Miter }, label)
	return surface, label
end
local function onAir()
	-- Corners of the picture, as in a camera.
	for _, x in { 46, 1874 } do
		for _, y in { 46, 1034 } do
			rect(if x < 900 then x else x - 74, y - 4, 74, 8, WHITE, 0, 0, 5)
			rect(x - 4, if y < 500 then y else y - 74, 8, 74, WHITE, 0, 0, 5)
		end
	end
	rect(92, 82, 178, 62, GRADE, 0, 0, 6)
	local dot = rect(112, 102, 22, 22, WHITE, 0, 0, 7)
	make("UICorner", { CornerRadius = UDim.new(1, 0) }, dot)
	words("LIVE", 148, 88, 42, WHITE, loud, 7)
	rect(270, 82, 226, 62, INK, 0, 0, 6)
	words("DOCK 01", 290, 91, 36, YELLOW, loud, 7)
	skip(WHITE, plainFace)
end
local function band(y, turn, color, ink, text, high)
	rect(-120, y, 2160, high, color, turn, 0, 6)
	local label = words(string.rep(text .. "   ///   ", 8), 960, y + high * 0.12, high * 0.62, ink, loud, 7, turn, "Center")
	label.Size = UDim2.fromOffset(3000, high * 0.76)
	label.TextWrapped = false
end
local function showLight(from, to, color, wide)
	strip((DOCK * CF(from)).Position, (DOCK * CF(to)).Position, 3, wide, color, seq({ 0, 0.35 }, { 1, 0.96 }), 1)
end
function scenes.show1()
	clearDock()
	lens(0.6, 26, 1.1)
	local frame = DOCK * CF(0, 34, 0) * A(0, rad(-16), rad(2))
	crate(frame, 4.6, 0, 6)
	for _, x in { -24, 24 } do
		rod((frame * CF(x, 36, 0)).Position, (DOCK * CF(0, 186, 0)).Position, 1.2, hex("#24262B"), 0, Enum.Material.Metal)
	end
	showLight(V(-86, 148, -70), V(6, 0, 0), YELLOW, 70)
	showLight(V(86, 148, -70), V(-6, 0, 0), GRADE, 70)
	light((DOCK * CF(-30, 60, -60)).Position, hex("#FFF2C0"), 4, 110)
	light((DOCK * CF(60, 40, -30)).Position, GRADE, 5, 80)
	look((DOCK * CF(-34, 15, -158)).Position, (DOCK * CF(4, 58, 0)).Position, 54, rad(-5))
	dots(1330, 640, 16, 11, 40, 2, 40, YELLOW, 3, -6)
	rect(1180, 1010, 900, 160, YELLOW, -6, 0, 3)
	onAir()
	band(906, -3, YELLOW, INK, "KINGPIN CRATE", 92)
end
function scenes.show2()
	clearDock()
	lens(0.7, 24, 1.1)
	local frame = DOCK * CF(6, 1, 0) * A(0, rad(20), 0)
	crate(frame, 5, 0.5, 14)
	backdrop("OPEN!", CF(0, 62, 40) * A(0, 0, rad(6)), 190, 96, YELLOW, INK)
	for i = 1, 6 do
		local x = (i - 3.5) * 9
		strip((frame * CF(x, 32, 6)).Position, (frame * CF(x * 3, 96, -8)).Position, 4, 22, if i % 2 == 0 then GRADE else hex("#FFC9BD"), seq({ 0, 0.3 }, { 1, 1 }), 1)
	end
	light((DOCK * CF(-30, 40, -60)).Position, hex("#FFF2C0"), 5, 110)
	light((DOCK * CF(50, 30, -40)).Position, GRADE, 5, 80)
	light((DOCK * CF(6, 46, 0)).Position, GRADE, 10, 60)
	look((DOCK * CF(-20, 14, -92)).Position, (DOCK * CF(2, 34, 0)).Position, 58, rad(7))
	grit((DOCK * CF(6, 46, -10)).Position, 50, hex("#FFD9CF"), V(0, 10, 0), 130)
	rect(-260, -80, 420, 1400, INK, 12, 0, 3)
	rect(-90, -80, 26, 1400, YELLOW, 12, 0, 4)
	rect(1770, -80, 420, 1400, INK, 12, 0, 3)
	rect(1756, -80, 26, 1400, GRADE, 12, 0, 4)
	dots(-30, 560, 9, 14, 38, 2, 34, YELLOW, 5, 12)
	onAir()
end
local function outline(color, offset, z, clear)
	local view = make("ViewportFrame", {
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(960 + offset.X, 500 + offset.Y), Size = UDim2.fromOffset(1700, 956), BackgroundTransparency = 1,
		ImageColor3 = color, ImageTransparency = clear or 0, Ambient = WHITE, LightColor = WHITE, ZIndex = z, Rotation = -8,
	}, page)
	local body = PartBlock.create(ID, 1, CF())
	body.Transparency = 1
	body.Parent = view
	-- A flat shape: every piece in one color.
	for _, piece in body:GetDescendants() do
		if piece:IsA("BasePart") then
			piece.Color, piece.Material = WHITE, Enum.Material.SmoothPlastic
		end
	end
	local camera = make("Camera", { FieldOfView = 30, CFrame = CFrame.lookAt(V(88, 10, -10), V(0, 0, 0)) }, view)
	view.CurrentCamera = camera
	return view
end
function scenes.show3()
	clearDock()
	look((DOCK * CF(-20, 14, -92)).Position, (DOCK * CF(2, 34, 0)).Position, 58, 0)
	rect(0, 0, 1920, 1080, GRADE, 0, 0, 1)
	for i = 0, 15 do
		local ray = rect(960 - 1500, 500 - 34, 3000, 68, hex("#D61F28"), i * 11.25 + 4, 0, 2)
		make("UIGradient", { Transparency = seq({ 0, 0 }, { 0.42, 0.2 }, { 0.5, 1 }, { 0.58, 0.2 }, { 1, 0 }) }, ray)
	end
	dots(-20, 620, 50, 13, 40, 2, 38, INK, 3)
	local top = dots(-20, -40, 50, 7, 40, 34, 2, hex("#FF8A7D"), 3)
	top.Name = "Top"
	local behind = big(words("12", 960, 60, 100, CREAM, loud, 4, -8, "Center"), 900)
	behind.TextTransparency = 0.12
	outline(CREAM, Vector2.new(-18, 16), 5)
	outline(INK, Vector2.new(0, 0), 6)
	rect(-120, 60, 1000, 104, INK, -8, 0, 7)
	big(words("WHAT'S IN IT?", 96, 40, 100, YELLOW, loud, 8, -8), 84)
	band(948, 0, INK, CREAM, "RAILGUN", 84)
	skip(CREAM, plainFace)
end
function scenes.show4()
	clearDock()
	lens(0.55, 24, 1.15)
	local at = (DOCK * CF(8, 52, -6)).Position
	backdrop("FORBIDDEN", CF(0, 60, 46) * A(0, 0, rad(5)), 236, 62, GRADE, INK)
	local own = weapon(CFrame.lookAlong(at, V(1, 0.1, -0.42).Unit) * A(0, 0, rad(-6)))
	make("Highlight", { FillTransparency = 1, OutlineColor = CREAM, OutlineTransparency = 0, DepthMode = Enum.HighlightDepthMode.Occluded, Adornee = own }, own)
	crate(DOCK * CF(8, 1, 6) * A(0, rad(18), 0), 3.4, 1, 6)
	showLight(V(-86, 148, -50), V(0, 20, 10), YELLOW, 60)
	showLight(V(86, 148, -50), V(16, 20, 10), GRADE, 60)
	light(at + V(-14, 18, -34), hex("#FFF6DC"), 6, 80)
	light(at + V(26, -8, -20), GRADE, 5, 50)
	look((DOCK * CF(-14, 34, -84)).Position, (DOCK * CF(4, 47, 0)).Position, 56, rad(-4))
	dots(1420, 700, 14, 10, 40, 2, 38, YELLOW, 3, -4)
	onAir()
	rect(-60, 806, 1010, 150, INK, -4, 0, 6)
	rect(-60, 948, 860, 16, YELLOW, -4, 0, 7)
	big(words("EVENT HORIZON", 74, 806, 100, WHITE, loud, 8, -4), 104)
	rect(92, 744, 470, 56, YELLOW, -4, 0, 7)
	words("FORBIDDEN RAILGUN", 112, 748, 38, INK, loud, 8, -4)
	bars(110, 985, 44, 16, 9, GRADE, 8, -4)
end

-- ---------- run
local function clear()
	step = nil
	for i = #undo, 1, -1 do
		pcall(undo[i])
	end
	undo = {}
	if folder then
		folder:Destroy()
	end
	if gui then
		gui:Destroy()
	end
	for _, it in Lighting:GetChildren() do
		if it.Name == "FilmFx" then
			it:Destroy()
		end
	end
end
local function run()
	local name = workspace:GetAttribute("Still")
	clear()
	if not scenes[name] then
		return
	end
	random = Random.new(7)
	pcall(function()
		StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.All, false)
		StarterGui:SetCore("TopbarEnabled", false)
	end)
	for _, other in player.PlayerGui:GetChildren() do
		if other:IsA("ScreenGui") then
			other.Enabled = false
		end
	end
	folder = make("Folder", { Name = "Still" }, workspace)
	gui = make("ScreenGui", { Name = "StillGui", IgnoreGuiInset = true, DisplayOrder = 999, ResetOnSpawn = false }, player.PlayerGui)
	page = make("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(1920, 1080), BackgroundTransparency = 1 }, gui)
	local view = workspace.CurrentCamera.ViewportSize
	make("UIScale", { Scale = math.max(view.X / 1920, view.Y / 1080) }, page)
	local ok, problem = xpcall(scenes[name], debug.traceback)
	if not ok then
		warn("STILL failed", name, problem)
	end
	task.wait(3)
	workspace:SetAttribute("StillReady", name)
	print("STILL ready", name)
end
workspace:GetAttributeChangedSignal("Still"):Connect(function()
	task.spawn(run)
end)
Run:BindToRenderStep("Still", Enum.RenderPriority.Last.Value, function()
	if step then
		step()
	end
end)
print("STILL loaded")
