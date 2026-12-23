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
local function lens(bloom, size, threshold, sunRays, blur, focus, room, tint, contrast, saturation)
	for _, it in Lighting:GetChildren() do
		if it:IsA("BloomEffect") or (sunRays and it:IsA("SunRaysEffect")) then
			set(it, "Enabled", false)
		end
	end
	if tint then
		make("ColorCorrectionEffect", { Name = "FilmFx", TintColor = tint, Contrast = contrast or 0, Saturation = saturation or 0 }, Lighting)
	end
	make("BloomEffect", { Name = "FilmFx", Intensity = bloom, Size = size, Threshold = threshold }, Lighting)
	if sunRays then
		make("SunRaysEffect", { Name = "FilmFx", Intensity = sunRays, Spread = 0.9 }, Lighting)
	end
	if blur then
		make("DepthOfFieldEffect", { Name = "FilmFx", FarIntensity = blur, NearIntensity = blur, FocusDistance = focus, InFocusRadius = room }, Lighting)
	end
end

-- ---------- crate and weapon
local function crate(front, scale, open, glow)
	-- The crates have their front toward +Z, and everything here looks toward -Z.
	local frame = front * A(0, math.pi, 0)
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
	own:SetAttribute("Height", 20)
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
	words("TAP TO SKIP  >>", 1834, 30, 26, color, font, 9, 0, "Right")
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

-- A place on the ground with nothing in the way of the picture. `way` is which way it wants to look, flat.
local function clearEye(target, way, near, far, high, most, skipThese)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = skipThese or {}
	local overlap = OverlapParams.new()
	overlap.FilterDescendantsInstances = { workspace.Terrain, table.unpack(skipThese or {}) }
	local best, least = nil, math.huge
	for turn = 0, most, 5 do
		for _, side in { 1, -1 } do
			for reach = near, far, 20 do
				local back = A(0, rad(turn * side), 0) * -way
				local eye = ground(target + back * reach) + V(0, high, 0)
				local score = turn * 3 + (reach - near) * 0.25 + math.abs(eye.Y - target.Y) * 0.1
				if score < least and #workspace:GetPartBoundsInRadius(eye, 34, overlap) == 0 then
					local clear = true
					for _, off in { V(0, 0, 0), V(0, 40, 0), V(0, -40, 0), way:Cross(Vector3.yAxis) * 70, way:Cross(Vector3.yAxis) * -70 } do
						local to = target + off
						if workspace:Raycast(eye, (to - eye) * 0.92, params) then
							clear = false
							break
						end
					end
					if clear then
						best, least = eye, score
					end
				end
			end
		end
	end
	print("STILL eye", workspace:GetAttribute("Still"), best, least)
	return best or ground(target - way * near) + V(0, high * 3, 0), best ~= nil
end
-- The evening sky of the yard, as gold as it gets.
local function goldenAir()
	local air = Lighting:FindFirstChild("YardAir")
	if air then
		air.Color, air.Decay, air.Density, air.Haze, air.Glare, air.Offset = hex("#FFB36B"), hex("#C2502A"), 0.36, 2.6, 1.2, 0.1
	end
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
	goldenAir()
	lens(0.5, 30, 1.4, 0.2, nil, nil, nil, hex("#FFE6CC"), 0.12, 0.1)
	local c = crane()
	hideWreck(c)
	local right = c.sun:Cross(Vector3.yAxis)
	local body = CFrame.lookAlong(c.hook - V(0, 46, 0), -c.sun) * A(0, rad(24), rad(-4))
	crate(body, 8, 0, 2)
	for _, x in { -40, 40 } do
		for _, z in { -24, 24 } do
			rod((body * CF(x, 62, z)).Position, c.hook + V(0, 78, 0), 2.2, hex("#2A2320"), 0, Enum.Material.Metal)
		end
	end
	local from = clearEye(c.hook - V(0, 30, 0), flat(c.sun), 260, 620, 18, 75, { c.model, folder })
	look(from, c.hook + V(0, -10, 0) + right * -30, 50, rad(-3))
	dust(ground(c.hook + c.sun * 60), 500, SAND, 0.72, 160, c.sun:Cross(Vector3.yAxis) * 6, 14)
	dust(from + c.sun * 90 - V(0, 14, 0), 160, SAND, 0.8, 50, right * 8, 12)
	grit(from + c.sun * 60, 90, GOLD, right * 6, 40)
	-- Its light falls on the ground under it.
	strip(c.hook - V(0, 46, 0), ground(c.hook), 60, 150, GRADE, seq({ 0, 0.55 }, { 1, 1 }), 1)
	skip(CREAM, face("Oswald", "Medium"))
