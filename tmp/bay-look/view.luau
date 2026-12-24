--!nocheck
-- Test only. In the Edit session: require(view)("hero") puts the camera where the render of that name was taken from, and
-- the hangar's light on.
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
return function(name)
	local view = assert(VIEWS[name], "no such view")
	local yard = workspace.SoloYard
	local bay = CFrame.new(yard:GetPivot().Position)
		* yard.HangarRing.Shell22.Lintel.CFrame.Rotation
		* CFrame.new(0, 0, 4170)
	-- The light that feat/bright-skies gives the hangar on 2026-12-24. Its script doesn't run in Edit.
	Lighting.Ambient = Color3.fromRGB(255, 248, 236)
	Lighting.Brightness = 0
	Lighting.ExposureCompensation = 0.5 + 0.15
	local camera = workspace.CurrentCamera
	camera.CameraType = Enum.CameraType.Fixed
	camera.FieldOfView = view[3]
	camera.CFrame = CFrame.lookAt(bay * view[1], bay * view[2])
	camera.Focus = CFrame.new(bay * view[2])
	return name
end
