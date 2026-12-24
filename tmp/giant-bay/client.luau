-- Test only, never part of the game. Shows the dock's meshes on this device, rides the lift with three mechs, and shows the
-- views for the pictures: set the attribute BayView of the player's PlayerGui to a number of VIEWS.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Trial = ReplicatedStorage:WaitForChild("BayTrial")
local DockPlan = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("DockPlan"))
local player = Players.LocalPlayer
if not workspace:GetAttribute("BayTrial") then
	return
end
local function say(text)
	print("BAYTEST " .. text)
end
local V = Vector3.new
local dock = workspace:WaitForChild("SoloYard"):WaitForChild("HangarRing"):WaitForChild("Docks"):WaitForChild("Dock22")
local ground = dock:WaitForChild("MechSpot").CFrame

local began = os.clock()
local ok, made = pcall(function()
	return require(ReplicatedStorage:WaitForChild("BayLook"):WaitForChild("make"))()
end)
if not ok then
	say(`FAIL the meshes: {made}`)
end
say(`{if ok then made.said else "nothing"}, {math.round(os.clock() - began)} s on the player's side`)
-- The same floor colors as in bay_look.luau.
local FLOOR = { ["DockFloor Primary"] = "#5B5F63", ["DockFloor Secondary"] = "#7B8084" }
local seen, shown, missing = {}, 0, {}
-- Meshes and pictures made in memory don't reach the player's side by themselves, so it puts its own on the same parts.
local function dress(part)
	if not ok or seen[part] or not part:IsA("MeshPart") then
		return
	end
	local isDock = part:GetAttribute("DockPiece") ~= nil
	local name = if part.Name == "Clamp" then "DockClamp Glow" else part.Name
	local source = made.source[if isDock then string.gsub(name, " ", ".") else name]
	if not source then
		if isDock then
			missing[name] = true
		end
		return
	end
	seen[part] = true
	local size = part.Size
	part:ApplyMesh(source)
	part.Size = size
	shown += 1
	local skin = source:FindFirstChildOfClass("SurfaceAppearance")
	if isDock and not string.match(name, "Glow") then
		local isLift = string.match(name, "^Lift") or string.match(name, "^DockGate")
		skin = if FLOOR[name] then made.looks.floor elseif isLift then made.looks.machine else made.looks.trim
	end
	if skin then
		skin = skin:Clone()
		if FLOOR[name] then
			skin.Color = Color3.fromHex(FLOOR[name])
		end
		for _, old in part:GetChildren() do
			if old:IsA("SurfaceAppearance") then
				old:Destroy()
			end
		end
		skin.Parent = part
	end
end
local ring = dock.Parent.Parent
for _, two in { "21", "22", "23" } do
	for _, room in { ring:WaitForChild(`Look{two}`), ring.Airlocks:WaitForChild(`Airlock{two}`) } do
		room.DescendantAdded:Connect(dress)
		for _, part in room:GetDescendants() do
			dress(part)
		end
	end
end
dock.DescendantAdded:Connect(dress)
for _, part in dock:GetDescendants() do
	dress(part)
end
for name in missing do
	say(`FAIL no mesh for {name}`)
end
say(`{shown} pieces of the bay have their mesh`)

