--!nonstrict
-- Test only, never part of the game. On the player's side it starts the game's own Pilot (which brings the camera),
-- Walk and effects, flies one mech of each kind with virtual keys, prints what a player would see, and shows the views
-- for the pictures. The server (server.luau) builds the mechs.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
if not workspace:GetAttribute("FlyTrial") then
	return
end
local player = Players.LocalPlayer
local Client = script.Parent:WaitForChild("Client")
local MechDrive = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("MechDrive"))

local function say(text)
	print("FLYTEST pilot: " .. text)
end
local function one(n)
	return string.format("%.1f", n)
end

local STARTS =
	{ "MouseLock", "Pilot", "Walk", "ThrusterFlames", "HoverDust", "ShowpiecePlayer", "PartAuras", "GradeEffects" }
for _, name in STARTS do
	task.spawn(function()
		local ok, problem = pcall(function()
			require(Client:WaitForChild(name)).start()
		end)
		if not ok then
			say(`FAIL | the client can't start {name} | {problem}`)
		end
	end)
end

-- Views: the server sets ViewFrom and ViewAt.
local hidden = {}
local viewing = false
RunService:BindToRenderStep("FlyView", Enum.RenderPriority.Last.Value + 10, function()
	local from, at = workspace:GetAttribute("ViewFrom"), workspace:GetAttribute("ViewAt")
	local camera = workspace.CurrentCamera
	if not from then
		if viewing then
			viewing = false
			camera.CameraType = Enum.CameraType.Custom
			for gui in hidden do
				gui.Enabled = true
			end
			table.clear(hidden)
		end
		return
	end
	viewing = true
	for _, gui in player.PlayerGui:GetChildren() do
		if gui:IsA("ScreenGui") and gui.Enabled then
			hidden[gui] = true
			gui.Enabled = false
		end
	end
	camera.CameraType = Enum.CameraType.Scriptable
	camera.FieldOfView = 40
	camera.CFrame = CFrame.lookAt(from, at)
	camera.Focus = CFrame.new(at)
end)

local ask = ReplicatedStorage:WaitForChild("FlyPilot", 900)
if not ask then
	return
end
while workspace:GetAttribute("FlyPhase") ~= "pilot" do
	task.wait(0.5)
end
local floor = workspace:GetAttribute("FlyFloor")
local mechs = workspace:WaitForChild("Mechs")

local made, input = pcall(function()
	return UserInputService:CreateVirtualInput()
end)
if not made then
	say(`FAIL | no virtual input, so the keys can't be pressed from here | {input}`)
	ask:FireServer("done")
	return
end
local Keys = Enum.KeyCode
local function key(code, down)
	local ok, problem = pcall(function()
		input:SendKey(down, code)
	end)
	if not ok then
		say(`FAIL | SendKey {code.Name} | {problem}`)
	end
end

-- What is watched in every frame while a mech is flown.
local mech, root = nil, nil
local seen
local function reset()
	seen = { turn = 0, shift = 0, low = math.huge, high = -math.huge, jumps = 0, frames = 0 }
end
reset()
local last
RunService:BindToRenderStep("FlySample", Enum.RenderPriority.Last.Value + 1, function(seconds)
	local camera = workspace.CurrentCamera
	if not root or not root.Parent or not camera then
		last = nil
		return
	end
	local now = {
		look = camera.CFrame.LookVector,
		offset = camera.CFrame.Position - root.Position,
		at = root.Position,
	}
	seen.frames += 1
	if last then
		seen.turn = math.max(seen.turn, math.deg(math.acos(math.clamp(now.look:Dot(last.look), -1, 1))))
		seen.shift = math.max(seen.shift, (now.offset - last.offset).Magnitude)
		if (now.at - last.at).Magnitude > 200 * seconds + 15 then
			seen.jumps += 1
		end
	end
	local point = camera:WorldToViewportPoint(root.Position)
	local share = point.Y / camera.ViewportSize.Y
	seen.low, seen.high = math.min(seen.low, share), math.max(seen.high, share)
	last = now
end)
local function camera()
	return `camera: turns {one(seen.turn)} deg and moves {one(seen.shift)} studs against the mech in one frame at most, mech between {one(
		seen.low * 100
	)}% and {one(seen.high * 100)}% down the screen, mech snapped {seen.jumps} times`