end
function scenes.salvage2()
	sky("sunset")
	goldenAir()
	lens(0.5, 28, 1.5, 0.14, 0.2, 120, 60, hex("#FFE6CC"), 0.12, 0.1)
	local c = crane()
	local right = c.sun:Cross(Vector3.yAxis)
	local at = ground(c.hook - c.sun * 90)
	local frame = CFrame.lookAlong(at - V(0, 3, 0), -c.sun) * A(rad(4), rad(-28), rad(3))
	crate(frame, 6, 0.42, 5)
	look(at - c.sun * 108 + right * 34 + V(0, 20, 0), at + V(0, 34, 0) - right * 6, 46, rad(4))
	light(at - c.sun * 70 + right * 50 + V(0, 40, 0), hex("#FFD9A8"), 1.4, 130)
	light(at + V(0, 50, 0), hex("#FF7A5A"), 3, 70)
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
	goldenAir()
	lens(0.5, 40, 1.4, nil, nil, nil, nil, hex("#FFDDBB"), 0.16, 0.12)
	local c = crane()
	local eye = ground(c.hook - c.sun * 300) + V(0, 96, 0)
	local ahead = (c.sun + V(0, 0.17, 0)).Unit
	-- The sun, as big as it feels. It hangs behind the wall.
	local sun = ball(eye + (c.sun + V(0, 0.2, 0)).Unit * 3900, 2300, hex("#FFA64D"), 0)
	sun.Material = Enum.Material.Neon
	local at = eye + (c.sun + V(0, 0.2, 0)).Unit * 70
	weapon(CFrame.lookAlong(at, c.sun:Cross(Vector3.yAxis)) * A(0, rad(12), rad(9)), true)
	look(eye, eye + (c.sun + V(0, 0.16, 0)).Unit * 100, 44, rad(-2))
	dust(eye + c.sun * 60 - V(0, 26, 0), 150, SAND, 0.7, 44, c.sun:Cross(Vector3.yAxis) * 10, 20)
	grit(at, 60, GOLD, c.sun:Cross(Vector3.yAxis) * 14, 90)
	skip(CREAM, face("Oswald", "Medium"))
end
function scenes.salvage4()
	sky("sunset")
	goldenAir()
	lens(0.5, 26, 1.5, 0.08, 0.15, 60, 40, hex("#FFE6CC"), 0.12, 0.1)
	local c = crane()
	local right = c.sun:Cross(Vector3.yAxis)
	local home = ground(c.hook - c.sun * 90)
	local frame = CFrame.lookAlong(home, -c.sun) * A(0, rad(-28), 0)
	crate(frame + c.sun * 46, 4, 1, 3)
	local at = home + V(0, 84, 0)
	weapon(CFrame.lookAlong(at, (right + c.sun * 0.35).Unit) * A(rad(8), 0, rad(4)))
	look(at - c.sun * 58 - right * 8 + V(0, -10, 0), at + right * -9 + V(0, -5, 0), 48, rad(-3))
	light(at - c.sun * 40 + V(0, 20, 0) - right * 20, hex("#FFD2A0"), 2.4, 70)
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
	lens(0.6, 34, 1.2)
	local hit = (corner(0, 3) + corner(1, 4)) / 2
	hit = V(hit.X, hit.Y, hit.Z)
	stars(420, V(0, 0, 0))
	domeLight(hit, 1500, 0.62)
	local fallen = hit * 0.62 + V(0, 60, 0)
	local eye = clearEye(V(fallen.X, 300, fallen.Z), flat(fallen), 700, 1500, 22, 60, { folder })
	local tail = flat(fallen):Cross(Vector3.yAxis) * 1500 + V(0, 1000, 0)
	strip(fallen + tail, fallen, 4, 80, hex("#FFE7DE"), seq({ 0, 1 }, { 0.6, 0.6 }, { 1, 0 }), 1)
	strip(fallen + tail * 0.9, fallen, 20, 230, GRADE, seq({ 0, 1 }, { 0.5, 0.8 }, { 1, 0.35 }), 1)
	for i = 1, 26 do
		local q = random:NextNumber(0.05, 0.8)
		ball(fallen + tail * q + V(random:NextNumber(-70, 70), random:NextNumber(-70, 70), 0) * (0.3 + q), 14 * (1 - q) + 4, if i % 2 == 0 then GRADE else hex("#FFE7DE"), q * 0.8)
	end
	ball(fallen, 60, hex("#FFF4EE"), 0)
	light(fallen, GRADE, 40, 60)
	glint(fallen, 700, hex("#FFD0C4"))
	look(eye, fallen + flat(fallen):Cross(Vector3.yAxis) * 260 - V(0, 170, 0), 62, rad(3))
	skip(hex("#DDEBFF"), face("Michroma", "Regular"))
