--!nonstrict
-- LOCAL COPY ONLY. Sets up one still picture of a theme for the crate openings. Set workspace attribute "Still" on the client to
-- sheet or forge1..3. It answers with attribute "StillReady" = the same name after about 3 seconds.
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

-- ==================== the pictures that every Roblox client has
local PICTURES = {
	"forcefield_glow_main", "forcefield_vortex_main", "explosion01_core_main", "explosion01_implosion_main", "explosion01_shockwave_main",
	"explosion01_smoke_main", "explosion01_core_color", "fire_main", "fire_sparks_main", "smoke_main", "sparkles_main", "common_alpha_brushes",
}
function scenes.sheet()
	rect(0, 0, 1920, 1080, hex("#202028"), 0, 0, 1)
	for i, name in PICTURES do
		local x, y = ((i - 1) % 6) * 316 + 20, ((i - 1) // 6) * 500 + 40
		for j, color in { WHITE, GRADE } do
			local back = rect(x, y + (j - 1) * 215, 210, 210, if j == 1 then INK else hex("#5A6A70"), 0, 0, 2)
			make("ImageLabel", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Image = `rbxasset://textures/particles/{name}.dds`, ImageColor3 = color, ZIndex = 3 }, back)
		end
		words(name, x, y + 432, 20, WHITE, face("Montserrat", "Bold"), 4)
	end
end


-- ==================== the junkyard forges it
local PIC = "rbxasset://textures/particles/"
local GLOW, VORTEX, SHOCK, FIRE = PIC .. "forcefield_glow_main.dds", PIC .. "forcefield_vortex_main.dds", PIC .. "explosion01_shockwave_main.dds", PIC .. "fire_main.dds"
local EMBER, MOLTEN, HOT = hex("#FF5A2A"), hex("#FFB04A"), hex("#FFF3DC")
-- How metal looks by how hot it is, from 0 to 1.
local function heat(q)
	if q < 0.4 then
		return hex("#5A0F0A"):Lerp(GRADE, q / 0.4)
	elseif q < 0.75 then
		return GRADE:Lerp(MOLTEN, (q - 0.4) / 0.35)
	end
	return MOLTEN:Lerp(HOT, (q - 0.75) / 0.25)
end
local function night()
	sky("night")
	set(Lighting, "Ambient", hex("#2A3150"))
	set(Lighting, "OutdoorAmbient", hex("#3B466E"))
	set(Lighting, "Brightness", 2)
	set(Lighting, "ExposureCompensation", 0)
	local air_ = Lighting:FindFirstChild("YardAir")
	if air_ then
		air_.Color, air_.Decay, air_.Density, air_.Haze, air_.Glare, air_.Offset = hex("#2C3A66"), hex("#6A2A3A"), 0.34, 1.6, 0, 0
	end
end
-- Real scrap from the yard, one of each kind.
local kinds = nil
local function scrapKinds()
	if kinds then
		return kinds
	end
	kinds = {}
	local seen = {}
	for _, it in yard:GetDescendants() do
		local name = it:IsA("MeshPart") and it:GetAttribute("YardPiece")
		if name and (seen[name] or 0) < 4 then
			seen[name] = (seen[name] or 0) + 1
			table.insert(kinds, { name = name, piece = it })
		end
	end
	local list = {}
	for name, count in seen do
		table.insert(list, name .. "=" .. count)
	end
	print("STILL scrap", table.concat(list, " "))
	return kinds
