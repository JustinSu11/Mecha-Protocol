--!strict
-- The light of a crate film: the sky boxes, the effects, the sun's direction, the values of each shot and the lamps
-- that travel with the crate or the gun. It keeps what Lighting, the clouds and the camera were, and puts them back.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local FilmTracks = require(Shared:WaitForChild("FilmTracks"))
local IndoorLight = require(Shared:WaitForChild("IndoorLight"))
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local KingpinLamps = require(script.Parent:WaitForChild("KingpinLamps"))
local KingpinLooks = require(script.Parent:WaitForChild("KingpinLooks"))
local KingpinShots = require(script.Parent:WaitForChild("KingpinShots"))

local FilmLight = {}

local mix = FilmKit.mix
local LOOKS, BLOOM = KingpinLooks.LOOKS, KingpinLooks.BLOOM
-- How far around a shot of the gun its reflections are turned, in degrees.
local TURNED: { [string]: number } = { build = math.deg(-0.25), m1 = 0, m2 = math.deg(0.7) }
-- The color of the yard's lamps at night, and in how many steps they get half as bright: each step touches every lamp.
local NIGHT_LAMPS, LAMP_STEPS = Color3.fromHex("FFB46A"), 4

-- When the crate starts to fall beside us, when the floodlights of the yard come on, and when the hole takes its light, in
-- seconds of the film.
local FALL, LIT, DARKENS = 2.8, { 6.35, 7.25 }, { 14.95, 16.65 }

