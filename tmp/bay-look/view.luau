--!nocheck
-- Test only. In the Edit session: require(view)("hero", "day") puts the camera where the render of that name was taken
-- from, and one of the LIGHTS below on.
-- Counted from the middle of the floor of dock 22: x along the hall, y up, z away from the arena.
local Lighting = game:GetService("Lighting")
local V = Vector3.new
local VIEWS = {
	final = { V(-104, 18, -318), V(40, 103, 10), 54 },
	deck = { V(36, 101, -128), V(62, 96, -40), 54 },
	pilot = { V(214, 9.5, -230), V(-20, 75, 0), 62 },
	rig = { V(222, 7, -236), V(207, 3, -204), 45 },
	tower = { V(120, 12, -330), V(215, 60, -150), 60 },
	hero = { V(-70, 34, -470), V(6, 118, 0), 47 },
	front = { V(-250, 70, -565), V(20, 165, -60), 51 },
	door = { V(250, 60, -170), V(-10, 180, -595), 56 },
	high = { V(-330, 330, -540), V(40, 110, 30), 51 },
	side = { V(-120, 30, -250), V(-420, 150, 120), 54 },
	roof = { V(-200, 30, -300), V(120, 420, 80), 54 },
	wall = { V(300, 60, -60), V(330, 150, 310), 60 },
	floor = { V(-60, 40, -300), V(-200, 0, -420), 60 },
	-- The number at the end is another dock than 22. Bays 21 to 24 share a hall, with a way into a practice arena between 22 and 23.
	number = { V(0, 230, -260), V(0, 340, 180), 60 },
	desk = { V(196, 9, -236), V(214, 6, -214), 50 },
	airlock = { V(-60, 60, -260), V(20, 200, -695), 60 },
	way = { V(330, 24, -330), V(445, 200, 320), 62, 22 },
	inside = { V(465, 60, 900), V(440, 160, 300), 62, 22 },
	left = { V(-200, 120, -300), V(-330, 160, 300), 60, 23 },
	hall = { V(-1100, 60, -430), V(500, 150, -400), 60 },
	ending = { V(250, 60, -420), V(-420, 190, -120), 62, 21 },
	corner = { V(60, 40, -300), V(-383, 150, -595), 60, 21 },
	back = { V(60, 30, -930), V(-60, 170, -595), 60 },
	own = { V(0, 0, 0), V(0, 0, 1), 70 },
	trim = { V(-60, 6, 200), V(-90, 34, 310), 50 },
	between = { V(0, 200, -900), V(0, 170, -595), 60 },
	ring = { V(0, 5200, -1500), V(0, 0, -400), 60 },
}
-- ambient is the light from everywhere, sun the light with a direction, stops the exposure, shine how much of the sky a
-- surface mirrors. `toward` points at the sun.
local TOWARD = V(0.55, 0.72, -0.42)
local LIGHTS = {
	-- What feat/bright-skies gives the hangar on 2026-12-24.
	flat = { ambient = Color3.fromRGB(255, 248, 236), sun = 0, stops = 0.65, shine = 0.52 },
	even = { ambient = Color3.fromRGB(196, 188, 176), sun = 1.6, stops = 0.45, shine = 0.15, toward = TOWARD },
	day = { ambient = Color3.fromRGB(168, 161, 151), sun = 2.3, stops = 0.5, shine = 0.15, toward = TOWARD },
	bold = { ambient = Color3.fromRGB(132, 128, 122), sun = 3.2, stops = 0.5, shine = 0.15, toward = TOWARD },
	-- As day, a little brighter still.
	casino = { ambient = Color3.fromRGB(178, 170, 158), sun = 2.6, stops = 0.75, shine = 0.15, toward = TOWARD },
}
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
	local light = assert(LIGHTS[lightName or "day"], "no such light")
	local yard = workspace.SoloYard
	local ring = yard.HangarRing
	local bay = CFrame.new(yard:GetPivot().Position)
		* ring[`Shell{view[4] or 22}`].Lintel.CFrame.Rotation
		* CFrame.new(0, 0, 8970)
	local air = Lighting:FindFirstChildOfClass("Atmosphere")
	Lighting.Ambient = light.ambient
	Lighting.OutdoorAmbient = light.ambient
	Lighting.Brightness = light.sun
	Lighting.ExposureCompensation = light.stops
	Lighting.GlobalShadows = true
	Lighting.ShadowSoftness = 0.2
	Lighting.EnvironmentSpecularScale = light.shine
	if air then
		air.Density = 0
	end
	for _, effect in Lighting:GetChildren() do
		if effect:IsA("ColorCorrectionEffect") then
			effect.Enabled = false
		end
	end
	local said = if light.toward then pointSun(bay.Rotation * light.toward.Unit) else "no sun"
	local camera = workspace.CurrentCamera
	camera.CameraType = Enum.CameraType.Fixed
	camera.FieldOfView = view[3]
	local from, to = bay * view[1], bay * view[2]
	if name == "own" then
		-- A pilot's own camera on the lift, 12 studs behind them and 4 above.
		local floor = ring.Docks.Dock22.LiftPlatform.Floor.CFrame
		from, to = floor * V(0, 9.9, 13.5), floor * V(0, 4.5, 0)
	end
	camera.CFrame = CFrame.lookAt(from, to)
	camera.Focus = CFrame.new(to)
	return `{name} in {lightName or "day"}: {said}`
end
