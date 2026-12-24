--!nocheck
-- Test only. Flies the camera through the new hangar and prints what the light does, then waits for a name in
-- workspace's attribute LightView and holds the camera there for a picture.
local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Plan = require(ReplicatedStorage:WaitForChild("RingTrial"):WaitForChild("giant_plan"))
local look = ReplicatedStorage:WaitForChild("LightTestLook", 120)
local V = Vector3.new
local player = Players.LocalPlayer
local function say(text)
	print("LIGHTTEST " .. text)
end

local yard = workspace:WaitForChild("SoloYard")
local middle = yard:GetAttribute("HangarMiddle")
if not middle then
	say("HangarMiddle is missing: run the ModuleScript LightTest in Edit first")
	return
end
-- The bay the player starts in: the one its pilot stands in.
local character = player.Character or player.CharacterAdded:Wait()
local root = character:WaitForChild("HumanoidRootPart")
task.wait(12)
local from = root.Position - middle
local home = math.round((math.deg(math.atan2(from.X, from.Z)) % 360) / Plan.STEP) % 32 + 1
local function bay(slot, beside)
	return CFrame.new(middle) * CFrame.Angles(0, math.rad(Plan.turn(slot, beside)), 0) * CFrame.new(0, 0, Plan.DOCK)
end
say(`the pilot stands in bay {home}, {math.round(V(from.X, 0, from.Z).Magnitude)} studs from the middle`)

local camera = workspace.CurrentCamera
local eye, focus
local worst = { light = 0, turn = 0 }
local before, sunBefore
local function hold()
	if not eye then
		return
	end
	camera.CameraType = Enum.CameraType.Scriptable
	camera.CFrame = CFrame.lookAt(eye, focus)
	camera.Focus = CFrame.new(focus)
end
RunService:BindToRenderStep("LightTest", Enum.RenderPriority.Last.Value, hold)
RunService.Heartbeat:Connect(function()
	-- How bright a grey wall in the sun and one in the shade are, roughly, as a check for jumps from frame to frame.
	local a = Lighting.Ambient
	local shade = (a.R + a.G + a.B) / 3 * 2 ^ Lighting.ExposureCompensation
	local lit = shade + Lighting.Brightness * 0.3 * 2 ^ Lighting.ExposureCompensation
	local sun = Lighting:GetSunDirection()
	if before then
		worst.light = math.max(worst.light, math.abs(lit - before) / before)
		if Lighting.Brightness > 0.15 then
			worst.turn = math.max(worst.turn, math.deg(math.acos(math.clamp(sun:Dot(sunBefore), -1, 1))))
		end
	end
	before, sunBefore = lit, sun
end)
local function report(name, slot)
	local a = Lighting.Ambient
	local sun = bay(slot):VectorToObjectSpace(Lighting:GetSunDirection())
	say(
		string.format(
			"%s: ambient %d/%d/%d, sun %.2f from (%.2f, %.2f, %.2f) in bay %d, exposure %.2f, specular %.2f, softness %.2f; biggest change in one frame: light %.0f %%, sun %.1f degrees",
			name,
			a.R * 255,
			a.G * 255,
			a.B * 255,
			Lighting.Brightness,
			sun.X,
			sun.Y,
			sun.Z,
			slot,
			Lighting.ExposureCompensation,
			Lighting.EnvironmentSpecularScale,
			Lighting.ShadowSoftness,
			worst.light * 100,
			worst.turn
		)
	)
	worst.light, worst.turn = 0, 0
end
-- Moves from one place to another. A place is { bay, camera, what it looks at }, the last two seen from the middle of its dock.
local function fly(a, b, seconds)
	local began = os.clock()
	while true do
		local share = if seconds == 0 then 1 else math.min((os.clock() - began) / seconds, 1)
		local at = bay(1, math.lerp(a[1], b[1], share) - 1)
		eye, focus = at * a[2]:Lerp(b[2], share), at * a[3]:Lerp(b[3], share)
		if share == 1 then
			return
		end
		RunService.RenderStepped:Wait()
	end
end
local EYE, AT = V(-104, 18, -318), V(40, 103, 10)
local HALL, ALONG = V(-60, 120, -415), V(400, 110, -330)
local OUT = V(0, 90, -40)
local opposite = (home + 15) % 32 + 1
local own = { home, EYE, AT }
fly(own, own, 0)
task.wait(3)
report("own bay", home)
fly(own, { home + 1, EYE, AT }, 3)
task.wait(2)
report("one bay on, 3 s", home % 32 + 1)
fly({ home, HALL, ALONG }, { home + 8, HALL, ALONG }, 24)
task.wait(2)
report("eight bays down the hall, 24 s", (home + 7) % 32 + 1)
fly(own, own, 0)
task.wait(3)
report("back in one jump", home)
local inBay, inYard = { home, V(0, 150, 160), OUT }, { home, V(0, 150, -1900), V(0, 90, -2100) }
fly(inBay, inBay, 0)
task.wait(2)
report("behind the mech", home)
fly(inBay, inYard, 12)
task.wait(2)
report("out into the yard, 12 s", home)
fly(inYard, inBay, 12)
task.wait(2)
report("back in, 12 s", home)
look:InvokeServer(opposite)
task.wait(8)
local far = { opposite, EYE, AT }
fly(far, far, 0)
task.wait(3)
report("the bay across the yard", opposite)
look:InvokeServer(home)
-- The service arms beside the player's own mech.
local dock = yard.HangarRing.Docks:WaitForChild(string.format("Dock%02d", home))
for _, arm in CollectionService:GetTagged("ServiceArm") do
	if arm:IsDescendantOf(dock) or (arm:GetPivot().Position - bay(home).Position).Magnitude < 400 then
		say(`arm {arm.Name} at {bay(home):PointToObjectSpace(arm:GetPivot().Position)}`)
	end
end
say("DONE. Set workspace's attribute LightView to a name: own, launch, out, outside, across, hall, lift, free")

local VIEWS = {
	own = own,
	launch = { home, V(-40, 12, -950), V(20, 60, -600) },
	out = { home, V(0, 150, 160), OUT },
	outside = { home, V(0, 150, -1900), V(0, 170, -900) },
	across = { home, V(0, 150, -1000), V(0, 140, -4000) },
	hall = { home, V(-900, 200, -330), V(500, 150, -300) },
	lift = { home, V(250, 8, -250), V(60, 120, -20) },
}
local function show()
	local view = VIEWS[workspace:GetAttribute("LightView")]
	if view then
		fly(view, view, 0)
	else
		eye = nil
		camera.CameraType = Enum.CameraType.Custom
	end
end
workspace:GetAttributeChangedSignal("LightView"):Connect(show)