end
function scenes.stars2()
	sky("night")
	lens(0.5, 30, 1.3)
	local at = V(0, 520, -300)
	local frame = CFrame.lookAlong(at, V(0, 0, 1)) * A(rad(10), rad(-24), rad(-6))
	stars(420, V(0, 0, 0))
	domeLight(V(-300, 1500, -1900), 1700, 0.5)
	crate(frame, 6, 0.6, 5)
	for turn = 0, 2 do
		local last = nil
		for i = 0, 60 do
			local q = i / 60
			local a = turn * math.pi * 2 / 3 + q * 7
			local out = 8 + q ^ 1.4 * 120
			local spotAt = (frame * CF(0, 44, 0)).Position + V(math.cos(a) * out, q * 190, math.sin(a) * out)
			if last then
				rod(last, spotAt, 0.5 + 1.1 * (1 - q), if turn == 0 then GRADE else ICE, 0.15 + q * 0.75)
			end
			if i % 4 == 0 then
				ball(spotAt, 1.6 + random:NextNumber(0, 1.6), WHITE, 0.05 + q * 0.4)
			end
			last = spotAt
		end
	end
	light(at + V(50, 60, 150), hex("#A9CCFF"), 2.2, 200)
	light(at + V(-120, 10, 90), hex("#6C7BFF"), 2.2, 170)
	light(at + V(0, 70, 0), hex("#FF8A7A"), 3, 80)
	grit(at + V(0, 80, 0), 90, hex("#FFE3DC"), V(0, 10, 0), 150)
	look(at + V(26, -6, 134), at + V(0, 46, 0), 52, rad(-5))
	skip(hex("#DDEBFF"), face("Michroma", "Regular"))
end
function scenes.stars3()
	sky("night")
	lens(0.8, 26, 1.05)
	stars(420, V(0, 0, 0))
	domeLight(V(0, 1300, -2600), 900, 0.22)
	local eye = clearEye(V(0, 560, -1200), V(0, 0, -1), 1100, 1800, 40, 40, { folder })
	local at = V(0, 1120, -1750)
	constellation(CFrame.lookAt(at, eye) * A(0, math.pi, rad(-10)) * CF(0, 0, 0), 38, 1, 74)
	look(eye, at - V(0, 170, 0), 58)
	skip(hex("#DDEBFF"), face("Michroma", "Regular"))
end
function scenes.stars4()
	sky("night")
	lens(0.5, 26, 1.3)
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
	-- Text can't be larger than 100 pixels, so a stud gets few of them.
	local pixels = 120 / high
	local wall = block(V(wide, high, 0.2), DOCK * at, WHITE, Enum.Material.SmoothPlastic, 1)
	local surface = make("SurfaceGui", { Face = Enum.NormalId.Front, LightInfluence = 0, Brightness = 1, SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud, PixelsPerStud = pixels }, wall)
	local label = make("TextLabel", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = text, TextScaled = true, FontFace = loud, TextColor3 = color }, surface)
	make("UIStroke", { Color = stroke, Thickness = 4, LineJoinMode = Enum.LineJoinMode.Miter }, label)
	return surface, label
end
local function onAir()
	-- Corners of the picture, as in a camera.
	for _, x in { 46, 1874 } do
		for _, y in { 84, 1034 } do
			rect(if x < 900 then x else x - 74, y - 4, 74, 8, WHITE, 0, 0, 5)
			rect(x - 4, if y < 500 then y else y - 74, 8, 74, WHITE, 0, 0, 5)
		end
	end
	rect(92, 122, 178, 62, GRADE, 0, 0, 6)
	local dot = rect(112, 142, 22, 22, WHITE, 0, 0, 7)
	make("UICorner", { CornerRadius = UDim.new(1, 0) }, dot)
	words("LIVE", 148, 128, 42, WHITE, loud, 7)
	rect(270, 122, 226, 62, INK, 0, 0, 6)
	words("DOCK 01", 290, 131, 36, YELLOW, loud, 7)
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
	lens(0.35, 22, 1.7)
	local frame = DOCK * CF(0, 34, 0) * A(0, rad(18), rad(2))
	crate(frame, 4.6, 0, 1.5)
	for _, x in { -24, 24 } do
		rod((frame * CF(x, 36, 0)).Position, (DOCK * CF(0, 186, 0)).Position, 1.2, hex("#24262B"), 0, Enum.Material.Metal)
	end
	showLight(V(-86, 148, -70), V(6, 0, 0), YELLOW, 70)
	showLight(V(86, 148, -70), V(-6, 0, 0), GRADE, 70)
	light((DOCK * CF(-50, 90, -110)).Position, hex("#FFF2C0"), 1.1, 170)
	light((DOCK * CF(84, 60, -20)).Position, GRADE, 2, 100)
	look((DOCK * CF(-34, 15, -158)).Position, (DOCK * CF(4, 58, 0)).Position, 54, rad(-5))
	dots(1330, 640, 16, 11, 40, 2, 40, YELLOW, 3, -6)
	rect(1180, 1010, 900, 160, YELLOW, -6, 0, 3)
	onAir()
	band(906, -3, YELLOW, INK, "KINGPIN CRATE", 92)