-- Where the camera stands and what it looks at, in the dock's axes.
local VIEWS = {
	{ V(250, 60, -560), V(-20, 150, 0) }, -- from the lane, the whole dock
	{ V(0, 90, -760), V(0, 160, 0) }, -- from the doorway, straight on
	{ V(330, 330, -330), V(-30, 130, 20) }, -- from above
	{ V(300, 130, -260), V(0, 110, 0) }, -- the lift tower with the mech behind it
	{ V(-230, 40, -100), V(0, 170, -700) }, -- from the dock to the door
	{ V(203, 12, -240), V(0, 120, 0) }, -- over the pilot's shoulder at the rig
	{ V(-330, 20, -330), V(60, 170, 20) }, -- from the floor, low
	{ V(0, 12, -380), V(0, 335, -600) }, -- the top edge of the closed door
}
local gui = player:WaitForChild("PlayerGui")
local view = nil
gui:GetAttributeChangedSignal("BayView"):Connect(function()
	view = VIEWS[gui:GetAttribute("BayView")]
	for _, screen in gui:GetChildren() do
		if screen:IsA("ScreenGui") then
			if view and screen.Enabled then
				screen:SetAttribute("BayHidden", true)
				screen.Enabled = false
			elseif not view and screen:GetAttribute("BayHidden") then
				screen:SetAttribute("BayHidden", nil)
				screen.Enabled = true
			end
		end
	end
	if not view then
		workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
		workspace.CurrentCamera.FieldOfView = 70
	end
end)
RunService:BindToRenderStep("BayView", Enum.RenderPriority.Last.Value + 10, function()
	if view then
		local camera = workspace.CurrentCamera
		camera.CameraType = Enum.CameraType.Scriptable
		camera.FieldOfView = 70
		camera.CFrame = CFrame.lookAt(ground * view[1], ground * view[2])
	end
end)

-- What the player sees of their own mech while they drive it: where its top and its feet are on the screen.
task.spawn(function()
	local told = nil
	while true do
		task.wait(1)
		local mechs = workspace:FindFirstChild("Mechs")
		local mech = mechs and mechs:FindFirstChild(tostring(player.UserId))
		if mech and mech:GetAttribute("Piloted") and not view then
			local camera = workspace.CurrentCamera
			local box, size = mech:GetBoundingBox()
			local top, feet = math.huge, -math.huge
			for _, x in { -0.5, 0.5 } do
				for _, y in { -0.5, 0.5 } do
					for _, z in { -0.5, 0.5 } do
						local at = camera:WorldToViewportPoint(box * (V(x, y, z) * size))
						top, feet = math.min(top, at.Y), math.max(feet, at.Y)
					end
				end
			end
			local away = 0
			for _, part in game:GetService("CollectionService"):GetTagged("Overhead") do
				away += if part.LocalTransparencyModifier == 1 then 1 else 0
			end
			local behind = 0
			for _, part in game:GetService("CollectionService"):GetTagged("BehindMech") do
				behind += if part.LocalTransparencyModifier == 1 then 1 else 0
			end
			local tall = camera.ViewportSize.Y
			local eye = ground:PointToObjectSpace(camera.CFrame.Position)
			local now = `CAMERA top of the mech at {math.round(top / tall * 100)}%, feet at {math.round(
				feet / tall * 100
			)}% of the screen, {away} roof pieces and {behind} behind the mech away, eye at {math.round(eye.X)}, {math.round(eye.Y)}, {math.round(
				eye.Z
			)}`
			if now ~= told then
				told = now
				say(now)
			end
		end
	end
end)

while not workspace:GetAttribute("BayRide") do
	task.wait(0.5)
end
local ask = Trial:WaitForChild("BayAsk")
task.wait(4)
local character = player.Character or player.CharacterAdded:Wait()
local humanoid, body = character:WaitForChild("Humanoid"), character:WaitForChild("HumanoidRootPart")
local controls = nil
pcall(function()
	controls = require(player.PlayerScripts.PlayerModule):GetControls()
	controls:Disable()
end)
-- The lift's own axes: 0 in the middle of the tower, -z towards the mech, and the pilot comes from +x.
local tower = ground * CFrame.lookAt(V(DockPlan.LIFT_X, 0, DockPlan.LIFT_Z), Vector3.zero)
local floor = dock:WaitForChild("LiftPlatform"):WaitForChild("Floor")
local posts = dock:WaitForChild("LiftPosts")
local HALF = DockPlan.LIFT_HALF
local function here()
	return tower:PointToObjectSpace(body.Position)
end
local function onFloor()
	return floor.CFrame:PointToObjectSpace(body.Position)
