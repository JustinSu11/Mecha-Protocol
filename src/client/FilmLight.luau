--!strict
-- The light of a crate film: the sky boxes, the effects, the sun's direction, the values of each shot and the lamps
-- that travel with the crate or the gun. It keeps what Lighting, the clouds and the camera were, and puts them back.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local FilmTracks = require(Shared:WaitForChild("FilmTracks"))
local IndoorLight = require(Shared:WaitForChild("IndoorLight"))
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local KingpinLooks = require(script.Parent:WaitForChild("KingpinLooks"))
local KingpinShots = require(script.Parent:WaitForChild("KingpinShots"))

local FilmLight = {}

local mix = FilmKit.mix
local LOOKS = KingpinLooks.LOOKS
-- The looks with light of their own. The day shot has none here.
local LIT: { [string]: KingpinLooks.Look } = {
	fall = LOOKS.fall,
	yard = LOOKS.yard,
	void = LOOKS.void,
	show = LOOKS.show,
}
-- How far around a shot of the gun its reflections are turned, in degrees.
local TURNED: { [string]: number } = { build = math.deg(-0.25), m1 = 0, m2 = math.deg(0.7) }
-- The color of the yard's lamps at night, and in how many steps they dim: each step touches every lamp.
local NIGHT_LAMPS, LAMP_STEPS = Color3.fromHex("FFB46A"), 12
-- A "fire" lamp turns from white to red this many seconds into the fall.
local FIRE_COLD, FIRE_HOT, FIRE_TURNS = Color3.fromHex("DFE8FF"), Color3.fromHex("FF2D2D"), 0.56

export type Light = {
	-- Call before anything else of a frame, and `finish` at its end.
	begin: () -> (),
	finish: () -> (),
	-- Call when a new shot starts.
	enter: (shot: KingpinShots.Shot, place: CFrame) -> (),
	-- The day shot. `dark` goes from the bright day (0) to the night of the eclipse (1).
	day: (dark: number) -> (),
	-- Every other shot. `levels` is the track of the video's own light.
	shot: (shot: KingpinShots.Shot, levels: FilmTracks.Track, x: number) -> (),
	lamps: (shot: KingpinShots.Shot, around: CFrame, t: number, seconds: number, heat: number) -> (),
}

type Borrowed = { clouds: Clouds?, own: { [Instance]: boolean }, check: () -> (), note: () -> () }

local function isWeather(item: Instance): boolean
	return item:IsA("Sky") or item:IsA("Atmosphere") or item:IsA("PostEffect")
end

-- Keeps what the film changes, takes away the game's own sky and effects, and takes the camera. The server may bring
-- another sky for the arenas meanwhile. `check`, before the film writes anything, keeps that one instead, and `note`
-- remembers what the film wrote. The film's own effects go into `own`.
local function borrow(stage: FilmKit.Stage, camera: Camera): Borrowed
	local undo = stage.undo
	local own: { [Instance]: boolean } = {}
	local parked: { Instance } = {}
	local function park()
		for _, item in Lighting:GetChildren() do
			if isWeather(item) and not own[item] then
				table.insert(parked, item)
				item.Parent = nil
			end
		end
	end
	park()
	table.insert(undo, function()
		for _, item in parked do
			-- One that the server took away meanwhile can't come back.
			pcall(function()
				item.Parent = Lighting
			end)
		end
	end)
	local found = workspace.Terrain:FindFirstChildOfClass("Clouds")
	local clouds = if found and found:IsA("Clouds") then found else nil
	if clouds then
		local enabled = clouds.Enabled
		table.insert(undo, function()
			clouds.Enabled = enabled
		end)
	end
	local clockTime, brightness = Lighting.ClockTime, Lighting.Brightness
	local ambient, outdoor = Lighting.Ambient, Lighting.OutdoorAmbient
	-- No sky changes these.
	local latitude, shift, exposure =
		Lighting.GeographicLatitude, Lighting.ColorShift_Top, Lighting.ExposureCompensation
	local specular, diffuse = Lighting.EnvironmentSpecularScale, Lighting.EnvironmentDiffuseScale
	local shadows, softness = Lighting.GlobalShadows, Lighting.ShadowSoftness
	local fogColor, fogStart, fogEnd = Lighting.FogColor, Lighting.FogStart, Lighting.FogEnd
	table.insert(undo, function()
		Lighting.FogEnd = fogEnd
		Lighting.FogStart = fogStart
		Lighting.FogColor = fogColor
		Lighting.ShadowSoftness = softness
		Lighting.GlobalShadows = shadows
		Lighting.ExposureCompensation = exposure
		Lighting.EnvironmentDiffuseScale = diffuse
		Lighting.EnvironmentSpecularScale = specular
		Lighting.ColorShift_Top = shift
		Lighting.OutdoorAmbient = outdoor
		Lighting.Ambient = ambient
		Lighting.Brightness = brightness
		Lighting.GeographicLatitude = latitude
		Lighting.ClockTime = clockTime
	end)
	-- Without an Atmosphere the old fog works, and it would cover the film's skies. It can't end farther away than this, so
	-- the rest of it is black.
	Lighting.FogColor = Color3.new()
	Lighting.FogStart = 99000
	Lighting.FogEnd = 100000
	local cameraType, fieldOfView = camera.CameraType, camera.FieldOfView
	local place, focus = camera.CFrame, camera.Focus
	table.insert(undo, function()
		camera.Focus = focus
		camera.CFrame = place
		camera.FieldOfView = fieldOfView
		camera.CameraType = cameraType
	end)
	camera.CameraType = Enum.CameraType.Scriptable

	local wroteClock, wroteSun, wroteAmbient, wroteOutdoor = clockTime, brightness, ambient, outdoor
	return {
		clouds = clouds,
		own = own,
		check = function()
			park()
			if Lighting.ClockTime ~= wroteClock then
				clockTime = Lighting.ClockTime
			end
			if Lighting.Brightness ~= wroteSun then
				brightness = Lighting.Brightness
			end
			if Lighting.Ambient ~= wroteAmbient then
				ambient = Lighting.Ambient
			end
			if Lighting.OutdoorAmbient ~= wroteOutdoor then
				outdoor = Lighting.OutdoorAmbient
			end
		end,
		note = function()
			wroteClock, wroteSun = Lighting.ClockTime, Lighting.Brightness
			wroteAmbient, wroteOutdoor = Lighting.Ambient, Lighting.OutdoorAmbient
		end,
	}