end
function scenes.show2()
	clearDock()
	lens(0.35, 22, 1.7)
	local frame = DOCK * CF(6, 1, 0) * A(0, rad(-20), 0)
	crate(frame, 4.6, 0.6, 4)
	backdrop("OPEN!", CF(4, 70, 44) * A(0, 0, rad(6)), 210, 92, YELLOW, INK)
	for i = 1, 6 do
		local x = (i - 3.5) * 9
		strip((frame * CF(x, 32, 6)).Position, (frame * CF(x * 3, 96, -8)).Position, 4, 22, if i % 2 == 0 then GRADE else hex("#FFC9BD"), seq({ 0, 0.3 }, { 1, 1 }), 1)
	end
	light((DOCK * CF(-50, 70, -110)).Position, hex("#FFF2C0"), 1.2, 170)
	light((DOCK * CF(84, 40, -30)).Position, GRADE, 2, 100)
	light((DOCK * CF(6, 58, 4)).Position, GRADE, 4, 60)
	look((DOCK * CF(-20, 14, -100)).Position, (DOCK * CF(2, 42, 0)).Position, 60, rad(7))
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
	local strap = rect(-120, 90, 1000, 112, INK, -8, 0, 7)
	big(words("WHAT'S IN IT?", 200, 2, 100, YELLOW, loud, 8, 0, "Left", strap), 84)
	band(948, 0, INK, CREAM, "RAILGUN", 84)
	skip(CREAM, plainFace)
end
function scenes.show4()
	clearDock()
	lens(0.35, 22, 1.7)
	local at = (DOCK * CF(6, 74, -16)).Position
	backdrop("FORBIDDEN", CF(4, 86, 46) * A(0, 0, rad(5)), 250, 56, GRADE, INK)
	local own = weapon(CFrame.lookAlong(at, V(1, 0.1, -0.42).Unit) * A(0, 0, rad(-6)))
	make("Highlight", { FillTransparency = 1, OutlineColor = CREAM, OutlineTransparency = 0, DepthMode = Enum.HighlightDepthMode.Occluded, Adornee = own }, own)
	crate(DOCK * CF(12, 1, 10) * A(0, rad(-18), 0), 3.4, 1, 2)
	showLight(V(-86, 148, -50), V(0, 20, 10), YELLOW, 60)
	showLight(V(86, 148, -50), V(16, 20, 10), GRADE, 60)
	light(at + V(-24, 30, -50), hex("#FFF6DC"), 1.6, 100)
	light(at + V(40, -8, -30), GRADE, 2, 70)
	look((DOCK * CF(-14, 50, -92)).Position, (DOCK * CF(3, 66, 0)).Position, 56, rad(-4))
	dots(1420, 700, 14, 10, 40, 2, 38, YELLOW, 3, -4)
	onAir()
	local slab = rect(-60, 806, 1080, 150, INK, -4, 0, 6)
	rect(0, 150, 900, 16, YELLOW, 0, 0, 7, slab)
	big(words("EVENT HORIZON", 150, 14, 100, WHITE, loud, 8, 0, "Left", slab), 104)
	local tag = rect(150, -62, 470, 56, YELLOW, 0, 0, 7, slab)
	words("FORBIDDEN RAILGUN", 20, 5, 38, INK, loud, 8, 0, "Left", tag)
	for i = 0, 11 do
		rect(150 + i * 53, 182, 44, 16, GRADE, 0, 0, 8, slab)
	end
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
	game:GetService("ProximityPromptService").Enabled = false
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
