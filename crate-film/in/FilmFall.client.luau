--!nonstrict
-- LOCAL COPY ONLY. First shot of the Kingpin film built in Roblox: the crate burns through the sky. On the client, set the attribute
-- "FilmTest" on workspace. It answers with "FilmReady" = the same words once the picture stands.
--   chart-sky, chart-card, chart-gui   a color chart, to measure how Roblox changes the colors of the sky and of cards
--   still <look> <seconds>             one frozen moment, such as "still A 1.2"
--   play <look>                        1 second black, two shots in 3.65 seconds, 1 second black. Prints the frame rate
--   off                                gives everything back
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local Players = game:GetService("Players")
local Content = game:GetService("ContentProvider")
local Cases = require(script.Parent:WaitForChild("CrateModels"))
local camera = workspace.CurrentCamera
local V, CF, A, hex = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromHex
local TEST = "rbxasset://crate-film/"
local BASE = V(0, 8000, 0)
local ACROSS, DOWN = 3, 6
-- The shots: how long, how many pictures of fire and clouds, where the black sun stands and how large it is
local SHOTS = {
	{ name = "fall", at = 0, lasts = 2.4, cells = 72, sun = V(0.16, 0.30, 0.94).Unit, radius = 0.040 },
	{ name = "punch", at = 2.4, lasts = 1.25, cells = 36, sun = V(0.1, 0.9, 0.32).Unit, radius = 0.055 },
}
local LASTS, TOT = 3.65, 0.56