end
local function scrap(at, size, hot, casts)
	local pick = scrapKinds()[random:NextInteger(1, #kinds)]
	local it = pick.piece:Clone()
	it:ClearAllChildren()
	for _, skin in pick.piece:GetChildren() do
		if skin:IsA("SurfaceAppearance") and hot <= 0 then
			skin:Clone().Parent = it
		end
	end
	local long = math.max(it.Size.X, it.Size.Y, it.Size.Z)
	it.Size *= size / long
	it.Anchored, it.CanCollide, it.CanQuery, it.CanTouch, it.CastShadow = true, false, false, false, casts or false
	it.CFrame = CF(at) * A(random:NextNumber(0, 6.28), random:NextNumber(0, 6.28), random:NextNumber(0, 6.28))
	if hot > 0 then
		it.Material, it.Color = Enum.Material.Neon, heat(hot)
	end
	it.Parent = folder
	return it
end
-- A soft streak of light, thick in its middle and gone at its ends.
local function streak(a, b, wide, color, clear, curve0, curve1)
	local from, to = spot(a), spot(b)
	return make("Beam", {
		Attachment0 = from, Attachment1 = to, Width0 = wide, Width1 = wide, Texture = GLOW, TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0,
		Color = ColorSequence.new(color), Transparency = NumberSequence.new(clear), LightEmission = 1, LightInfluence = 0, FaceCamera = true, Segments = 20,
		CurveSize0 = curve0 or 0, CurveSize1 = curve1 or 0,
	}, from.Parent)
end
-- One picture that hangs in the air and looks at the camera.
local function sprite(at, size, picture, color, clear, turn, glow, stretch)
	local _, holder = spot(at)
	local it = make("ParticleEmitter", {
		Texture = picture, Rate = 0, Lifetime = NumberRange.new(60), Speed = NumberRange.new(0), Size = NumberSequence.new(size), Color = ColorSequence.new(color),
		Transparency = NumberSequence.new(clear), Rotation = NumberRange.new(turn or random:NextNumber(0, 360)), LightEmission = glow or 1, LightInfluence = if glow == 0 then 0.35 else 0,
		Squash = NumberSequence.new(stretch or 0), LockedToPart = true,
	}, holder)
	it:Emit(1)
	return it
end
local function open()
	-- A flat place with scrap around it, not too far from the middle.
	local overlap = OverlapParams.new()
	overlap.FilterType = Enum.RaycastFilterType.Exclude
	overlap.FilterDescendantsInstances = { workspace.Terrain }
	local best, least = nil, math.huge
	for x = -1800, 1800, 200 do
		for z = -1800, 1800, 200 do
			local at = ground(V(x, 0, z))
			local rough = 0
			for a = 0, 7 do
				local side = ground(at + V(math.cos(a * math.pi / 4) * 180, 0, math.sin(a * math.pi / 4) * 180))
				rough = math.max(rough, math.abs(side.Y - at.Y))
			end
			local close, around = #workspace:GetPartBoundsInRadius(at + V(0, 60, 0), 150, overlap), #workspace:GetPartBoundsInRadius(at, 520, overlap)
			local score = rough * 2 + close * 6 - math.min(around, 160) * 0.8
			if score < least then
				best, least = at, score
			end
		end
	end
	print("STILL open", best, least)
	return best
end
local place = nil
local function yardSpot()
	place = place or open()
	return place
end
-- Arms of scrap that wind into the middle. `frame` lies in the plane they turn in.
local function galaxy(frame, arms, each, outer, inner, turns, tall, big, small)
	for arm = 0, arms - 1 do
		for i = 1, each do
			local q = ((i + random:NextNumber()) / each) ^ 0.75
			local far = outer + (inner - outer) * q
			local a = arm / arms * math.pi * 2 + q * turns * math.pi * 2
			local loose = (1 - q) * 0.2 + 0.05
			local off = V(random:NextNumber(-1, 1), random:NextNumber(-1, 1) * tall, random:NextNumber(-1, 1)) * far * loose
			local at = (frame * CF(V(math.cos(a) * far, 0, math.sin(a) * far) + off)).Position
			local hot = math.clamp((q - 0.5) / 0.45 + random:NextNumber(-0.12, 0.12), 0, 1)
			local size = big + (small - big) * q
			scrap(at, size * random:NextNumber(0.5, 1.4), if hot > 0.05 then hot else 0)
			if i % 4 == 0 then
				local a2 = a - (0.35 - q * 0.1)
				local tail = (frame * CF(V(math.cos(a2) * far * 1.05, 0, math.sin(a2) * far * 1.05) + off)).Position
				streak(tail, at, size * 0.7, heat(math.clamp(q * 1.05, 0.25, 1)), 0.25 + (1 - q) * 0.45)
			end
		end
	end
end
local function core(at, size)
	sprite(at, size * 5.5, GLOW, GRADE, 0.45)
	sprite(at, size * 2.6, GLOW, MOLTEN, 0.3)
	sprite(at, size * 1.3, GLOW, HOT, 0)
end
local function serif(name, weight, italic)
	return face(name, weight, italic)
end

-- 1. The yard rises: everything winds up into one white-hot middle.
function scenes.forge1()
	night()
	lens(0.7, 40, 1.1, nil, nil, nil, nil, hex("#F4F2FF"), 0.16, 0.14)
	local home = yardSpot()
	local at = home + V(0, 190, 0)
	local eye = clearEye(at, V(0, 0, -1), 380, 620, 16, 180, { folder })
	local way = flat(at - eye)
	local right = way:Cross(Vector3.yAxis)
	local plane = CFrame.fromMatrix(at, right, (Vector3.yAxis * 0.86 - way * 0.5).Unit) * A(0, 0, rad(-10))
	galaxy(plane, 3, 210, 330, 16, 0.85, 0.35, 26, 5)
	-- What still comes up from the ground.
	for i = 1, 150 do
		local a, q = random:NextNumber(0, 6.28), random:NextNumber()
		local far = 330 - q * 90
		local from = ground(at + V(math.cos(a) * far, 0, math.sin(a) * far))
		scrap(from + V(0, q * (at.Y - from.Y), 0), random:NextNumber(8, 30), 0)
	end
	core(at, 60)
	for i = 1, 5 do
		light(at + V(math.cos(i * 1.257), 0.2, math.sin(i * 1.257)) * 26, if i % 2 == 0 then GRADE else MOLTEN, 10, 60)
	end
	-- Close to the lens, dark and out of focus.
	for _, near in { { -34, -12, 40, 16 }, { 30, 17, 46, 13 }, { 38, -14, 60, 18 }, { -26, 20, 70, 10 } } do
		scrap(eye + way * near[3] + right * near[1] + V(0, near[2] + 8, 0), near[4], 0)
	end
	-- Embers all over.
	for i = 1, 160 do
		local spotAt = at + V(random:NextNumber(-300, 300), random:NextNumber(-170, 170), random:NextNumber(-300, 300))
		sprite(spotAt, random:NextNumber(1.5, 5), GLOW, heat(random:NextNumber(0.4, 1)), 0.1)
	end
	look(eye, at + V(0, -26, 0), 58, rad(-4))
	skip(CREAM, face("Montserrat", "SemiBold"))
end

-- 2. Close: the shape of the part in white heat, while plates lock onto it.
function scenes.forge2()
	night()
	lens(0.6, 34, 1.15, nil, 0.35, 74, 34, hex("#FFF1E8"), 0.2, 0.12)
	local home = yardSpot()
	local at = home + V(0, 190, 0)
	local eye = at + V(-12, -16, 74)
	local frame = CFrame.lookAlong(at, V(1, 0.16, 0.5).Unit) * A(0, 0, rad(-8))
	core(at + V(0, 0, -46), 74)
	local own = weapon(frame, true)
	for _, it in own:GetChildren() do
		if it:IsA("Highlight") then
			it.FillColor, it.FillTransparency, it.OutlineColor, it.OutlineTransparency = hex("#FF8A3C"), 0.12, HOT, 0
		end
	end
	-- Plates that fly in from all sides and glow where they are close.
	for i = 1, 230 do
		local along = random:NextNumber(-25, 25)
		local a = random:NextNumber(0, 6.28)
		local far = 5 + random:NextNumber() ^ 1.7 * 60
		local spotAt = (frame * CF(math.cos(a) * far, math.sin(a) * far, along * (1 + far / 60))).Position
		if (spotAt - eye).Magnitude > 34 then
			local hot = math.clamp(1.05 - far / 30 + random:NextNumber(-0.2, 0.2), 0, 1)
			scrap(spotAt, random:NextNumber(2, 6) * (0.7 + far / 45), hot)
			if i % 3 == 0 then
				local out = (spotAt - (frame * CF(0, 0, along)).Position).Unit
				streak(spotAt + out * (10 + far * 0.7), spotAt, 1 + far / 26, heat(math.clamp(hot + 0.3, 0.3, 1)), 0.25)
			end
		end
	end
	for _, near in { { -26, -13, 26, 11 }, { 22, 14, 24, 9 }, { 25, -11, 30, 8 } } do
		local ahead = (at - eye).Unit
		scrap(eye + ahead * near[3] + ahead:Cross(Vector3.yAxis).Unit * near[1] + V(0, near[2], 0), near[4], 0)
	end
	-- Sparks off every hit.
	for _, hit in { V(0, 2, 16), V(1, -2, -9), V(0, 5, 2) } do
		local point = (frame * CF(hit)).Position
		sprite(point, 22, GLOW, HOT, 0)
		for i = 1, 40 do
			local out = V(random:NextNumber(-1, 1), random:NextNumber(-0.6, 1), random:NextNumber(-1, 1)).Unit
			local far = random:NextNumber(5, 34)
			local a = point + out * far * 0.6
			local b = point + out * far - V(0, far * far * 0.008, 0)
			streak(a, b, random:NextNumber(0.3, 0.9), heat(random:NextNumber(0.6, 1)), 0)
		end
	end
	for _, side in { { V(-30, 22, 30), hex("#7FA4FF"), 5 }, { V(34, 6, 26), MOLTEN, 7 }, { V(0, -26, 16), GRADE, 7 }, { V(-6, 12, -22), HOT, 9 } } do
		light(at + side[1], side[2], side[3], 60)
	end
	look(eye, at + V(1, 0, 0), 50, rad(6))
	skip(CREAM, face("Montserrat", "SemiBold"))
end

-- 3. Done: the heat goes out in one ring, the storm stands still, and there it is.
function scenes.forge3()
	night()
	lens(0.45, 34, 1.3, nil, 0.25, 62, 40, hex("#F6F3FF"), 0.18, 0.14)
	local home = yardSpot()
	local at = home + V(0, 190, 0)
	local eye = at + V(-10, -9, 62)
	local frame = CFrame.lookAlong(at, V(-1, 0.14, 0.42).Unit) * A(0, 0, rad(7))
	local own = weapon(frame)
	-- Behind it: the glow, rings and rays.
	sprite(at + V(0, 0, -120), 330, GLOW, GRADE, 0.35)
	sprite(at + V(0, 0, -110), 170, GLOW, EMBER, 0.35)
	sprite(at + V(4, 2, -100), 80, GLOW, HOT, 0.1)
	sprite(at + V(0, 0, -90), 230, SHOCK, MOLTEN, 0.2)
	local plane = CFrame.fromMatrix(at + V(0, -4, -20), V(1, 0.12, 0).Unit, V(-0.1, 0.94, 0.34).Unit)
	for i = 0, 17 do
		local a0, a1 = i / 18 * math.pi * 2, (i + 1.3) / 18 * math.pi * 2
		streak((plane * CF(math.cos(a0) * 88, 0, math.sin(a0) * 88)).Position, (plane * CF(math.cos(a1) * 88, 0, math.sin(a1) * 88)).Position, 5, if i % 3 == 0 then HOT else MOLTEN, 0.1)
	end
	for i = 0, 13 do
		local a = i / 14 * math.pi * 2 + 0.2
		streak(at + V(math.cos(a) * 24, math.sin(a) * 24, -60), at + V(math.cos(a) * 190, math.sin(a) * 190, -80), 14 + (i % 3) * 9, if i % 2 == 0 then GRADE else EMBER, 0.55)
	end
	-- The storm, blown open and standing still.
	for i = 1, 330 do
		local a = random:NextNumber(0, 6.28)
		local far = 46 + random:NextNumber() ^ 1.3 * 170
		local spotAt = (plane * CF(math.cos(a) * far, random:NextNumber(-1, 1) * (6 + far * 0.2), math.sin(a) * far)).Position
		if (spotAt - eye).Magnitude > 30 and not (spotAt.Z > at.Z + 6 and math.abs(spotAt.X - at.X) < 34 and math.abs(spotAt.Y - at.Y) < 16) then
			local hot = if random:NextNumber() < 0.22 then random:NextNumber(0.2, 0.8) else 0
			scrap(spotAt, random:NextNumber(2, 9) * (0.7 + far / 90), hot)
		end
	end
	for i = 1, 130 do
		sprite(at + V(random:NextNumber(-60, 60), random:NextNumber(-36, 36), random:NextNumber(-50, 36)), random:NextNumber(0.4, 1.7), GLOW, heat(random:NextNumber(0.5, 1)), 0)
	end
	for _, side in { { V(-24, 18, 34), hex("#DDE8FF"), 5 }, { V(30, 10, 22), MOLTEN, 5 }, { V(6, -22, 14), GRADE, 6 }, { V(-30, 4, -20), hex("#8E7BFF"), 8 }, { V(24, 18, -20), HOT, 8 } } do
		light(at + side[1], side[2], side[3], 60)
	end
	look(eye, at + V(0, -4, 0), 50, rad(-3))
	fade(rect(0, 660, 1920, 420, hex("#07060D"), 0, 0, 1), 1, 0.1, 90)
	local caps, thin = face("Montserrat", "Heavy"), face("Montserrat", "Medium")
	words("F O R B I D D E N", 960, 800, 30, GRADE, face("Montserrat", "Bold"), 4, 0, "Center")
	big(words("NULL LANCE", 960, 838, 100, WHITE, caps, 4, 0, "Center"), 124)
	words("RAILGUN   ·   EVENT HORIZON SET", 960, 984, 26, hex("#D9D3E8"), thin, 4, 0, "Center")
	skip(CREAM, face("Montserrat", "SemiBold"))
end


-- ==================== every set has its own world: Event Horizon
-- Pictures that were painted for this test. They lie in Studio's own content folder while it runs, so nothing gets uploaded.
local OWN = "rbxasset://crate-film/"
local VIOLET, LILAC, ROSE, HONEY = hex("#7A3CFF"), hex("#CDB6FF"), hex("#FF5FB0"), hex("#FFC987")
local FAR = V(0, 40000, 0)
-- A picture that stands in the world, as wide and high as it says in studs, and shines by itself.
local function panel(frame, wide, high, image, color, clear, bright, turn)
	local wall = block(V(wide, high, 0.2), frame, WHITE, Enum.Material.SmoothPlastic, 1)
	local surface = make("SurfaceGui", { Face = Enum.NormalId.Back, LightInfluence = 0, Brightness = bright or 1, MaxDistance = 1e6, SizingMode = Enum.SurfaceGuiSizingMode.FixedSize, CanvasSize = Vector2.new(2048, 2048 * high / wide), ClipsDescendants = false }, wall)
	return make("ImageLabel", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Image = OWN .. image, ImageColor3 = color, ImageTransparency = clear or 0, Rotation = turn or 0 }, surface)
end
local function space()
	for _, name in { "YardSky", "YardAir", "YardGrade" } do
		local old = Lighting:FindFirstChild(name)
		if old then
			old:Destroy()
		end
	end
	local clouds = workspace.Terrain:FindFirstChild("YardClouds")
	if clouds then
		clouds.Enabled = false
	end
	set(Lighting, "ClockTime", 6.75)
	set(Lighting, "GeographicLatitude", 0)
	set(Lighting, "Ambient", hex("#2B2348"))
	set(Lighting, "OutdoorAmbient", hex("#3A2F63"))
	set(Lighting, "Brightness", 5)
	set(Lighting, "ColorShift_Top", hex("#FFB27A"))
	set(Lighting, "ExposureCompensation", 0)
	set(Lighting, "EnvironmentSpecularScale", 1)
	set(Lighting, "EnvironmentDiffuseScale", 0.6)
	-- The light comes from the hole, so the hole hangs where the sun stands.
	local sun = Lighting:GetSunDirection()
	local way = flat(sun)
	local _, turn = CFrame.lookAlong(V(0, 0, 0), way):ToOrientation()
	local sides = {}
	for _, side in { "Bk", "Dn", "Ft", "Lf", "Rt", "Up" } do
		sides["Skybox" .. side] = `{OWN}sky-{side}.png`
	end
	sides.Name, sides.StarCount, sides.CelestialBodiesShown = "FilmFx", 0, false
	local own = make("Sky", sides, Lighting)
	pcall(function()
		own.SkyboxOrientation = V(0, math.deg(turn), 0)
	end)
	print("STILL sun", sun, "turn", math.deg(turn))
	return CFrame.lookAlong(FAR, way)
end
-- The black hole, `far` studs away. `right` and `up` say where its middle is, in parts of that distance.
local function hole(view, far, right, up, wide, bright)
	local at = (view * CF(right * far, up * far, -far)).Position
	local frame = CFrame.lookAt(at, view.Position)
	-- Its picture faces the camera: the back of the wall is what the camera sees.
	frame *= A(0, math.pi, 0)
	panel(frame * CF(0, 0, -30), wide * 0.95, wide * 0.95, "glow.png", VIOLET, 0.35, 1)
	panel(frame * CF(0, 0, -20), wide * 0.55, wide * 0.55, "glow.png", ROSE, 0.45, 1)
	panel(frame, wide, wide / 2, "hole.png", WHITE, 0, bright or 1.5)
	panel(frame * CF(-wide * 0.1, -wide * 0.035, 20), wide * 0.9, wide * 0.45, "flare.png", HONEY, 0.15, 2, -13)
	return at, frame
end
local function gas(at, size, color, clear, turn)
	local _, holder = spot(at)
	local it = make("ParticleEmitter", {
		Texture = OWN .. "wisps.png", FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2, FlipbookMode = Enum.ParticleFlipbookMode.Random, FlipbookFramerate = NumberRange.new(0), FlipbookStartRandom = true,
		Rate = 0, Lifetime = NumberRange.new(60), Speed = NumberRange.new(0), Size = NumberSequence.new(size), Color = ColorSequence.new(color), Transparency = NumberSequence.new(clear),
		Rotation = NumberRange.new(turn or random:NextNumber(0, 360)), LightEmission = 0.8, LightInfluence = 0, LockedToPart = true,
	}, holder)
	it:Emit(1)
end
local function trail(a, b, wide, color, clear, bend)
	local from, to = spot(a), spot(b)
	local out = CFrame.lookAt(a, b) * A(0, math.pi / 2, 0)
	from.WorldCFrame, to.WorldCFrame = out, CF(b) * out.Rotation * A(0, 0, bend or 0)
	make("Beam", {
		Attachment0 = from, Attachment1 = to, Width0 = wide * 0.3, Width1 = wide, Texture = OWN .. "streak.png", TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0,
		Color = ColorSequence.new(color), Transparency = NumberSequence.new(clear), LightEmission = 1, LightInfluence = 0, FaceCamera = true, Segments = 30,
		CurveSize0 = if bend then (a - b).Magnitude * 0.3 else 0, CurveSize1 = if bend then (a - b).Magnitude * 0.3 else 0,
	}, from.Parent)
end
local function dots3(view, count, wide, near, far)
	for i = 1, count do
		local deep = near + random:NextNumber() ^ 1.6 * (far - near)
		local at = (view * CF(random:NextNumber(-wide, wide) * deep, random:NextNumber(-wide, wide) * 0.6 * deep, -deep)).Position
		local size = deep * random:NextNumber(0.002, 0.008)
		sprite(at, size * 3, OWN .. "glow.png", if i % 4 == 0 then HONEY elseif i % 4 == 1 then ROSE else LILAC, 0)
	end
end
local PIECES = { "MilitaryCannon", "ColossusFlakFull", "WarlordCannonFull", "RiotFlak", "SiegeCannon", "RiotBlade", "JunkFist", "MilitaryMachineGun", "SiegeFlak" }
-- What is left of other mechs, on its way into the hole.
local function wrecks(view, target, list)
	for i, it in list do
		local at = view * CF(it[1], it[2], -it[3]) * A(it[4], it[5], it[6])
		local ok, body = pcall(PartBlock.create, PIECES[(i - 1) % #PIECES + 1], 1, at)
		if ok and body then
			body.Anchored = true
			body.Parent = folder
			for _, piece in body:GetDescendants() do
				if piece:IsA("BasePart") and piece.Transparency < 1 then
					piece.CastShadow = false
					piece.Color = piece.Color:Lerp(hex("#151022"), 0.55)
				end
			end
			trail(at.Position, at.Position + (target - at.Position).Unit * it[3] * 0.9, 9, if i % 2 == 0 then ROSE else HONEY, 0.35)
		else
			print("STILL no part", PIECES[(i - 1) % #PIECES + 1], body)
		end
	end
end
local function rubble(view, target, count, near, far, keepOut)
	for i = 1, count do
		local deep = near + random:NextNumber() ^ 1.4 * (far - near)
		local x, y = random:NextNumber(-1, 1), random:NextNumber(-0.62, 0.62)
		if not keepOut or math.abs(x) > keepOut or math.abs(y) > keepOut * 0.7 or deep > 140 then
			local at = (view * CF(x * deep, y * deep, -deep)).Position
			local it = scrap(at, deep * random:NextNumber(0.012, 0.05), 0)
			it.Color = it.Color:Lerp(hex("#241B38"), 0.6)
			if i % 5 == 0 then
				trail(at, at + (target - at).Unit * deep * 0.5, deep * 0.02, if i % 2 == 0 then LILAC else HONEY, 0.4)
			end
		end
	end
end

function scenes.world1()
	local view = space()
	lens(0.55, 40, 1.25, nil, 0.12, 66, 60, hex("#FFF7FF"), 0.14, 0.12)
	local target = hole(view, 1400, 0.17, 0.13, 2040, 1.5)
	local at = (view * CF(-5, -3, -60)).Position
	local own = weapon(CFrame.lookAlong(at, (view.LookVector * -0.62 + view.RightVector * -1 + V(0, -0.2, 0)).Unit) * A(0, 0, rad(-10)))
	print("STILL weapon", own:GetExtentsSize())
	wrecks(view, target, {
		{ 74, -34, 120, 0.4, 1.2, 0.5 }, { -92, 48, 170, 2.1, 0.4, 0.9 }, { 30, 64, 210, 0.3, 2.4, 0.2 }, { 120, 30, 250, 1.4, 0.2, 2.2 },
		{ -150, -40, 260, 0.6, 2.8, 1.1 }, { 60, -90, 270, 2.6, 1.9, 0.4 }, { -40, 110, 330, 1.1, 0.7, 2.4 }, { 190, -60, 380, 0.2, 1.4, 1.7 },
	})
	rubble(view, target, 190, 46, 520, 0.42)
	for i = 1, 16 do
		local deep = random:NextNumber(150, 620)
		gas((view * CF(random:NextNumber(-0.8, 0.8) * deep, random:NextNumber(-0.55, 0.3) * deep, -deep)).Position, deep * random:NextNumber(0.4, 0.9), if i % 3 == 0 then ROSE else VIOLET, random:NextNumber(0.55, 0.8))
	end
	dots3(view, 150, 0.8, 40, 400)
	-- Light: a cool key from the front, the hole's own gold from behind, and violet from below.
	for _, side in { { V(-26, 24, -34), hex("#EAF0FF"), 4 }, { V(14, 10, -30), hex("#BFA8FF"), 3 }, { V(20, 16, -84), HONEY, 14 }, { V(-24, 12, -88), ROSE, 12 }, { V(-6, -26, -56), VIOLET, 8 } } do
		light((view * CF(side[1])).Position, side[2], side[3], 60)
	end
	look(view.Position, (view * CF(0, 0, -100)).Position, 46, rad(0))
	fade(rect(0, 640, 1920, 440, hex("#07040F"), 0, 0, 1), 1, 0.25, 90)
	local line = make("ImageLabel", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(960, 968), Size = UDim2.fromOffset(1500, 300), BackgroundTransparency = 1, Image = OWN .. "flare.png", ImageColor3 = hex("#FF8A9A"), ZIndex = 3 }, page)
	line.ImageTransparency = 0.25
	words("F O R B I D D E N", 960, 802, 28, hex("#FF6B6B"), face("Montserrat", "Bold"), 4, 0, "Center")
	big(words("N U L L   L A N C E", 960, 842, 100, WHITE, face("Montserrat", "Light"), 4, 0, "Center"), 104)
	words("EVENT HORIZON", 960, 992, 24, LILAC, face("Montserrat", "SemiBold"), 4, 0, "Center")
	skip(CREAM, face("Montserrat", "SemiBold"))
end
-- Before it: only its outline in front of the light.
function scenes.world2()
	local view = space()
	lens(0.6, 44, 1.2, nil, nil, nil, nil, hex("#FFF7FF"), 0.16, 0.12)
	local target = hole(view, 1300, 0, 0.05, 2040, 1.6)
	local at = (view * CF(-16, -8, -150)).Position
	weapon(CFrame.lookAlong(at, (view.RightVector * -1 + V(0, -0.23, 0)).Unit) * A(0, 0, 0), true)
	rubble(view, target, 220, 40, 700, 0.3)
	wrecks(view, target, {
		{ 58, 26, 110, 0.4, 1.2, 0.5 }, { -80, 40, 150, 2.1, 0.4, 0.9 }, { 96, -44, 170, 0.3, 2.4, 0.2 }, { -70, -40, 120, 1.4, 0.2, 2.2 },
		{ -190, 20, 300, 0.6, 2.8, 1.1 }, { 150, 90, 300, 2.6, 1.9, 0.4 },
	})
	for i = 1, 14 do
		local deep = random:NextNumber(200, 700)
		gas((view * CF(random:NextNumber(-0.9, 0.9) * deep, random:NextNumber(-0.6, -0.1) * deep, -deep)).Position, deep * random:NextNumber(0.4, 1), if i % 3 == 0 then ROSE else VIOLET, random:NextNumber(0.5, 0.8))
	end
	dots3(view, 130, 0.9, 30, 500)
	look(view.Position, (view * CF(0, 0, -100)).Position, 56, rad(0))
	skip(CREAM, face("Montserrat", "SemiBold"))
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
