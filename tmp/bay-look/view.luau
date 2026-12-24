--!nocheck
-- Test only. In the Edit session: require(view)("hero", "sun") puts the camera where the render of that name was taken
-- from, and one of the LIGHTS below on.
-- Counted from the middle of the floor of dock 22: x along the hall, y up, z away from the arena.
local Lighting = game:GetService("Lighting")
local V = Vector3.new
local VIEWS = {
	hero = { V(-70, 34, -470), V(6, 118, 0), 47 },
	front = { V(-250, 70, -565), V(20, 165, -60), 51 },
	door = { V(250, 60, -170), V(-10, 180, -595), 56 },
	high = { V(-330, 330, -540), V(40, 110, 30), 51 },
	side = { V(-120, 30, -250), V(-420, 150, 120), 54 },
	roof = { V(-200, 30, -300), V(120, 420, 80), 54 },
	wall = { V(300, 60, -60), V(330, 150, 310), 60 },
	floor = { V(-60, 40, -300), V(-200, 0, -420), 60 },
}
-- ambient is the light from everywhere, sun the light with a direction, stops the exposure. `toward` points at the sun.
local LIGHTS = {
	-- What feat/bright-skies gives the hangar on 2026-12-24.
	flat = { ambient = Color3.fromRGB(255, 248, 236), sun = 0, stops = 0.65, air = true },
	-- The same, without the sky's haze and color grading.
	clear = { ambient = Color3.fromRGB(255, 248, 236), sun = 0, stops = 0.65 },
	-- The sun shines through the roof, which throws no shadow.
	sun = { ambient = Color3.fromRGB(140, 142, 148), sun = 2.2, stops = 0.35, toward = V(0.62, 0.68, -0.4) },
	-- Less light from everywhere, more from the sun.
	strong = { ambient = Color3.fromRGB(96, 100, 110), sun = 3.2, stops = 0.35, toward = V(0.62, 0.68, -0.4) },
	-- The roof's beams throw stripes.
	stripes = {
		ambient = Color3.fromRGB(140, 142, 148),
		sun = 2.2,
		stops = 0.35,
		toward = V(0.62, 0.68, -0.4),
		beams = true,
	},
}
local kept
local function pointSun(toward)
	local best, clock, latitude = -2, 12, 0
	local function try(c, l)
		Lighting.ClockTime, Lighting.GeographicLatitude = c, l
		local fits = Lighting:GetSunDirection():Dot(toward)
		if fits > best then
			best, clock, latitude = fits, c, l
		end
	end
	for c = 6.25, 17.75, 0.25 do
		for l = -90, 90, 5 do
			try(c, l)
		end
	end
	local c0, l0 = clock, latitude
	for c = c0 - 0.25, c0 + 0.25, 0.025 do
		for l = l0 - 5, l0 + 5, 0.5 do
			try(c, l)
		end
	end
	Lighting.ClockTime, Lighting.GeographicLatitude = clock, latitude
	return `sun {math.round(best * 1000) / 1000} of 1 on target, clock {clock}, latitude {latitude}`
end

return function(name, lightName)
	local view = assert(VIEWS[name], "no such view")
	local light = assert(LIGHTS[lightName or "sun"], "no such light")
	local yard = workspace.SoloYard
	local ring = yard.HangarRing
	local bay = CFrame.new(yard:GetPivot().Position) * ring.Shell22.Lintel.CFrame.Rotation * CFrame.new(0, 0, 4170)
	local air = Lighting:FindFirstChildOfClass("Atmosphere")
	kept = kept or { haze = air and air.Density }
	Lighting.Ambient = light.ambient
	Lighting.OutdoorAmbient = light.ambient
	Lighting.Brightness = light.sun
	Lighting.ExposureCompensation = light.stops
	Lighting.GlobalShadows = true
	Lighting.ShadowSoftness = 0.25
	if air then
		air.Density = if light.air then kept.haze else 0
	end
	for _, effect in Lighting:GetChildren() do
		if effect:IsA("ColorCorrectionEffect") then
			effect.Enabled = light.air == true
		end
	end
	local said = if light.toward then pointSun(bay.Rotation * light.toward.Unit) else "no sun"
	for _, model in ring:GetChildren() do
		if string.match(model.Name, "^Shell%d") then
			for _, part in model:GetChildren() do
				if
					part:IsA("BasePart") and (part.Name == "Roof" or part.Name == "RoofBeam" or part.Name == "HallLamp")
				then
					part.CastShadow = false
				end
			end
		elseif string.match(model.Name, "^Look%d") then
			for _, part in model:GetChildren() do
				if string.match(part.Name, "^Roof") then
					part.CastShadow = light.beams == true and part.Name == "RoofTruss"
				end
			end
		end
	end
	local camera = workspace.CurrentCamera
	camera.CameraType = Enum.CameraType.Fixed
	camera.FieldOfView = view[3]
	camera.CFrame = CFrame.lookAt(bay * view[1], bay * view[2])
	camera.Focus = CFrame.new(bay * view[2])
	return `{name} in {lightName or "sun"}: {said}`
end