end
local function text(at)
	return `{math.round(at.X * 10) / 10}, {math.round(at.Y * 10) / 10}, {math.round(at.Z * 10) / 10}`
end
local function report(fine, what)
	say(`{if fine then "PASS" else "FAIL"} {what}`)
	return fine
end
-- Walks to a point in the lift's axes. Returns whether the pilot got there.
local function walk(x, z, most)
	local goal, began, flat = tower * V(x, 3, z), os.clock(), math.huge
	repeat
		humanoid:MoveTo(goal)
		task.wait(0.1)
		local at = here()
		flat = math.sqrt((at.X - x) ^ 2 + (at.Z - z) ^ 2)
	until flat < 2 or os.clock() - began > (most or 15)
	humanoid:MoveTo(body.Position)
	return flat < 2
end
-- Waits until the person or session at the computer has taken the pictures.
local function picture(name)
	gui:SetAttribute("BayGo", nil)
	say(`PICTURE {name}: take it, then set the PlayerGui attribute BayGo to true`)
	local began = os.clock()
	repeat
		task.wait(0.25)
	until gui:GetAttribute("BayGo") or os.clock() - began > 180
end
-- Presses a button of the lift. `real` waits for a real key press from the computer.
local function press(name, real)
	local prompt = posts[name]:WaitForChild("LiftPrompt")
	local began = os.clock()
	repeat
		task.wait(0.1)
	until prompt.Enabled or os.clock() - began > 5
	if not prompt.Enabled then
		return report(false, `the button {name} never showed`)
	end
	local before = dock:GetAttribute("LiftSince")
	if not real then
		task.wait(0.5)
		prompt:InputHoldBegin()
		task.wait(0.2)
		prompt:InputHoldEnd()
		task.wait(1)
	end
	if dock:GetAttribute("LiftSince") == before then
		say(`PRESS E now, for real: "{prompt.ActionText}"`)
		began = os.clock()
		repeat
			task.wait(0.1)
		until dock:GetAttribute("LiftSince") ~= before or os.clock() - began > 120
	end
	return dock:GetAttribute("LiftSince") ~= before or report(false, `nothing happened on "{prompt.ActionText}"`)
end
local function ownMech()
	return workspace.Mechs:FindFirstChild(tostring(player.UserId))
end
-- The pieces of the mech that the platform or its arm is in now.
local function touching(height, reach)
	local mech = ownMech()
	if not mech then
		return 0
	end
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { mech }
	local cabin = tower * CFrame.new(0, height + DockPlan.LIFT_FLOOR + 4.5, -reach)
	local arm = tower * CFrame.new(0, height + DockPlan.LIFT_FLOOR + 17, -reach + 45)
	return #workspace:GetPartBoundsInBox(cabin, V(2 * HALF, 11, 2 * HALF), params)
		+ #workspace:GetPartBoundsInBox(arm, V(10, 6, 108), params)
end
-- Follows a ride to its end, and says how well the pilot stayed on the platform.
local function follow(label)
	local height, reach, isUp =
		dock:GetAttribute("LiftHeight"), dock:GetAttribute("LiftReach"), dock:GetAttribute("LiftUp")
	local since = dock:GetAttribute("LiftSince")
	local lasts = DockPlan.liftTime(height, reach)
	local start = onFloor()
	local low, high, aside, hits, falling = math.huge, -math.huge, 0, 0, 0
	repeat
		RunService.Heartbeat:Wait()
		local at = onFloor()
		low, high = math.min(low, at.Y), math.max(high, at.Y)
		aside = math.max(aside, math.abs(at.X - start.X), math.abs(at.Z - start.Z))
		local h, r = DockPlan.liftAt(height, reach, isUp, workspace:GetServerTimeNow() - since)
		hits = math.max(hits, touching(h, r))
		falling += if humanoid:GetState() == Enum.HumanoidStateType.Freefall then 1 else 0
	until workspace:GetServerTimeNow() - since > lasts + 0.5
	local at = here()
	report(
		low > start.Y - 1 and high < start.Y + 1 and aside < 1.5 and hits == 0,
		`{label}: {math.round(height)} up, {math.round(reach)} out, {math.round(lasts * 10) / 10} s, feet {math.round(
			(low - start.Y) * 100
		) / 100} to {math.round((high - start.Y) * 100) / 100} off the floor, {math.round(aside * 100) / 100} aside, `
			.. `{falling} frames falling, in {hits} pieces of the mech at most, now at {text(at)}`
	)