end

function FilmLight.new(stage: FilmKit.Stage, camera: Camera): Light
	local kit = stage.kit
	local frame = kit.frame
	local day = kit.day
	local borrowed = borrow(stage, camera)
	local clouds = borrowed.clouds

	local _, yaw = frame:ToOrientation()
	local skies: { [string]: Sky } = {}
	-- What metal reflects. The sky behind a shot is a wall of its own: see FilmSky.
	for _, key in { "gold", "gun" } do
		local sky = Instance.new("Sky")
		sky.Name = "Film-" .. key
		sky.CelestialBodiesShown = false
		sky.StarCount = 0
		local function face(side: string): string
			return kit.picture(`{key}-{side}`)
		end
		sky.SkyboxBk = face("Bk")
		sky.SkyboxDn = face("Dn")
		sky.SkyboxFt = face("Ft")
		sky.SkyboxLf = face("Lf")
		sky.SkyboxRt = face("Rt")
		sky.SkyboxUp = face("Up")
		skies[key] = sky
		borrowed.own[sky] = true
		table.insert(stage.undo, function()
			sky:Destroy()
		end)
	end
	local paint = Instance.new("ColorCorrectionEffect")
	local bloom = Instance.new("BloomEffect")
	local effects: { Instance } = { paint, bloom }
	for _, effect in effects do
		borrowed.own[effect] = true
		effect.Parent = Lighting
		table.insert(stage.undo, function()
			effect:Destroy()
		end)
	end

	-- The yard's own lamps go dim and warm with the dark: its glowing surfaces, its signs and its pieces of neon.
	type Glow = { surface: SurfaceAppearance, strength: number, tint: Color3 }
	local glows: { Glow }, neons: { { part: BasePart, color: Color3 } } = {}, {}
	local signs: { { face: SurfaceGui, brightness: number } } = {}
	local yard = workspace:FindFirstChild("SoloYard")
	local ring = yard and yard:FindFirstChild("HangarRing")
	for _, item in if ring then ring:GetDescendants() else {} do
		if item:IsA("SurfaceAppearance") then
			if item.EmissiveMaskContent.SourceType ~= Enum.ContentSourceType.None then
				table.insert(glows, { surface = item, strength = item.EmissiveStrength, tint = item.EmissiveTint })
			end
		elseif item:IsA("BasePart") and item.Material == Enum.Material.Neon then
			table.insert(neons, { part = item, color = item.Color })
		elseif item:IsA("SurfaceGui") then
			table.insert(signs, { face = item, brightness = item.Brightness })
		end
	end
	local lampStep = LAMP_STEPS
	local function yardLamps(strength: number, dark: number)
		local step = math.round(strength * LAMP_STEPS)
		if step == lampStep then
			return
		end
		lampStep = step
		local isOwn, share = step == LAMP_STEPS, step / LAMP_STEPS
		local tint = Color3.new(1, 1, 1):Lerp(NIGHT_LAMPS, dark)
		for _, one in glows do
			one.surface.EmissiveStrength = one.strength * share
			one.surface.EmissiveTint = if isOwn then one.tint else tint
		end
		for _, one in signs do
			one.face.Brightness = one.brightness * share
		end
		for _, one in neons do
			local own = one.color
			one.part.Color = if isOwn
				then own
				else Color3.new(own.R * tint.R * share, own.G * tint.G * share, own.B * tint.B * share)
		end
	end
	table.insert(stage.undo, function()
		yardLamps(1, 0)
	end)

	-- Lets the sun's light come from `way`.
	local function sunFrom(way: Vector3)
		Lighting.ClockTime, Lighting.GeographicLatitude = IndoorLight.clockFor(way)
	end

	type Held = { holder: Part, light: PointLight, lamp: KingpinLooks.Lamp }
	local held: { Held } = {}
	local heldLook: KingpinLooks.Look? = nil
	local function hang(look: KingpinLooks.Look?)
		if heldLook == look then
			return
		end
		for _, one in held do
			one.holder:Destroy()
		end
		table.clear(held)
		heldLook = look
		if not look then
			return
		end
		for i, lamp in look.lamps do
			local holder = FilmKit.part()
			holder.Transparency = 1
			holder.Size = Vector3.new(1, 1, 1)
			holder.Parent = stage.folder
			local light = Instance.new("PointLight")
			light.Color = if lamp.color == "fire" then Color3.new(1, 1, 1) else Color3.fromHex(lamp.color)
			light.Brightness = lamp.brightness
			light.Range = lamp.range
			light.Parent = holder
			held[i] = { holder = holder, light = light, lamp = lamp }
		end
	end

	return {
		begin = borrowed.check,
		finish = borrowed.note,
		enter = function(shot, place)
			for key, sky in skies do
				sky.Parent = if key == shot.mirror then Lighting else nil
			end
			skies[shot.mirror].SkyboxOrientation = Vector3.new(0, TURNED[shot.name] or math.deg(yaw), 0)
			if clouds then
				clouds.Enabled = false
			end
			local look = LIT[KingpinLooks.LOOK_OF[shot.name]]
			hang(look)
			if look then
				sunFrom(place:VectorToWorldSpace(look.from.Unit))
			else
				sunFrom(frame:VectorToWorldSpace(Vector3.new(0.50, 0.66, -0.56).Unit))
			end
			Lighting.GlobalShadows = true
			Lighting.ShadowSoftness = 0.2
		end,
		day = function(dark)
			local night = LOOKS.yard
			yardLamps(mix(1, night.glow, dark), dark)
			paint.Contrast = mix(day.grade.contrast, 0, dark)
			paint.Saturation = mix(day.grade.saturation, 0, dark)
			paint.TintColor = day.grade.tint:Lerp(Color3.new(1, 1, 1), dark)
			bloom.Intensity = mix(0.3, night.bloom.intensity, dark)
			bloom.Size = 30
			bloom.Threshold = mix(1.6, night.bloom.threshold, dark)
			Lighting.Ambient = day.ambient:Lerp(Color3.fromHex(night.ambient), dark)
			Lighting.OutdoorAmbient = day.outdoors:Lerp(Color3.fromHex(night.outdoor), dark)
			Lighting.Brightness = mix(day.sun, 0.25, dark)
			Lighting.ColorShift_Top = Color3.new():Lerp(Color3.fromHex(night.tint), dark)
			Lighting.EnvironmentSpecularScale = mix(day.specular, night.spec, dark)
			Lighting.EnvironmentDiffuseScale = mix(day.diffuse, night.diffuse, dark)
			Lighting.ExposureCompensation = mix(day.exposure, night.exposure, dark)
		end,
		shot = function(shot, levels, x)
			local look = LIT[KingpinLooks.LOOK_OF[shot.name]]
			assert(look, shot.name)
			yardLamps(look.glow, 1)
			paint.Contrast = 0
			paint.Saturation = 0
			paint.TintColor = Color3.new(1, 1, 1)
			bloom.Intensity = look.bloom.intensity * FilmTracks.at(levels, x, 4) / 0.45
			bloom.Size = look.bloom.size
			bloom.Threshold = look.bloom.threshold
			Lighting.Ambient = Color3.fromHex(look.ambient)
			Lighting.OutdoorAmbient = Color3.fromHex(look.outdoor)
			Lighting.Brightness = look.sun
			Lighting.ColorShift_Top = Color3.fromHex(look.tint)
			Lighting.EnvironmentSpecularScale = look.spec
			Lighting.EnvironmentDiffuseScale = look.diffuse
			Lighting.ExposureCompensation = look.exposure + math.log(FilmTracks.at(levels, x, 5), 2)
		end,
		lamps = function(shot, around, t, seconds, heat)
			local isFall = shot.name == "fall"
			local fire = FIRE_COLD:Lerp(FIRE_HOT, if isFall then FilmKit.ease((t - FIRE_TURNS) / 0.12) else 1)
			local burst = if isFall and t > FIRE_TURNS then 0.7 * math.max(0, 1 - (t - FIRE_TURNS) / 0.5) else 0
			local flicker = 1 + 0.18 * math.noise(seconds * 14, 3) + burst
			for _, one in held do
				one.holder.CFrame = around * CFrame.new(one.lamp.at)
				local strength = 1
				if one.lamp.follows == "fire" then
					one.light.Color = fire
					strength = flicker
				elseif one.lamp.follows == "heat" then
					strength = 0.35 + 0.9 * heat
				end
				one.light.Brightness = one.lamp.brightness * strength
			end
		end,
	}
end

return FilmLight
