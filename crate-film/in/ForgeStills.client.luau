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
local function scrap(at, size, hot, casts, only)
	local pick
	repeat
		pick = scrapKinds()[random:NextInteger(1, #kinds)]
	until not only or only[pick.name]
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
	for _, it in Lighting:GetChildren() do
		if it:IsA("SunRaysEffect") then
			set(it, "Enabled", false)
		end
	end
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
	panel(frame * CF(0, 0, -30), wide * 0.95, wide * 0.95, "glow.png", VIOLET, 0.62, 1)
	panel(frame * CF(0, 0, -20), wide * 0.55, wide * 0.55, "glow.png", ROSE, 0.7, 1)
	panel(frame, wide, wide / 2, "hole.png", WHITE, 0, bright or 1.5)
	panel(frame * CF(-wide * 0.125, -wide * 0.03, 20), wide * 0.6, wide * 0.3, "flare.png", HONEY, 0.45, 1, -13)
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
		local size = deep * random:NextNumber() ^ 2 * 0.0045 + deep * 0.0008
		sprite(at, size * 3, OWN .. "glow.png", if i % 4 == 0 then HONEY elseif i % 4 == 1 then ROSE else LILAC, 0)
	end
end
local PIECES = { "SiegeLeg", "MilitaryCannon", "ColossusFist", "SiegeFlak", "WarlordReverseLeg", "ColossusShield", "SiegeQuadLeg", "MilitaryFlak", "SiegeMissile", "ColossusCannon", "WarlordRailgun", "SiegeThruster", "MilitaryLeg", "ColossusMachineGun" }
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
local SHARDS = { SheetA = true, SheetB = true, Girder = true, Lump = true }
local function rubble(view, target, count, near, far, keepOut)
	for i = 1, count do
		local deep = near + random:NextNumber() ^ 1.4 * (far - near)
		local x, y = random:NextNumber(-1, 1), random:NextNumber(-0.62, 0.62)
		if not keepOut or math.abs(x) > keepOut or math.abs(y) > keepOut * 0.7 or deep > 140 then
			local at = (view * CF(x * deep, y * deep, -deep)).Position
			local it = scrap(at, deep * random:NextNumber(0.006, 0.026), 0, false, SHARDS)
			it.Color = it.Color:Lerp(hex("#241B38"), 0.6)
			if i % 5 == 0 then
				trail(at, at + (target - at).Unit * deep * 0.5, deep * 0.02, if i % 2 == 0 then LILAC else HONEY, 0.4)
			end
		end
	end
end

function scenes.world1()
	local view = space()
	lens(0.4, 34, 1.2, nil, 0.1, 58, 60, hex("#FFFAFF"), 0.12, 0.04)
	local target = hole(view, 1400, 0.16, 0.15, 2040, 1.15)
	local at = (view * CF(3, -1.5, -54)).Position
	local own = weapon(CFrame.lookAlong(at, (view.LookVector * -0.58 + view.RightVector + V(0, 0.2, 0)).Unit) * A(0, 0, rad(12)))
	print("STILL weapon", own:GetExtentsSize())
	wrecks(view, target, {
		{ -78, 36, 130, 0.4, 1.2, 0.5 }, { 104, -40, 150, 2.1, 0.4, 0.9 }, { -120, -22, 210, 0.3, 2.4, 0.2 }, { -46, 86, 220, 1.4, 0.2, 2.2 },
		{ 190, 26, 270, 0.6, 2.8, 1.1 }, { -170, 60, 300, 2.6, 1.9, 0.4 }, { 150, -110, 310, 1.1, 0.7, 2.4 }, { 30, 170, 380, 0.2, 1.4, 1.7 },
		{ -260, -60, 420, 1.9, 0.3, 0.8 }, { 250, 150, 460, 0.8, 2.2, 1.2 }, { -120, 190, 520, 2.4, 1.1, 0.3 }, { 330, -70, 560, 0.5, 0.9, 2.6 },
	})
	rubble(view, target, 170, 60, 620, 0.4)
	for i = 1, 7 do
		local deep = random:NextNumber(300, 700)
		gas((view * CF(random:NextNumber(-0.8, 0.8) * deep, random:NextNumber(-0.6, -0.3) * deep, -deep)).Position, deep * random:NextNumber(0.5, 0.9), if i % 3 == 0 then ROSE else VIOLET, random:NextNumber(0.82, 0.92))
	end
	dots3(view, 130, 0.8, 40, 500)
	-- Light: a cool key from the front, the hole's own gold from behind, and violet from below.
	for _, side in { { V(20, 24, -26), hex("#F2F4FF"), 4 }, { V(-16, 8, -26), hex("#BFA8FF"), 3 }, { V(26, 18, -80), HONEY, 14 }, { V(-22, 16, -84), ROSE, 9 }, { V(6, -26, -50), VIOLET, 7 } } do
		light((view * CF(side[1])).Position, side[2], side[3], 60)
	end
	look(view.Position, (view * CF(0, 0, -100)).Position, 46, rad(0))
	fade(rect(0, 640, 1920, 440, hex("#05030B"), 0, 0, 1), 1, 0.15, 90)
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
	lens(0.45, 40, 1.15, nil, nil, nil, nil, hex("#FFFAFF"), 0.14, 0.04)
	local target = hole(view, 1150, 0, 0.09, 2040, 1.25)
	local at = (view * CF(2, -8, -84)).Position
	weapon(CFrame.lookAlong(at, (view.RightVector + V(0, 0.23, 0)).Unit), true)
	rubble(view, target, 150, 110, 760, 0.3)
	wrecks(view, target, {
		{ -150, 60, 220, 0.4, 1.2, 0.5 }, { 150, 84, 260, 2.1, 0.4, 0.9 }, { 170, -70, 240, 0.3, 2.4, 0.2 }, { -170, -76, 250, 1.4, 0.2, 2.2 },
		{ -290, 20, 420, 0.6, 2.8, 1.1 }, { 320, 40, 460, 2.6, 1.9, 0.4 }, { -120, 210, 430, 1.1, 0.7, 2.4 }, { 90, -210, 440, 0.2, 1.4, 1.7 },
		{ 240, 220, 560, 1.9, 0.3, 0.8 }, { -330, -190, 600, 0.8, 2.2, 1.2 },
	})
	for i = 1, 6 do
		local deep = random:NextNumber(300, 700)
		gas((view * CF(random:NextNumber(-0.9, 0.9) * deep, random:NextNumber(-0.6, -0.35) * deep, -deep)).Position, deep * random:NextNumber(0.5, 1), if i % 3 == 0 then ROSE else VIOLET, random:NextNumber(0.8, 0.9))
	end
	dots3(view, 120, 0.9, 40, 600)
	look(view.Position, (view * CF(0, 0, -100)).Position, 54, rad(0))
	skip(CREAM, face("Montserrat", "SemiBold"))
end


-- ==================== the crate falls through the dome
local ICY, MOONLIGHT, NAVY = hex("#80CCD9"), hex("#A9C4FF"), hex("#0A1226")
local GROUND_Y = 8000
local stageFrame, moonWay = nil, nil
-- The light of the moon and the painted sky that belongs to it. Everything on the stage is said in `stageFrame`: x is right, y is up, and
-- -z looks toward the moon.
local function moonlit(name, high)
	for _, old in { "YardSky", "YardAir", "YardGrade" } do
		local it = Lighting:FindFirstChild(old)
		if it then
			it:Destroy()
		end
	end
	local clouds = workspace.Terrain:FindFirstChild("YardClouds")
	if clouds then
		clouds.Enabled = false
	end
	for _, it in Lighting:GetChildren() do
		if it:IsA("SunRaysEffect") or it:IsA("BloomEffect") then
			set(it, "Enabled", false)
		end
	end
	for key, value in {
		ClockTime = 7.95, GeographicLatitude = 0, Ambient = hex("#1B2542"), OutdoorAmbient = hex("#26345C"), Brightness = 2.6, ColorShift_Top = hex("#3C5CB0"),
		ExposureCompensation = 0, EnvironmentSpecularScale = 1, EnvironmentDiffuseScale = 0.5,
	} do
		set(Lighting, key, value)
	end
	moonWay = Lighting:GetSunDirection()
	-- On the painting the moon hangs this far to the right of the middle.
	local way = (A(0, math.atan2(0.42, 1), 0) * flat(moonWay)).Unit
	local sides = { Name = "FilmFx", StarCount = 0, CelestialBodiesShown = false }
	for _, side in { "Bk", "Dn", "Ft", "Lf", "Rt", "Up" } do
		sides["Skybox" .. side] = `{OWN}{name}-{side}.png`
	end
	local own = make("Sky", sides, Lighting)
	local _, turn = CFrame.lookAlong(V(0, 0, 0), way):ToOrientation()
	own.SkyboxOrientation = V(0, math.deg(turn), 0)
	stageFrame = CFrame.lookAlong(V(0, high or GROUND_Y, 0), way)
	print("STILL moon", moonWay, "turn", math.deg(turn))
	return stageFrame
end
local function haze(density, color)
	make("Atmosphere", { Name = "FilmFx", Density = density, Offset = 0, Color = color or hex("#1C2A52"), Decay = hex("#2A2036"), Glare = 0, Haze = 0 }, Lighting)
end
local function grade(tint, contrast, saturation)
	make("ColorCorrectionEffect", { Name = "FilmFx", TintColor = tint, Contrast = contrast, Saturation = saturation }, Lighting)
end
local function bloom(strength, size, threshold)
	make("BloomEffect", { Name = "FilmFx", Intensity = strength, Size = size, Threshold = threshold }, Lighting)
end
local function focus(distance, room, far, near)
	make("DepthOfFieldEffect", { Name = "FilmFx", FarIntensity = far, NearIntensity = near, FocusDistance = distance, InFocusRadius = room }, Lighting)
end
local function on(x, y, z)
	return (stageFrame * CF(x, y, z)).Position
end

-- How high the ground of the stage is: a hollow in the yard with heaps around it, and the crater in its middle.
local hasCrater = true
local function high(x, z)
	local far, a = math.sqrt(x * x + z * z), math.atan2(x, -z)
	local y = 9 * math.noise(x / 170, z / 170, 3) + 4 * math.noise(x / 52, z / 52, 8) + 1.6 * math.noise(x / 17, z / 17, 1)
	local front = 0.5 + 0.5 * math.cos(a)
	y += (24 + 62 * front) * math.exp(-((far - 370) / 105) ^ 2) * (0.85 + 0.5 * math.noise(math.sin(a) * 2.2, math.cos(a) * 2.2, 5))
	if hasCrater then
		local jag = 1 + 0.14 * math.noise(math.sin(a) * 3, math.cos(a) * 3, 9)
		local q = far / (62 * jag)
		if q < 1 then
			y = y * q * q - 25 * (1 - q ^ 2.4)
		end
		y += (12 + 5 * math.noise(math.sin(a) * 6, math.cos(a) * 6, 2)) * math.exp(-((far / jag - 72) / 13) ^ 2)
		y += 4 * math.max(0, math.noise(math.sin(a) * 9, math.cos(a) * 9, 4)) * math.exp(-math.max(far - 72, 0) / 70)
	end
	return y
end
local grounds = {}
local function writeGround()
	-- The arena's own ground. This device alone sees what it writes here.
	local at = ground(V(1000, 0, 800))
	local mats = workspace.Terrain:ReadVoxels(Region3.new(at - V(8, 12, 8), at + V(8, 4, 8)):ExpandToGrid(4), 4)
	local count, most = {}, Enum.Material.Ground
	for _, sheet in mats do
		if typeof(sheet) == "table" then
			for _, row in sheet do
				for _, cell in row do
					if cell ~= Enum.Material.Air then
						count[cell] = (count[cell] or 0) + 1
						if count[cell] > (count[most] or 0) then
							most = cell
						end
					end
				end
			end
		end
	end
	local HALF, CHUNK, LOW, TOP = 512, 64, -48, 128
	local layers = (TOP - LOW) / 4
	for cx = -HALF, HALF - 1, CHUNK * 4 do
		for cz = -HALF, HALF - 1, CHUNK * 4 do
			local stuff, full = table.create(CHUNK), table.create(CHUNK)
			for i = 1, CHUNK do
				stuff[i], full[i] = table.create(layers), table.create(layers)
				for j = 1, layers do
					stuff[i][j], full[i][j] = table.create(CHUNK, most), table.create(CHUNK, 0)
				end
				for k = 1, CHUNK do
					local own = stageFrame:PointToObjectSpace(V(cx + (i - 0.5) * 4, GROUND_Y, cz + (k - 0.5) * 4))
					local y = high(own.X, own.Z)
					for j = 1, layers do
						local fill = math.clamp((y - (LOW + (j - 1) * 4)) / 4, 0, 1)
						full[i][j][k] = fill
						if fill == 0 then
							stuff[i][j][k] = Enum.Material.Air
							for above = j + 1, layers do
								stuff[i][above][k] = Enum.Material.Air
							end
							break
						end
					end
				end
			end
			local corner = V(cx, GROUND_Y + LOW, cz)
			workspace.Terrain:WriteVoxels(Region3.new(corner, corner + V(CHUNK * 4, TOP - LOW, CHUNK * 4)), 4, stuff, full)
		end
		task.wait()
	end
	print("STILL ground", most.Name)
end
local function stand(x, z, up)
	return on(x, high(x, z) + (up or 0), z)
end

local function wall()
	-- The ring around the arena, far away: walls with the airlocks' windows, and floodlights on top.
	for i = 0, 21 do
		local a = i / 22 * math.pi * 2 + 0.07
		local frame = stageFrame * A(0, a, 0) * CF(0, 0, -1500)
		local tall = 330 + (i * 37 % 5) * 26
		block(V(440, tall, 60), frame * CF(0, tall / 2 - 40, 0), hex("#10151F"), Enum.Material.Metal)
		block(V(70, tall + 90, 90), frame * CF(210, tall / 2, 0), hex("#0C1018"), Enum.Material.Metal)
		for w = -1, 1 do
			block(V(84, 60, 4), frame * CF(w * 130, tall * 0.55, 31), ICY, Enum.Material.Neon, 0.35)
		end
		local lampAt = (frame * CF(210, tall + 70, 40)).Position
		sprite(lampAt, 130, OWN .. "glow.png", hex("#CFE4FF"), 0.35)
		sprite(lampAt, 26, OWN .. "glow.png", WHITE, 0)
	end
end
local hit, hitFrame = nil, nil
local function dome(isBroken, color)
	local old = yard:FindFirstChild("Dome")
	if not old then
		print("STILL no dome")
		return
	end
	local copy = old:Clone()
	local move = (stageFrame * CF(0, -60, -500)) * CF(yard:GetAttribute("Middle") or V(0, 0, 0)):Inverse()
	local way, best, least = (stageFrame:VectorToWorldSpace(V(-0.36, 0.40, -0.84))).Unit, nil, -1
	for _, piece in copy:GetChildren() do
		piece.CFrame = move * piece.CFrame
		piece.CanCollide, piece.CanQuery = false, false
		if piece.Name == "Rib" then
			piece.Transparency = 0.45
		else
			local close = (piece.Position - stageFrame.Position).Unit:Dot(way)
			if close > least then
				best, least = piece, close
			end
		end
	end
	copy.Parent = folder
	hit = best.Position
	hitFrame = CFrame.lookAt(hit, stageFrame.Position) * A(0, math.pi, 0)
	print("STILL dome hit", stageFrame:PointToObjectSpace(hit), best.Size)
	if isBroken then
		panel(hitFrame * CF(0, 0, 4), 1200, 1200, "gap.png", ICY, 0.1, 1.6)
		panel(hitFrame * CF(0, 0, 8), 1200, 1200, "broken.png", color, 0, 2.4)
		panel(hitFrame * CF(0, 0, -30), 1500, 1500, "glow.png", color, 0.62, 1)
	end
end
local function heaps(count, near, far, big, ex, ez)
	for i = 1, count do
		local a, d = random:NextNumber(0, 6.28), near + random:NextNumber() ^ 0.8 * (far - near)
		local x, z = math.sin(a) * d, -math.cos(a) * d
		local size = random:NextNumber(0.3, 1) ^ 2 * big
		-- Nothing right in front of the camera, or between it and the crater.
		local q = math.clamp(1 - (x * ex + z * ez) / (ex * ex + ez * ez), 0, 1)
		local gap = math.sqrt((x - ex * (1 - q)) ^ 2 + (z - ez * (1 - q)) ^ 2)
		if gap < 24 + size * 0.7 + 40 * (1 - q) then
			continue
		end
		local it = scrap(stand(x, z, size * 0.1), size, 0, true)
		it.Color = it.Color:Lerp(hex("#4A5266"), 0.35)
	end
	for i, it in { { -88, -40 }, { 104, -64 }, { -128, 62 }, { 96, 92 }, { -52, -118 }, { 150, 8 }, { -170, -30 }, { 40, -150 } } do
		local ok, body = pcall(PartBlock.create, PIECES[(i - 1) % #PIECES + 1], 1, CF(stand(it[1], it[2], 5)) * A(random:NextNumber(-0.5, 0.5), i * 1.3, random:NextNumber(-1.4, 1.4)))
		if ok and body then
			body.Anchored = true
			body.Parent = folder
		end
	end
	local landmarks = yard.Arena:FindFirstChild("Landmarks")
	for i, it in { { "Crane1", -520, -600, 0.6 }, { "Crane4", 620, -700, 2.4 }, { "Crane2", -260, -1050, 1.6 } } do
		local model = landmarks and landmarks:FindFirstChild(it[1])
		if model then
			local copy = model:Clone()
			local base = copy.Slab.CFrame
			local to = stageFrame * CF(it[2], 30, it[3]) * A(0, it[4], 0)
			for _, piece in copy:GetDescendants() do
				if piece:IsA("BasePart") then
					piece.CFrame = to * base:ToObjectSpace(piece.CFrame)
					piece.CanCollide, piece.CanQuery = false, false
				end
			end
			copy.Parent = folder
		end
	end
end
local function billow(at, size, color, clear, glow)
	local _, holder = spot(at)
	local it = make("ParticleEmitter", {
		Texture = OWN .. "dust.png", FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2, FlipbookMode = Enum.ParticleFlipbookMode.Random, FlipbookFramerate = NumberRange.new(0), FlipbookStartRandom = true,
		Rate = 0, Lifetime = NumberRange.new(20), Speed = NumberRange.new(0), Size = NumberSequence.new(size), Color = ColorSequence.new(color), Transparency = NumberSequence.new(clear),
		Rotation = NumberRange.new(random:NextNumber(-25, 25)), LightEmission = glow or 0, LightInfluence = 0, LockedToPart = true,
	}, holder)
	it:Emit(1)
end
local function shine(at, size, color, clear)
	sprite(at, size, OWN .. "glow.png", color, clear or 0)
end
-- A cone of light from a lamp.
local function cone(a, b, wide, color, clear)
	local from, to = spot(a), spot(b)
	make("Beam", {
		Attachment0 = from, Attachment1 = to, Width0 = wide, Width1 = wide, Texture = OWN .. "cone.png", TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0, Color = ColorSequence.new(color),
		Transparency = NumberSequence.new(clear), LightEmission = 1, LightInfluence = 0, FaceCamera = true, Segments = 1,
	}, from.Parent)
end
-- The burning air around the crate. `tip` is its front and `way` where it falls.
local function burning(tip, way, eye, long, color)
	local side = way:Cross(eye - tip).Unit
	local frame = CFrame.fromMatrix(tip - way * long * 0.385, way, -side, (way:Cross(-side)).Unit)
	if frame.LookVector:Dot(eye - tip) > 0 then
		frame = CFrame.fromMatrix(frame.Position, way, side, way:Cross(side).Unit)
	end
	panel(frame * CF(0, 0, -6), long * 1.25, long * 0.62, "burn.png", color, 0.25, 1.5)
	panel(frame, long, long * 0.5, "burn.png", color:Lerp(HOT, 0.22), 0.1, 1.5)
	panel(frame * CF(long * 0.07, 0, 6), long * 0.72, long * 0.27, "burn.png", HOT, 0.5, 1.4)
	shine(tip, long * 0.7, color, 0.7)
	shine(tip, long * 0.2, HOT, 0.5)
end
local function pilots(places)
	local ok, FilmMechs = pcall(function()
		return require(script.Parent:WaitForChild("FilmMechs", 5))
	end)
	if not ok then
		print("STILL no FilmMechs", FilmMechs)
		return {}
	end
	local list, made = {}, {}
	for i = 1, 3 do
		table.insert(list, (workspace.Mechs:WaitForChild(`Hero{i}`, 10)))
	end
	local own = #list
	print("STILL mechs", own, #list)
	for i, at in places do
		local mech = list[(i - 1) % math.max(#list, 1) + 1]
		local frame = CF(stand(at[1], at[2])) * stageFrame.Rotation * A(0, at[3], 0)
		local actor = mech and FilmMechs.stage(mech, frame)
		if actor then
			table.insert(made, actor)
			table.insert(undo, actor.destroy)
			local walked = 0
			local link = Run.PreRender:Connect(function(seconds)
				-- It walks on the spot it is photographed on: a few steps forward from behind it, then it stands.
				walked = math.min(walked + seconds * 30, at[4] or 0)
				actor.place(frame * CF(0, 0, (at[4] or 0) - walked))
			end)
			table.insert(undo, function()
				link:Disconnect()
			end)
			print("STILL mech", i, actor.height)
			if at[5] then
				-- Its lamps look down into the crater.
				local lampAt = (frame * CF(at[5], actor.height * 0.72, -10)).Position
				cone(lampAt, lampAt + (on(0, 0, 0) - lampAt).Unit * 170, 70, hex("#DCE9FF"), 0.35)
				shine(lampAt, 22, hex("#EAF2FF"), 0)
				shine(lampAt, 70, hex("#A9C4FF"), 0.55)
			end
		end
	end
	return made
end
-- The column of light and smoke over the crater, up to the hole.
local function column(color, tall)
	local foot = on(0, -20, 0)
	cone(foot, foot + V(0, tall, 0), 260, color, 0.25)
	cone(foot, foot + V(0, tall * 0.6, 0), 120, HOT, 0.5)
	shine(on(0, -8, 0), 190, color, 0.35)
	shine(on(0, -12, 0), 80, HOT, 0.35)
	for i = 1, 14 do
		local a = i * 2.4
		light(on(math.cos(a) * 34, -6 + (i % 3) * 8, math.sin(a) * 34), color, 5, 60)
	end
end

local function smokeTrail(color)
	-- What the crate left behind on its way down from the dome.
	local from, to = hit, on(0, 0, 0)
	for i = 1, 26 do
		local q = i / 26
		local wind = V(random:NextNumber(-1, 1), random:NextNumber(-1, 1), random:NextNumber(-1, 1)) * 26 * (1 - q * 0.6)
		billow(from:Lerp(to, q) + wind, 210 - 130 * q, hex("#53607F"):Lerp(color, 0.25 + 0.4 * q), 0.35 + 0.1 * (1 - q))
	end
	trail(from, to, 40, color, 0.2)
end

-- 1. High over the clouds.
function scenes.drop1()
	local f = moonlit("high", 30000)
	bloom(0.4, 30, 1.35)
	grade(hex("#E4EAFF"), 0.24, 0.14)
	set(Lighting, "ExposureCompensation", -0.25)
	local eye = f.Position
	local at = (f * CF(16, -8, -118)).Position
	local way = (f:VectorToWorldSpace(V(0.80, -0.56, 0.22))).Unit
	local body = CFrame.lookAlong(at, f.LookVector) * A(rad(-24), rad(28), rad(-26))
	crate(body * CF(0, -22, 0) * A(0, math.pi, 0), 4.1, 0, 6)
	burning(at + way * 34, way, eye, 300, GRADE)
	for i = 1, 46 do
		local spotAt = at + f:VectorToWorldSpace(V(random:NextNumber(-170, 130), random:NextNumber(-70, 100), random:NextNumber(-110, 60)))
		trail(spotAt - way * random:NextNumber(20, 70), spotAt, random:NextNumber(0.5, 1.6), heat(random:NextNumber(0.4, 1)), 0.1)
	end
	for i = 1, 14 do
		billow(at - way * (110 + i * 26) + V(0, random:NextNumber(-12, 12), 0), 50 + i * 9, hex("#3B3548"):Lerp(GRADE, 0.3), 0.3 + i * 0.03)
	end
	light(at + way * 34 + (eye - at).Unit * 26, GRADE, 12, 60)
	light(at + way * 10 + (eye - at).Unit * 40, hex("#FF9A70"), 5, 60)
	light(at - way * 10 + (eye - at).Unit * 34 + V(0, 34, 0), MOONLIGHT, 4, 60)
	look(eye, (f * CF(0, 0, -100)).Position, 50, rad(-5))
	skip(CREAM, face("Montserrat", "SemiBold"))
end
-- 2. Through the dome.
function scenes.drop2()
	local f = moonlit("night")
	bloom(0.5, 36, 1.15)
	grade(hex("#F1F5FF"), 0.14, 0.1)
	dome(false)
	local inward = (hitFrame * CF(0, 0, 1)).Position - hit
	local up = hitFrame.UpVector
	local right = hitFrame.RightVector
	local eye = hit + inward * 330 - up * 120 + right * 215
	panel(hitFrame * CF(0, 0, 4), 780, 780, "gap.png", ICY:Lerp(WHITE, 0.2), 0, 2)
	panel(hitFrame * CF(0, 0, 8), 780, 780, "broken.png", GRADE, 0, 2.6)
	panel(hitFrame * CF(0, 0, 2), 900, 900, "ring.png", ICY, 0.35, 1.4)
	shine(hit - inward * 60, 420, GRADE, 0.45)
	local way = (inward * 0.72 - up * 0.42 - right * 0.42).Unit
	local at = hit + way * 165
	crate(CFrame.lookAlong(at, -(eye - at).Unit) * A(rad(22), rad(-26), rad(20)) * CF(0, -22, 0) * A(0, math.pi, 0), 4.2, 0, 6)
	burning(at + way * 36, way, eye, 330, GRADE)
	for i = 1, 60 do
		local a, d = random:NextNumber(0, 6.28), 78 + random:NextNumber(0, 26)
		local from = hit + (right * math.cos(a) + up * math.sin(a)) * d
		trail(from, from + (from - hit).Unit * random:NextNumber(20, 90) + inward * random:NextNumber(40, 170), random:NextNumber(0.8, 2.6), if i % 3 == 0 then ICY else heat(random:NextNumber(0.5, 1)), 0.1)
	end
	-- Pieces of the shield, on their way down.
	for i = 1, 210 do
		local a, d = random:NextNumber(0, 6.28), 60 + random:NextNumber() ^ 1.4 * 200
		local spotAt = hit + (right * math.cos(a) + up * math.sin(a)) * d + inward * random:NextNumber(4, 230)
		if (spotAt - eye).Magnitude > 90 and (spotAt - at).Magnitude > 46 then
			local size = random:NextNumber(2, 9)
			local tone = if random:NextNumber() < 0.4 then GRADE:Lerp(WHITE, 0.15) else ICY
			local shard = block(V(0.4, size, size * random:NextNumber(0.4, 1.1)), CF(spotAt) * A(random:NextNumber(0, 6.28), random:NextNumber(0, 6.28), 0), tone, Enum.Material.Neon, random:NextNumber(0.1, 0.65))
			shard.Shape = Enum.PartType.Wedge
		end
	end
	light(at + (eye - at).Unit * 40, hex("#FFB08A"), 8, 60)
	light(at + way * 34, GRADE, 12, 60)
	look(eye, hit + inward * 60 - up * 40 - right * 20, 60, rad(7))
	skip(CREAM, face("Montserrat", "SemiBold"))
end
local function yardSet(isBroken)
	moonlit("night")
	haze(0.17)
	writeGround()
	dome(isBroken, GRADE)
	wall()
end
-- 3. It hits the ground.
function scenes.drop3()
	yardSet(true)
	heaps(260, 110, 480, 40, -40, 262)
	bloom(0.6, 40, 1.15)
	grade(hex("#E6EDFF"), 0.24, 0.12)
	column(GRADE, 700)
	smokeTrail(GRADE)
	shine(on(0, 22, 0), 520, GRADE, 0.3)
	shine(on(0, 26, 0), 250, HOT, 0.1)
	shine(on(0, 26, 0), 120, WHITE, 0)
	sprite(on(0, 26, 0), 560, OWN .. "flare.png", HOT, 0.1)
	for i, it in { { 330, 0, HOT }, { 560, 0.15, GRADE }, { 860, 0.5, hex("#FFB08A") } } do
		panel(CFrame.fromMatrix(on(0, 20 + i * 3, 0), stageFrame.RightVector, stageFrame.LookVector), it[1], it[1], "ring.png", it[3], it[2], 2)
	end
	-- Dust thrown up like a crown, lit from inside.
	for ring = 1, 3 do
		for i = 1, 20 do
			local a = i / 20 * 6.28 + ring
			local d = 56 + ring * 34 + random:NextNumber(-8, 8)
			billow(stand(math.sin(a) * d, -math.cos(a) * d, 6 + (4 - ring) * 14), 46 + ring * 14, hex("#6E6B80"):Lerp(GRADE, 0.75 - ring * 0.2), 0.34 + ring * 0.1)
		end
	end
	for i = 1, 170 do
		local a, d, y = random:NextNumber(0, 6.28), random:NextNumber(20, 200), random:NextNumber(16, 170)
		local out = on(math.sin(a) * d, y, -math.cos(a) * d)
		if i % 3 == 0 then
			scrap(out, random:NextNumber(4, 17), 0)
		end
		local way = (out - on(0, -30, 0)).Unit
		trail(out - way * random:NextNumber(30, 110), out, random:NextNumber(1, 4.5), heat(random:NextNumber(0.5, 1)), 0)
	end
	for i = 1, 10 do
		local a = i / 10 * 6.28
		light(stand(math.sin(a) * 110, -math.cos(a) * 110, 34), hex("#FF9A78"), 8, 60)
	end
	look(stand(-40, 262, 44), on(-4, 92, 0), 62, rad(-4))
	skip(CREAM, face("Montserrat", "SemiBold"))
end
-- 4. The pilots walk out to see what it was.
function scenes.drop4()
	yardSet(true)
	heaps(300, 100, 480, 36, -84, 236)
	bloom(0.5, 38, 1.2)
	grade(hex("#E6EDFF"), 0.24, 0.1)
	column(GRADE, 700)
	smokeTrail(GRADE)
	shine(on(0, 10, 0), 260, GRADE, 0.45)
	pilots({ { 58, 104, 0.35, 135 }, { -118, -150, math.pi - 0.55, 135, 24 }, { 54, -205, math.pi + 0.2, 135, 30 } })
	for i = 1, 26 do
		local a = i / 26 * 6.28
		local d = random:NextNumber(50, 150)
		billow(stand(math.sin(a) * d, -math.cos(a) * d, 4), random:NextNumber(40, 84), hex("#4A5478"):Lerp(GRADE, math.clamp(0.8 - d / 170, 0.05, 0.7)), random:NextNumber(0.5, 0.75))
	end
	for i = 1, 110 do
		shine(on(random:NextNumber(-120, 120), random:NextNumber(0, 170), random:NextNumber(-120, 130)), random:NextNumber(0.8, 2.4), heat(random:NextNumber(0.5, 1)), 0)
	end
	-- The glow of the crater on the front of the mech, and the moon on its side.
	for _, y in { 24, 64, 100 } do
		light(stand(18, 54, y), GRADE, 9, 60)
		light(stand(66, 44, y), hex("#FF8A6A"), 7, 60)
		light(stand(0, 150, y), hex("#8FB0FF"), 3, 60)
	end
	look(stand(-84, 236, 14), on(2, 62, 0), 58, rad(-3))
	skip(CREAM, face("Montserrat", "SemiBold"))
end
local function crater()
	column(GRADE, 900)
	smokeTrail(GRADE)
	crate(CF(on(0, -22, -8)) * stageFrame.Rotation * A(rad(-9), rad(-20), rad(8)) * A(0, math.pi, 0), 3, 0.9, 6)
	for i = 1, 20 do
		local a = i / 20 * 6.28
		local d = random:NextNumber(20, 95)
		billow(stand(math.sin(a) * d, -math.cos(a) * d, 2), random:NextNumber(30, 62), hex("#4A5478"):Lerp(GRADE, math.clamp(0.85 - d / 110, 0.05, 0.75)), random:NextNumber(0.55, 0.78))
	end
end
-- 5. Something floats in the smoke.
function scenes.drop5()
	yardSet(true)
	heaps(300, 90, 480, 36, -30, 176)
	bloom(0.6, 40, 1.15)
	grade(hex("#E6EDFF"), 0.24, 0.1)
	crater()
	pilots({ { 96, 84, 0.75, 0 }, { -124, -104, math.pi - 0.8, 0, 24 }, { 92, -170, math.pi + 0.5, 0, 30 } })
	shine(on(0, 46, -30), 250, GRADE, 0.25)
	shine(on(0, 46, -26), 150, HOT, 0.1)
	sprite(on(0, 46, -28), 330, OWN .. "flare.png", HOT, 0.35)
	weapon(CFrame.lookAlong(on(0, 46, 0), (stageFrame.RightVector + V(0, 0.16, 0)).Unit), true)
	for _, y in { 24, 64, 100 } do
		light(stand(48, 54, y), GRADE, 8, 60)
		light(stand(54, 110, y), hex("#8FB0FF"), 3, 60)
	end
	look(stand(-30, 176, 50), on(6, 38, 0), 46, rad(-2))
	skip(CREAM, face("Montserrat", "SemiBold"))
end
-- 6. There it is.
function scenes.drop6()
	yardSet(true)
	heaps(300, 90, 480, 36, 0, 62)
	bloom(0.42, 36, 1.25)
	grade(hex("#EEF2FF"), 0.22, 0.1)
	focus(64, 60, 0.1, 0.3)
	crater()
	pilots({ { -92, -78, math.pi - 0.85, 0, 0 }, { 108, -96, math.pi + 0.85, 0, 0 }, { 14, -230, math.pi, 0, 0 } })
	local at = on(3, 60, 0)
	shine(on(0, 60, -40), 230, GRADE, 0.5)
	panel(CFrame.fromMatrix(on(-8, 60, -34), stageFrame.RightVector, V(0, 1, 0)), 190, 190, "ring.png", GRADE:Lerp(HOT, 0.3), 0.25, 1.8)
	weapon(CFrame.lookAlong(at, (stageFrame.RightVector + stageFrame.LookVector * -0.5 + V(0, 0.2, 0)).Unit) * A(0, 0, rad(10)))
	for i = 1, 70 do
		shine(on(random:NextNumber(-70, 70), random:NextNumber(10, 110), random:NextNumber(-80, 30)), random:NextNumber(0.4, 1.4), heat(random:NextNumber(0.5, 1)), 0)
	end
	for _, side in { { V(20, 66, 30), hex("#F2F4FF"), 4 }, { V(-18, 50, 30), hex("#B9C8FF"), 3 }, { V(24, 56, -28), hex("#FFC9A8"), 10 }, { V(-26, 52, -30), GRADE, 9 }, { V(6, 14, 8), GRADE, 7 } } do
		light(on(side[1].X, side[1].Y + 20, side[1].Z), side[2], side[3], 60)
	end
	-- The mechs around it catch the light of the crater from below and the moon from above.
	for _, x in { -1, 1 } do
		light(on(x * 62, 26, -52), GRADE, 7, 60)
		light(on(x * 66, 96, -40), hex("#A9C4FF"), 4, 60)
	end
	look(on(0, 50, 62), on(0, 52, 0), 50, rad(0))
	fade(rect(0, 640, 1920, 440, hex("#04060E"), 0, 0, 1), 1, 0.12, 90)
	local line = make("ImageLabel", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(960, 968), Size = UDim2.fromOffset(1500, 300), BackgroundTransparency = 1, Image = OWN .. "flare.png", ImageColor3 = hex("#FF8A9A"), ZIndex = 3 }, page)
	line.ImageTransparency = 0.25
	words("F O R B I D D E N", 960, 802, 28, hex("#FF6B6B"), face("Montserrat", "Bold"), 4, 0, "Center")
	big(words("N U L L   L A N C E", 960, 842, 100, WHITE, face("Montserrat", "Light"), 4, 0, "Center"), 104)
	words("EVENT HORIZON", 960, 992, 24, hex("#CDB6FF"), face("Montserrat", "SemiBold"), 4, 0, "Center")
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
	workspace.Terrain:FillRegion(Region3.new(V(-512, 7952, -512), V(512, 8128, 512)), 4, Enum.Material.Air)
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