end

local function feet()
	return root.Position.Y - mech:GetAttribute("Height") - floor
end
local function speed(seconds)
	local from, began = root.Position, os.clock()
	task.wait(seconds)
	local moved = root.Position - from
	local took = os.clock() - began
	return Vector3.new(moved.X, 0, moved.Z).Magnitude / took, moved.Y / took
end
-- How fast the fans of the mech turn, in radians per second, or nothing if it has none.
local function blades()
	local holds = {}
	for _, block in mech:GetChildren() do
		local link = block:FindFirstChild("Fan1")
		if link and link:IsA("ObjectValue") and link.Value then
			table.insert(holds, link.Value)
		end
	end
	if #holds == 0 then
		return "no Fan pieces"
	end
	local hold = holds[1]
	local function angle()
		local _, y = hold.C0:ToOrientation()
		return y
	end
	local was, total, began = angle(), 0, os.clock()
	while os.clock() - began < 1 do
		RunService.RenderStepped:Wait()
		local now = angle()
		total += math.abs((now - was + math.pi) % (2 * math.pi) - math.pi)
		was = now
	end
	return `{one(total / (os.clock() - began))} rad/s on {#holds} parts`
end
-- How the body leans, seen from the mech: degrees to the right, and degrees to the front.
local function leaning()
	local bounce = root:FindFirstChild("Bounce")
	if not bounce then
		return "no body"
	end
	local up = bounce.Transform.UpVector
	return `{one(math.deg(math.asin(math.clamp(up.X, -1, 1))))} deg right, {one(
		math.deg(math.asin(math.clamp(-up.Z, -1, 1)))
	)} deg forward`
end
-- Whether the touch button is shown. It keeps its Visible also without a touch screen.
local function sinkButton()
	local gui = player.PlayerGui:FindFirstChild("PilotButtons")
	local button = gui and gui:FindFirstChild("Sink", true)
	return if button then `Sink button {if button.Visible then "shown" else "hidden"}` else "no Sink button"
end
local function pitch()
	return math.deg(math.asin(math.clamp(workspace.CurrentCamera.CFrame.LookVector.Y, -1, 1)))
end
-- Moves the mouse until the view looks `goal` degrees up. Returns what it got.
local function aim(goal)
	for _ = 1, 150 do
		local off = goal - pitch()
		if math.abs(off) < 1.5 then
			break
		end
		input:SendMouseDelta(Vector2.new(0, -math.clamp(off * 2, -20, 20)))
		RunService.RenderStepped:Wait()
	end
	return pitch()
end
local function click()
	pcall(function()
		local at = workspace.CurrentCamera.ViewportSize / 2
		input:SendMouseButton(at, Enum.UserInputType.MouseButton1, true)
		task.wait(0.1)
		input:SendMouseButton(at, Enum.UserInputType.MouseButton1, false)
	end)
end