export type Light = {
	-- Call before anything else of a frame, and `finish` at its end.
	begin: () -> (),
	finish: () -> (),
	-- Call when a new shot starts.
	enter: (shot: KingpinShots.Shot) -> (),
	-- The day shot. `dark` goes from the bright day (0) to the night of the eclipse (1).
	day: (dark: number) -> (),
	-- Every other shot. `levels` is the track of the video's own light, and `place` where the shot plays.
	shot: (levels: FilmTracks.Track, x: number, seconds: number, place: CFrame) -> (),
	-- The lamps stand around the crate or the gun, or stay at `base`.
	lamps: (around: CFrame, base: CFrame, seconds: number) -> (),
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

-- `pieces` are the groups of the film's own pieces, with surfaces that glow.
function FilmLight.new(stage: FilmKit.Stage, camera: Camera, pieces: { Folder }): Light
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
	local function doesGlow(surface: SurfaceAppearance): boolean
		return surface.EmissiveMaskContent.SourceType ~= Enum.ContentSourceType.None
	end
	for _, item in if ring then ring:GetDescendants() else {} do
		if item:IsA("SurfaceAppearance") then
			if doesGlow(item) then
				table.insert(glows, { surface = item, strength = item.EmissiveStrength, tint = item.EmissiveTint })
			end
		elseif item:IsA("BasePart") and item.Material == Enum.Material.Neon then
			table.insert(neons, { part = item, color = item.Color })
		elseif item:IsA("SurfaceGui") then
			table.insert(signs, { face = item, brightness = item.Brightness })
		end
	end
	local lampStep = 0
	local function yardLamps(strength: number, dark: number)
		local step = math.round(math.log(strength, 2) * LAMP_STEPS)
		if step == lampStep then
			return
		end
		lampStep = step
		local isOwn, share = step == 0, 2 ^ (step / LAMP_STEPS)
		-- Neon shines with the square of its color's light.
		local neonShare = share ^ (1 / 4.4)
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
				else Color3.new(own.R * tint.R * neonShare, own.G * tint.G * neonShare, own.B * tint.B * neonShare)
		end
	end
	table.insert(stage.undo, function()
		yardLamps(1, 0)
	end)

	-- What glows on the film's own pieces was made for no exposure.
	local own: { { surface: SurfaceAppearance, strength: number } } = {}
	for _, group in pieces do
		for _, item in group:GetDescendants() do
			if item:IsA("SurfaceAppearance") and doesGlow(item) then
				table.insert(own, { surface = item, strength = item.EmissiveStrength })
			end
		end
	end
	local ownShare = 1
	local function expose(exposure: number)
		Lighting.ExposureCompensation = exposure
		local share = 2 ^ -exposure
		-- The film's own light moves the exposure a little in every frame, which nobody sees on these.
		if math.abs(share - ownShare) > 0.03 then
			ownShare = share
			for _, one in own do
				one.surface.EmissiveStrength = one.strength * share
			end
		end
	end

	-- Lets the sun's light come from `way`.
	local function sunFrom(way: Vector3)
		Lighting.ClockTime, Lighting.GeographicLatitude = IndoorLight.clockFor(way)
	end

	type Held = { holder: Part, light: PointLight, lamp: KingpinLooks.Lamp }
	-- The lamps of the look that shows now, or of two while one flows into the other.
	local held: { [KingpinLooks.Look]: { Held } } = {}
	local function hang(from: KingpinLooks.Look, to: KingpinLooks.Look)
		for look, all in held do
			if look ~= from and look ~= to then
				for _, one in all do
					one.holder:Destroy()
				end
				held[look] = nil
			end
		end
		for _, look in { from, to } do
			if held[look] then
				continue
			end
			local all: { Held } = {}
			for i, lamp in look.lamps do
				local holder = FilmKit.part()
				holder.Transparency = 1
				holder.Size = Vector3.new(1, 1, 1)
				holder.Parent = stage.folder
				local light = Instance.new("PointLight")
				light.Color = Color3.fromHex(lamp.color)
				light.Brightness = 0
				light.Range = lamp.range
				light.Parent = holder
				all[i] = { holder = holder, light = light, lamp = lamp }
			end
			held[look] = all
		end
	end

	return {
		begin = borrowed.check,
		finish = borrowed.note,
		enter = function(shot)
			for key, sky in skies do
				sky.Parent = if key == shot.mirror then Lighting else nil
			end
			skies[shot.mirror].SkyboxOrientation = Vector3.new(0, TURNED[shot.name] or math.deg(yaw), 0)
			if clouds then
				clouds.Enabled = false
			end
			Lighting.GlobalShadows = true
			Lighting.ShadowSoftness = 0.2
		end,
		day = function(dark)
			local night = LOOKS.day
			hang(night, night)
			sunFrom(frame:VectorToWorldSpace(night.from.Unit))
			yardLamps(mix(1, night.yard, dark), dark)
			paint.Contrast = mix(day.grade.contrast, 0, dark)
			paint.Saturation = mix(day.grade.saturation, 0, dark)
			paint.TintColor = day.grade.tint:Lerp(Color3.new(1, 1, 1), dark)
			bloom.Intensity = BLOOM.intensity
			bloom.Size = mix(30, BLOOM.size, dark)
			bloom.Threshold = mix(1.6, BLOOM.threshold, dark)
			Lighting.Ambient = day.ambient:Lerp(Color3.fromHex(night.ambient), dark)
			Lighting.OutdoorAmbient = day.outdoors:Lerp(Color3.fromHex(night.ambient), dark)
			Lighting.Brightness = mix(day.sun, night.sun, dark)
			Lighting.ColorShift_Top = Color3.new():Lerp(Color3.fromHex(night.tint), dark)
			Lighting.EnvironmentSpecularScale = mix(day.specular, night.specular, dark)
			Lighting.EnvironmentDiffuseScale = mix(day.diffuse, 0, dark)
			expose(mix(day.exposure, night.exposure, dark))
		end,
		shot = function(levels, x, seconds, place)
			local one, other, share = KingpinShots.light(seconds)
			local from, to = LOOKS[one.name], LOOKS[other.name]
			hang(from, to)
			sunFrom(place:VectorToWorldSpace(from.from.Unit:Lerp(to.from.Unit, share)))
			-- The hole takes the light of the yard, and its floodlights come on before the crate strikes.
			local taken = FilmKit.clamp((seconds - DARKENS[1]) / (DARKENS[2] - DARKENS[1]))
			local lit = mix(0.4, 1, FilmKit.clamp((seconds - LIT[1]) / (LIT[2] - LIT[1])))
			local yardShare = mix(from.yard, to.yard, share)
			if yardShare > 0 then
				yardLamps(yardShare * lit * (if one.place == "yard" then 1 - 0.95 * taken else 1), 1)
			end
			paint.Contrast = 0
			paint.Saturation = 0
			paint.TintColor = Color3.new(1, 1, 1)
			bloom.Intensity = BLOOM.intensity * FilmTracks.at(levels, x, 4) / 0.45
			bloom.Size = BLOOM.size
			bloom.Threshold = BLOOM.threshold
			local ambient = Color3.fromHex(from.ambient):Lerp(Color3.fromHex(to.ambient), share)
			Lighting.Ambient = ambient
			Lighting.OutdoorAmbient = ambient
			Lighting.Brightness = mix(from.sun, to.sun, share) * (if one.place == "yard" then 1 - 0.8 * taken else 1)
			Lighting.ColorShift_Top = Color3.fromHex(from.tint):Lerp(Color3.fromHex(to.tint), share)
			Lighting.EnvironmentSpecularScale = mix(from.specular, to.specular, share)
			Lighting.EnvironmentDiffuseScale = 0
			expose(mix(from.exposure, to.exposure, share) + math.log(FilmTracks.at(levels, x, 5), 2))
		end,
		lamps = function(around, base, seconds)
			local one, other, share = KingpinShots.light(seconds)
			local turned = KingpinLamps.fireTurned(seconds - FALL)
			local flicker = 1 + 0.18 * math.noise(seconds * 14, 3) + 0.35 * math.sin(math.pi * turned) ^ 2
			for look, all in held do
				local part = (if look == LOOKS[one.name] then 1 - share else 0)
					+ (if look == LOOKS[other.name] then share else 0)
				for _, each in all do
					local lamp = each.lamp
					each.holder.CFrame = (if lamp.stays then base else around) * CFrame.new(lamp.at)
					local strength = flicker
					if lamp.follows == "fire" then
						each.light.Color = KingpinLamps.fireColor(turned, Color3.fromHex(lamp.color))
					else
						strength = KingpinLamps.strength(lamp.follows, seconds)
					end
					each.light.Brightness = lamp.brightness * strength * part
				end
			end
		end,
	}
end

return FilmLight