-- the lamps. Each is: where (seen from the crate's foot), color, brightness, range. "fire" takes the color of the fire
local LOOKS = {
	A = { ambient = "14142A", outdoor = "20244A", sun = 1.6, shift = "8F7CFF", spec = 1, diff = 0.5, exposure = 0, bloom = { 0.5, 24, 1.1 },
		lamps = { { V(-6, -26, -26), "fire", 5, 60 }, { V(30, 24, -40), "9FA8FF", 1.6, 60 } } },
	B = { ambient = "14142A", outdoor = "20244A", sun = 3, shift = "8F7CFF", spec = 1, diff = 0.5, exposure = 0, bloom = { 0.5, 24, 1.1 },
		lamps = { { V(-6, -26, -26), "fire", 10, 60 }, { V(34, 30, -34), "FFD9A0", 3, 60 }, { V(-34, 20, -30), "9FA8FF", 3, 60 } } },
	C = { ambient = "2A2A48", outdoor = "343A6A", sun = 4, shift = "8F7CFF", spec = 1, diff = 1, exposure = 0.3, bloom = { 0.7, 32, 1 },
		lamps = { { V(-6, -26, -26), "fire", 14, 60 }, { V(34, 30, -34), "FFD9A0", 6, 60 }, { V(-34, 20, -30), "9FA8FF", 5, 60 } } },
	D = { ambient = "2A2A48", outdoor = "343A6A", sun = 2, shift = "FFB870", spec = 1, diff = 1, exposure = 0, bloom = { 0.4, 24, 1.3 },
		lamps = { { V(0, -20, -34), "fire", 20, 60 }, { V(20, 40, -36), "FFE2B8", 10, 60 }, { V(-38, 10, -24), "7F6BFF", 8, 60 }, { V(0, 30, 40), "fire", 8, 60 } } },
}

local function mix(a, b, t) return a + (b - a) * t end
local function clamp(x) return math.clamp(x, 0, 1) end
local function io(x) x = clamp(x); return x * x * (3 - 2 * x) end
local function eo(x, p) return 1 - (1 - clamp(x)) ^ p end
local function step01(t, at, w) return io((t - at) / w) end

local undo, step = {}, nil
local function make(class, props, parent)
	local it = Instance.new(class)
	for key, value in props do it[key] = value end
	it.Parent = parent
	return it
end
local function set(item, key, value)
	local was = item[key]
	table.insert(undo, function() item[key] = was end)
	item[key] = value
end
local function clear()
	step = nil
	for i = #undo, 1, -1 do pcall(undo[i]) end
	table.clear(undo)
end
local function hourOf(way)
	local clock, latitude, best, hour, tilt = Lighting.ClockTime, Lighting.GeographicLatitude, -math.huge, 9, 0
	for one = 6.4, 17.6, 0.2 do for other = -80, 80, 5 do
		Lighting.ClockTime, Lighting.GeographicLatitude = one, other
		local close = Lighting:GetSunDirection():Dot(way)
		if close > best then best, hour, tilt = close, one, other end
	end end
	Lighting.ClockTime, Lighting.GeographicLatitude = clock, latitude
	return hour, tilt
end

local function stage(sides)
	local folder = make("Folder", { Name = "FilmFall" }, workspace)
	table.insert(undo, function() folder:Destroy() end)
	local parked = {}
	for _, item in Lighting:GetChildren() do
		if item:IsA("Sky") or item:IsA("Atmosphere") or item:IsA("PostEffect") then table.insert(parked, item); item.Parent = nil end
	end
	table.insert(undo, function() for _, item in parked do item.Parent = Lighting end end)
	local clouds = workspace.Terrain:FindFirstChildOfClass("Clouds")
	if clouds then set(clouds, "Enabled", false) end
	local sky = make("Sky", { Name = "FilmSky", StarCount = 0, CelestialBodiesShown = false }, nil)
	for _, side in { "Bk", "Dn", "Ft", "Lf", "Rt", "Up" } do sky["Skybox" .. side] = sides(side) end
	sky.Parent = Lighting
	table.insert(undo, function() sky:Destroy() end)
	set(Lighting, "FogEnd", 1e7)
	set(camera, "CameraType", Enum.CameraType.Scriptable)
	set(camera, "FieldOfView", 50)
	local gui = make("ScreenGui", { Name = "FilmFall", IgnoreGuiInset = true, DisplayOrder = 1000, ResetOnSpawn = false, ZIndexBehavior = Enum.ZIndexBehavior.Global }, Players.LocalPlayer.PlayerGui)
	table.insert(undo, function() gui:Destroy() end)
	-- everything else on the screen goes away for the test
	for _, other in Players.LocalPlayer.PlayerGui:GetChildren() do if other:IsA("ScreenGui") and other ~= gui and other.Enabled then set(other, "Enabled", false) end end
	return folder, gui
end
local function card(folder, image, bright)
	local wall = make("Part", { Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false, Transparency = 1, Size = V(100, 100, 0.2) }, folder)
	local surface = make("SurfaceGui", { Face = Enum.NormalId.Back, LightInfluence = 0, Brightness = bright, MaxDistance = 1e6, SizingMode = Enum.SurfaceGuiSizingMode.FixedSize, CanvasSize = Vector2.new(1024, 1024) }, wall)
	local picture = make("ImageLabel", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Image = image }, surface)
	return wall, picture, surface
end

local function chart(kind)
	local folder, gui = stage(function() return TEST .. "chart.png" end)
	set(Lighting, "ExposureCompensation", 0)
	set(Lighting, "ClockTime", 0)
	camera.CFrame = CF(BASE)
	camera.FieldOfView = 90
	if kind == "chart-card" then
		for i, bright in { 1, 2 } do
			local wall = card(folder, TEST .. "chart.png", bright)
			wall.CFrame = CF(BASE + V(i * 90 - 135, 0, -90)); wall.Size = V(85, 85, 0.2)
		end
	elseif kind == "chart-gui" then
		make("ImageLabel", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.9, 0.9), SizeConstraint = Enum.SizeConstraint.RelativeYY, BackgroundTransparency = 1, Image = TEST .. "chart.png" }, gui)
	end
end