local function run(kind)
	say(`--- {kind}`)
	ask:FireServer(kind)
	local name = tostring(player.UserId)
	local ends = os.clock() + 20
	repeat
		task.wait(0.2)
		mech = mechs:FindFirstChild(name)
		root = mech and mech.PrimaryPart
	until root and mech:GetAttribute("Piloted") and #mech:GetChildren() > 3 or os.clock() > ends
	if not root then
		say(`FAIL | {kind} | the mech never arrived`)
		return
	end
	task.wait(4)
	click()
	task.wait(1)
	local rest = feet()
	say(
		`{kind} at rest: feet {one(rest)}, flying {MechDrive.isFlying(mech)}, {sinkButton()}, blades {blades()}, camera type {workspace.CurrentCamera.CameraType.Name}`
	)
	reset()
	task.wait(2)
	say(`{kind} standing still, {camera()}`)

	key(Keys.Space, true)
	task.wait(0.1)
	key(Keys.Space, false)
	local top, flew = feet(), false
	local began = os.clock()
	while os.clock() - began < 3 do
		top, flew = math.max(top, feet()), flew or MechDrive.isFlying(mech)
		task.wait()
	end
	say(`{kind} tap of Space: up to {one(top)}, flew {flew}`)

	reset()
	key(Keys.Space, true)
	task.wait(2)
	local _, up = speed(2)
	say(
		`{kind} Space held: rises {one(up)} studs/s (Fly {one(mech:GetAttribute("Fly"))}), flying {MechDrive.isFlying(
			mech
		)}, Lifting {mech:GetAttribute("Lifting") == true}, {sinkButton()}`
	)
	if not MechDrive.isFlying(mech) then
		say(`FAIL | {kind} | Space did not take it off (virtual keys may not reach the game)`)
	end
	say(`{kind} climbing, {camera()}`)
	key(Keys.Space, false)
	say(`{kind} in the air: blades {blades()}`)
	task.wait(1.5)
	local held = feet()
	reset()
	task.wait(4)
	say(`{kind} let go: height changes {one(feet() - held)} in 4 s, body leans {leaning()}`)
	say(`{kind} hovering, {camera()}`)

	reset()
	key(Keys.W, true)
	task.wait(2)
	local forward = speed(2)
	say(`{kind} W: {one(forward)} studs/s (AirSpeed {one(mech:GetAttribute("AirSpeed"))}), body leans {leaning()}`)
	say(`{kind} flying ahead, {camera()}`)
	key(Keys.W, false)
	task.wait(1.5)
	for _, side in { Keys.A, Keys.D } do
		key(side, true)
		task.wait(1.5)
		local across = speed(1)
		say(`{kind} {side.Name}: {one(across)} studs/s, body leans {leaning()}`)
		key(side, false)
		task.wait(1)
	end

	reset()
	local faced = root.CFrame.LookVector
	key(Keys.W, true)
	local most = "0"
	for frame = 1, 120 do
		input:SendMouseDelta(Vector2.new(6, 0))
		RunService.RenderStepped:Wait()
		if frame == 90 then
			most = leaning()
		end
	end
	local turned = math.deg(math.acos(math.clamp(faced:Dot(root.CFrame.LookVector), -1, 1)))
	key(Keys.W, false)
	say(`{kind} mouse to the right while flying: mech turned {one(turned)} deg, body leans {most}`)
	say(`{kind} turning, {camera()}`)
	task.wait(1.5)

	if mech:GetAttribute("Glides") then
		for _, goal in { 25, -25 } do
			local got = aim(goal)
			reset()
			key(Keys.W, true)
			task.wait(1)
			local across, rising = speed(1.5)
			key(Keys.W, false)
			say(
				`{kind} view {one(got)} deg and W: {one(across)} studs/s along, {one(rising)} up, so {one(
					math.deg(math.atan2(rising, across))
				)} deg`
			)
			say(`{kind} along the view, {camera()}`)
			task.wait(1.5)
		end
		aim(-12)
	end

	if feet() < 100 then
		key(Keys.Space, true)
		task.wait(3)
		key(Keys.Space, false)
		task.wait(1)
	end
	reset()
	local high = feet()
	key(Keys.LeftShift, true)
	task.wait(1)
	local _, down = speed(0.7)
	began = os.clock()
	while MechDrive.isFlying(mech) and os.clock() - began < 25 do
		task.wait()
	end
	task.wait(0.5)
	local landed = not MechDrive.isFlying(mech)
	say(
		`{kind} Shift from {one(high)}: down {one(-down)} studs/s, landed {landed}, feet {one(feet())}, {sinkButton()}, crouched {one(
			MechDrive.crouchDepth(mech)
		)}`
	)
	key(Keys.LeftShift, false)
	task.wait(2)
	say(`{kind} after landing: feet {one(feet())} (was {one(rest)}), blades {blades()}`)
	say(`{kind} landing, {camera()}`)
end

local kinds = { "smallThruster", "twoRotor", "smallPlane", "mixed", "legsRotors" }
if workspace:GetAttribute("FlySkip") then
	kinds = { "fourRotor" }
end
for _, kind in kinds do
	local ok, problem = xpcall(run, debug.traceback, kind)
	if not ok then
		say(`FAIL | {kind} stopped | {problem}`)
	end
	for _, code in { Keys.Space, Keys.W, Keys.A, Keys.D, Keys.LeftShift } do
		key(code, false)
	end
	mech, root = nil, nil
	ask:FireServer()
	task.wait(3)
end
ask:FireServer("done")
