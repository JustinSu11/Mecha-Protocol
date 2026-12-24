--!nocheck
-- Test only. Flies the camera from the player's bay out into the yard, checks the light and the big screens, prints what it
-- finds, and then holds the camera wherever workspace's attribute PlayView says, for pictures.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Plan = require(ReplicatedStorage:WaitForChild("HangarPlay"):WaitForChild("giant_plan"))
local ask = ReplicatedStorage:WaitForChild("HangarPlayAsk", 120)
local V = Vector3.new
local player = Players.LocalPlayer
local function say(text)
	print("PLAYTEST " .. text)
end

local yard = workspace:WaitForChild("SoloYard")
local middle = yard:GetAttribute("HangarMiddle")
if not middle then
	say("HangarMiddle is missing: run HangarPlay.setup in Edit first")
	return
end
-- The axes of a bay: x along the ring, y up, z away from the middle of the yard.
local function bay(slot)
	return CFrame.new(middle) * CFrame.Angles(0, math.rad(Plan.turn(slot)), 0)
end
local character = player.Character or player.CharacterAdded:Wait()
local root = character:WaitForChild("HumanoidRootPart")
task.wait(12)
local from = root.Position - middle
local home = math.round((math.deg(math.atan2(from.X, from.Z)) % 360) / Plan.STEP) % 32 + 1
say(`the pilot stands in bay {home}, {math.round(V(from.X, 0, from.Z).Magnitude)} studs from the middle`)

local camera = workspace.CurrentCamera
local eye, focus
local frames = { longest = 0 }
local worst, before = 0, nil
RunService:BindToRenderStep("HangarPlay", Enum.RenderPriority.Last.Value, function(passed)
	frames.longest = math.max(frames.longest, passed)
	if eye then
		camera.CameraType = Enum.CameraType.Scriptable
		camera.CFrame = CFrame.lookAt(eye, focus)
		camera.Focus = CFrame.new(focus)
	end
	local a = Lighting.Ambient
	local lit = ((a.R + a.G + a.B) / 3 + Lighting.Brightness * 0.3) * 2 ^ Lighting.ExposureCompensation
	worst = math.max(worst, if before then math.abs(lit - before) / before else 0)
	before = lit
end)
local function report(name)
	local a = Lighting.Ambient
	say(
		string.format(
			"%s: ambient %d/%d/%d, sun %.2f, exposure %.2f, clock %.1f, biggest change of light in one frame %.0f %%",
			name,
			a.R * 255,
			a.G * 255,
			a.B * 255,
			Lighting.Brightness,
			Lighting.ExposureCompensation,
			Lighting.ClockTime,
			worst * 100
		)
	)
	worst = 0
end
-- A view is { bay, camera, what it looks at }, the last two in the axes of that bay.
local function fly(a, b, seconds)
	local began = os.clock()
	while true do
		local share = if seconds == 0 then 1 else math.min((os.clock() - began) / seconds, 1)
		local at = bay(math.lerp(a[1], b[1], share))
		eye, focus = at * a[2]:Lerp(b[2], share), at * a[3]:Lerp(b[3], share)
		if share == 1 then
			return
		end
		RunService.RenderStepped:Wait()
	end
end
-- Screen 1 looks at bay 1, screen 2 at bay 9, and so on: the one closest to the player's bay.
local screenBay = math.round((home - 1) / 8) % 4 * 8 + 1
local VIEWS = {
	own = { home, V(-104, 18, 3852), V(40, 103, 4180) },
	lift = { home, V(250, 8, 3920), V(60, 120, 4150) },
	hall = { home, V(-900, 200, 3840), V(500, 150, 3870) },
	out = { home, V(0, 150, 4330), V(0, 90, 4130) },
	gate = { home + 0.4, V(0, 34, 2560), V(0, 190, 3300) },
	outside = { home, V(0, 150, 2270), V(0, 170, 3270) },
	fronts = { home + 1, V(-400, 120, 2320), V(300, 270, 3230) },
	targets = { home + 0.5, V(200, 120, 2050), V(0, 120, 1200) },
	across = { home, V(0, 150, 3170), V(0, 140, 0) },
	high = { home + 1, V(0, 900, 2900), V(0, 120, 200) },
	stage = { screenBay + 1.2, V(0, 90, 1330), V(0, 280, 0) },
	screen = { screenBay, V(0, 200, 900), V(0, 370, 267) },
	strip = { screenBay, V(0, 60, 640), V(0, 194, 268) },
}
local function look(name, seconds)
	local view = VIEWS[name]
	ask:InvokeServer("look", view[1], view[2].Z)
	fly(view, view, 0)
	task.wait(seconds)
end

-- What the big screens show, from the labels and windows themselves.
local function screens(name)
	local gui = player:WaitForChild("PlayerGui")
	for _, surface in gui:GetChildren() do
		if not surface:IsA("SurfaceGui") or (surface.Name ~= "StageScreen" and surface.Name ~= "StageStrip") then
			continue
		end
		local texts, cut, blocks = {}, 0, 0
		for _, item in surface:GetDescendants() do
			if item:IsA("TextLabel") and item.Text ~= "" then
				table.insert(texts, item.Text)
				cut += if item.TextFits then 0 else 1
			elseif item:IsA("ViewportFrame") then
				local model = item:FindFirstChildOfClass("Model")
				blocks = if model then #model:GetChildren() else 0
			end
		end
		local index = if surface.Adornee then surface.Adornee:GetAttribute("Index") else "?"
		say(
			`{name}: {surface.Name} {index} says "{table.concat(texts, " | ")}", {cut} cut off, a mech of {blocks} parts`
		)
	end
end

look("own", 6)
report("own bay")
ask:InvokeServer("history")
look("out", 3)
report("behind the mech")
fly(VIEWS.out, { home, V(0, 150, 2600), V(0, 200, 0) }, 10)
task.wait(2)
report("out in the yard, 10 s")
fly({ home, V(0, 150, 2600), V(0, 200, 0) }, VIEWS.out, 10)
task.wait(2)
report("back in the bay, 10 s")
look("screen", 16)
report("in front of a screen")
screens("own mech")
for _, kind in { "small", "giant" } do
	ask:InvokeServer("mech", kind)
	frames.longest = 0
	task.wait(16)
	screens(kind)
	say(string.format("%s: the longest frame while it was built took %.0f ms", kind, frames.longest * 1000))
end
say(
	"DONE. Set workspace's attribute PlayView to a name: own, lift, hall, out, gate, outside, fronts, targets, across, high, stage, screen, strip, free"
)
workspace:GetAttributeChangedSignal("PlayView"):Connect(function()
	local name = workspace:GetAttribute("PlayView")
	if VIEWS[name] then
		look(name, 0)
	else
		eye = nil
		camera.CameraType = Enum.CameraType.Custom
	end
end)