end
-- Runs and jumps against every side of the platform.
local function tryToFall(label)
	local worst, lowest = 0, math.huge
	for _, way in { V(1, 0, 0), V(-1, 0, 0), V(0, 0, 1), V(0, 0, -1), V(1, 0, 1), V(-1, 0, -1) } do
		local goal, began = floor.CFrame * (way * 40), os.clock()
		repeat
			humanoid:MoveTo(goal)
			humanoid.Jump = true
			task.wait(0.1)
			local at = onFloor()
			worst, lowest = math.max(worst, math.abs(at.X), math.abs(at.Z)), math.min(lowest, at.Y)
		until os.clock() - began > 2
	end
	humanoid:MoveTo(floor.Position)
	task.wait(1)
	report(
		worst < HALF and lowest > 0,
		`{label}: nobody gets off by jumping, {math.round(worst * 10) / 10} of {HALF} out`
	)
end

local ran, problem = pcall(function()
	for index, name in { "small", "giant", "lopsided" } do
		ask:InvokeServer("mech", name)
		task.wait(3)
		report(walk(32, 0) and walk(0, 0), `{name}: walks from the rig onto the platform, at {text(here())}`)
		if not press("Ground", index == 1) then
			continue
		end
		follow(`{name}: ride up`)
		picture(`{name}-up`)
		tryToFall(name)
		report(dock:GetAttribute("LiftUp"), `{name}: the lift waits while the pilot is on it`)
		if not press("Platform", index == 1) then
			continue
		end
		follow(`{name}: ride down`)
		report(walk(34, 0), `{name}: walks off again, at {text(here())}`)
	end

	-- Called up without anyone on it: the way in is shut meanwhile, and it comes back by itself.
	ask:InvokeServer("mech", "small")
	task.wait(3)
	walk(26, 0)
	if press("Ground") then
		local lasts = DockPlan.liftTime(dock:GetAttribute("LiftHeight"), dock:GetAttribute("LiftReach"))
		walk(0, 0, 3)
		report(here().X > 20, `the gate on the ground is shut while the lift is up, at {text(here())}`)
		local began = os.clock()
		repeat
			task.wait(0.1)
		until not dock:GetAttribute("LiftUp") or os.clock() - began > 20
		report(not dock:GetAttribute("LiftUp"), `the empty lift comes back after {math.round(os.clock() - began)} s`)
		task.wait(lasts + 1)
		report(walk(0, 0), `the gate opens again, at {text(here())}`)
	end

	-- The mech is rebuilt into a giant one while its pilot is up there.
	if press("Ground") then
		follow("small again: ride up")
		ask:InvokeServer("swap", "giant")
		task.wait(1)
		report(not dock:GetAttribute("LiftUp"), "the lift goes down when the mech is rebuilt")
		task.wait(DockPlan.liftTime(dock:GetAttribute("LiftHeight"), dock:GetAttribute("LiftReach")) + 2)
		local at = here()
		report(
			math.abs(at.X) < HALF and math.abs(at.Z) < HALF and at.Y < 8 and humanoid.Health > 0,
			`the pilot is still on it when the mech became a giant, at {text(at)}`
		)
	end
end)
if not ran then
	say(`FAIL the rides stopped: {problem}`)
end
if controls then
	controls:Enable()
end
ask:InvokeServer("ridden")