local FIRE_COLD, FIRE_HOT = hex("DFE8FF"), hex("FF2D2D")
local function fall(name)
	local look = LOOKS[name]
	local folder, gui = stage(function(side) return TEST .. "side-" .. side .. ".png" end)
	local hours = {}
	for i, shot in SHOTS do hours[i] = { hourOf(shot.sun) } end
	local hour, tilt = hours[1][1], hours[1][2]
	for key, value in { ClockTime = hour, GeographicLatitude = tilt, Brightness = look.sun, Ambient = hex(look.ambient), OutdoorAmbient = hex(look.outdoor), ColorShift_Top = hex(look.shift), EnvironmentSpecularScale = look.spec, EnvironmentDiffuseScale = look.diff, ExposureCompensation = look.exposure } do set(Lighting, key, value) end
	local bloom = make("BloomEffect", { Intensity = look.bloom[1], Size = look.bloom[2], Threshold = look.bloom[3] }, Lighting)
	table.insert(undo, function() bloom:Destroy() end)
	local crate, lid = Cases.create("Kingpin")
	crate.Parent = folder
	crate:ScaleTo(3)
	for _, part in crate:GetDescendants() do if part:IsA("BasePart") and part.Name == "Cracks" then part.Color = hex("FFC460"); part.Material = Enum.Material.Neon end end
	local lamps = {}
	for i, one in look.lamps do
		local holder = make("Part", { Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Transparency = 1, Size = V(1, 1, 1) }, folder)
		local lamp = make("PointLight", { Brightness = one[3], Range = one[4], Color = if one[2] == "fire" then FIRE_COLD else hex(one[2]), Shadows = false }, holder)
		lamps[i] = { holder, lamp, one }
	end
	-- the black sun: two pictures of its rays that breathe against each other
	local suns = {}
	for i = 1, 2 do
		local wall, picture = card(folder, TEST .. `corona-{i}.png`, 1)
		suns[i] = { wall, picture }
	end
	-- fire and clouds, 30 pictures a second, in front of the crate. Its outline is cut out where it covers them
	local high = camera.ViewportSize.Y
	local wide = math.max(high * 678 / 308, camera.ViewportSize.X)
	local plates = {}
	for number, shot in SHOTS do
		for i = 1, math.ceil(shot.cells / ACROSS / DOWN) do
			table.insert(plates, { number, i, make("ImageLabel", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), BackgroundTransparency = 1, Image = TEST .. `{shot.name}-{i}.png`, ImageRectSize = Vector2.new(678, 308), ZIndex = 2 }, gui) })
		end
	end
	make("ImageLabel", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Image = TEST .. "vignette.png", ZIndex = 5 }, gui)
	local white = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = 6 }, gui)
	local black = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(), BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = 9 }, gui)
	-- how the crate stands when it falls along `way`: its trail runs away from it
	local function lean(way, turn)
		way = way.Unit
		return CFrame.fromAxisAngle(V(0, 1, 0):Cross(way).Unit, math.acos(way.Y)) * A(0, turn, 0)
	end
	local function look(ex, ey, ez, tx, ty, tz, field, roll)
		camera.FieldOfView = field
		camera.CFrame = CFrame.lookAt(BASE + V(ex, ey, ez), BASE + V(tx, ty, tz)) * A(0, 0, roll)
	end
	local pose = {
		fall = function(t, l)
			local u = eo(t / l, 1.4)
			look(mix(34, 66, u), mix(-2, -26, u), mix(-128, -150, u), mix(16, 20, u), 12, 0, mix(50, 48, u), mix(0.05, -0.03, io(t / l)))
			crate:PivotTo(CF(BASE) * lean(V(0.42, 0.90, 0.34), 0.5 + t * 0.16))
			return step01(t, TOT, 0.12), 0.7 * math.max(0, 1 - math.max(t - TOT, 0) / 0.5)
		end,
		punch = function(t, l)
			local k = t / l
			look(0, 0, 0, mix(100, 88, k), 900, 330, 60, mix(0.02, 0.07, k))
			crate:PivotTo(CF(BASE + V(130, 1750, 560):Lerp(V(34, 40, 60), k ^ 1.25)) * lean(V(96, 1710, 500), 0.8 + t * 0.3))
			return 1, 0.4
		end,
	}
	local last
	local function draw(now)
		black.BackgroundTransparency = if now < 0 or now >= LASTS then 0 else 1
		now = math.clamp(now, 0, LASTS - 1e-3)
		local number = if now >= SHOTS[2].at then 2 else 1
		local shot = SHOTS[number]
		local t = now - shot.at
		if last ~= number then
			last = number
			Lighting.ClockTime, Lighting.GeographicLatitude = hours[number][1], hours[number][2]
		end
		local hot, burst = pose[shot.name](t, shot.lasts)
		local fire = FIRE_COLD:Lerp(FIRE_HOT, hot)
		local flicker = 1 + 0.18 * math.noise(t * 14, 3) + burst * hot
		local foot = crate:GetPivot().Position
		for _, lamp in lamps do
			lamp[1].Position = foot + lamp[3][1]
			if lamp[3][2] == "fire" then lamp[2].Color = fire; lamp[2].Brightness = lamp[3][3] * flicker end
		end
		local eye = camera.CFrame.Position
		for i, sun in suns do
			local at = eye + shot.sun * (3000 + i)
			sun[1].Size = V(1, 1, 0.0001) * (2 * 9 * shot.radius * 3000)
			sun[1].CFrame = CFrame.lookAt(at, eye) * A(0, math.pi, 0) * A(0, 0, (i * 2 - 3) * 0.012 * now)
			sun[2].ImageTransparency = if i == 1 then 0 else 0.5 - 0.5 * math.sin(now * 2.1)
		end
		local cell = math.clamp(t / shot.lasts * shot.cells // 1, 0, shot.cells - 1)
		for _, one in plates do
			local plate = one[3]
			local mine = one[1] == number and cell // (ACROSS * DOWN) + 1 == one[2]
			-- a sheet that waits is one dot in the corner, so it stays loaded
			plate.Size = if mine then UDim2.fromOffset(wide, wide * 308 / 678) else UDim2.fromOffset(1, 1)
			plate.Position = if mine then UDim2.fromScale(0.5, 0.5) else UDim2.fromScale(0, 0)
			if mine then
				local own = cell % (ACROSS * DOWN)
				plate.ImageRectOffset = Vector2.new(own % ACROSS * 682 + 2, own // ACROSS * 341 + 2)
			end
		end
		white.BackgroundTransparency = 1 - 0.10 * (if number > 1 or t < TOT then 0 else math.max(0, 1 - (t - TOT) / 0.12) ^ 2)
	end
	return draw
end

RunService.PreRender:Connect(function(delta) if step then step(delta) end end)
local function go()
	local words = workspace:GetAttribute("FilmTest")
	if type(words) ~= "string" then return end
	workspace:SetAttribute("FilmReady", nil)
	clear()
	local parts = words:split(" ")
	if parts[1]:find("chart") then
		chart(parts[1])
		task.wait(4)
	elseif parts[1] == "still" then
		local draw = fall(parts[2])
		local t = tonumber(parts[3])
		step = function() draw(t) end
		task.wait(4)
	elseif parts[1] == "play" then
		local draw = fall(parts[2])
		step = function() draw(0) end
		task.wait(5)
		workspace:SetAttribute("FilmReady", "rolling")
		local start, count, worst = os.clock() + 1, 0, 0
		step = function(delta)
			local t = os.clock() - start
			if t >= 0 and t < LASTS then count += 1; worst = math.max(worst, delta) end
			draw(t)
		end
		task.wait(LASTS + 2.2)
		print(`FILM {words}: {math.round(count / LASTS)} pictures a second, slowest {math.round(worst * 1000)} ms, screen {camera.ViewportSize}`)
	end
	workspace:SetAttribute("FilmReady", words)
end
workspace:GetAttributeChangedSignal("FilmTest"):Connect(go)
print("FILM test ready")
