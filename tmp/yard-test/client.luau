-- Test only, never part of the game. The player's side of the yard's test (server.luau), and the views for the pictures.
-- The speed test runs alone (speed_server.luau).
if workspace:GetAttribute("YardSpeed") then
	return
end
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Trial = ReplicatedStorage:WaitForChild("YardTrial")
local Plan = require(Trial:WaitForChild("giant_plan"))
local player = Players.LocalPlayer
local yard = workspace:WaitForChild("SoloYard")
local ask = Trial:WaitForChild("YardAsk", 600)
if not ask then
	return
end
local V = Vector3.new
local middle = yard:GetAttribute("HangarMiddle")
local function own()
	local mechs = workspace:FindFirstChild("Mechs")
	return mechs and mechs:FindFirstChild(tostring(player.UserId))
end
local function round(number)
	return math.round(number * 10) / 10
end

-- What the player sees while a match starts.
local lines, recording = {}, false
local function note(text)
	table.insert(lines, text)
end
-- Whether the loading screen hides all of the game right now.
local function isCovered()
	local glass, words =
		player.PlayerGui:FindFirstChild("LoadingGlass"), player.PlayerGui:FindFirstChild("LoadingScreen")
	return glass ~= nil and words ~= nil and glass.Enabled and words.Enabled
end
local function check(ok, text)
	note(`{if ok then "PASS" else "FAIL"} {text}`)
end
local function record()
	lines, recording = {}, true
	local coveredAt, openAt, seen = nil, nil, {}
	local began = os.clock()
	local last, jumpedAt, farthest, state = nil, nil, 0, yard:GetAttribute("LiftState")
	local since, longest = {}, {}
	since[state] = began
	while recording and os.clock() - began < 90 do
		local step = RunService.RenderStepped:Wait()
		local now = yard:GetAttribute("LiftState")
		longest[now] = math.max(longest[now] or 0, step)
		local mech, camera = own(), workspace.CurrentCamera
		local root = mech and mech.PrimaryPart
		if isCovered() then
			coveredAt = coveredAt or os.clock()
			for _, gui in player.PlayerGui:GetChildren() do
				if
					gui:IsA("ScreenGui")
					and gui.Enabled
					and gui.DisplayOrder > player.PlayerGui.LoadingScreen.DisplayOrder
				then
					for _, item in gui:GetChildren() do
						if item:IsA("GuiObject") and item.Visible and not seen[gui.Name] then
							seen[gui.Name] = true
							note(`over the loading screen lies: {gui.Name}`)
						end
					end
				end
			end
		elseif coveredAt then
			openAt = openAt or os.clock()
		end
		if now ~= state then
			state = now
			since[state] = os.clock()
			local text = `the player's side at "{state}" ({round(os.clock() - began)} s): `
			if root then
				local params = RaycastParams.new()
				params.FilterDescendantsInstances = { workspace.Mechs }
				params.FilterType = Enum.RaycastFilterType.Exclude
				local hit = workspace:Raycast(root.Position, V(0, -700, 0), params)
				local lifts = 0
				for _, lift in yard.SpawnPoints:GetChildren() do
					lifts += if lift:FindFirstChild("Platform") then 1 else 0
				end
				text ..= `camera {math.round((camera.CFrame.Position - root.Position).Magnitude)} studs from the mech, ` .. `under it {if hit
					then `{hit.Instance.Name} {math.round(hit.Distance)} studs down`
					else "NOTHING"}, ` .. `{lifts} lifts are loaded, the arena's edge {if workspace:Raycast(
						yard:GetAttribute("Middle") + V(yard:GetAttribute("ArenaApothem") - 900, 300, 0),
						V(0, -400, 0)
					)
					then "too"
					else "not"}`
			else
				text ..= "NO MECH on this device"
			end
			note(text)
		end
		if root then
			if last and (root.Position - last).Magnitude > 3000 then
				jumpedAt = os.clock()
				check(isCovered(), "the loading screen hides the jump to the arena")
				note(
					`the player's side sees the mech jump {round(jumpedAt - (since.Loading or jumpedAt))} s after the start of "Loading"`
				)
			end
			last = root.Position
			if state == "Launching" then
				farthest = math.max(farthest, (camera.CFrame.Position - root.Position).Magnitude)
			end
		end
		if state == "Raised" and since.Launching and os.clock() - since.Raised > 0.2 then
			break
		end
	end
	check(
		coveredAt ~= nil and since.Loading ~= nil and coveredAt - since.Loading < 0.7,
		`the loading screen comes {if coveredAt and since.Loading
			then `{round(coveredAt - since.Loading)} s after "Loading"`
			else "NEVER"}`
	)
	check(
		openAt ~= nil and since.Launching ~= nil and math.abs(openAt - since.Launching) < 0.5,
		`the loading screen goes away {if openAt and since.Launching
			then `{round(openAt - since.Launching)} s after "Launching"`
			else "NEVER"}`
	)
	note(`the camera is at most {math.round(farthest)} studs from the mech on the way up`)
	for name, seconds in longest do
		note(`the longest frame during "{name}" takes {math.round(seconds * 1000)} ms`)
	end
	recording = false
end

RunService.RenderStepped:Connect(function(step)
	if step > 0.12 then
		print(`YARDTEST SLOW frame of {math.round(step * 1000)} ms, lifts "{yard:GetAttribute("LiftState")}"`)
	end
end)
ask.OnClientInvoke = function(what, value)
	if what == "record" then
		task.spawn(record)
	elseif what == "told" then
		local began = os.clock()
		while recording and os.clock() - began < 5 do
			task.wait(0.1)
		end
		return lines
	elseif what == "fight" then
		return ReplicatedStorage:WaitForChild("Fight"):InvokeServer(value)
	elseif what == "jump" then
		local mech = own()
		if mech and mech.PrimaryPart then
			mech:PivotTo(mech:GetPivot() + value)
		end
	elseif what == "fire" then
		-- As if the player held the trigger and kept looking at it.
		local fire = ReplicatedStorage:WaitForChild("Fire")
		local mech = own()
		local block = value and value.PrimaryPart
		if not mech or not block then
			return false
		end
		for _, part in value:GetChildren() do
			if part:IsA("BasePart") and part:GetAttribute("Index") then
				block = part
				break
			end
		end
		RunService:BindToRenderStep("YardAim", Enum.RenderPriority.Camera.Value - 1, function()
			local camera = workspace.CurrentCamera
			if block.Parent then
				camera.CFrame = CFrame.lookAt(camera.CFrame.Position, block.Position)
			end
		end)
		task.wait(1.5)
		local press = math.round(os.clock() * 10)
		local began = os.clock()
		while os.clock() - began < 8 and block.Parent do
			fire:FireServer(block.Position, press, block, Vector3.zero)
			task.wait(0.1)
		end
		fire:FireServer()
		RunService:UnbindFromRenderStep("YardAim")
	end
	return true
end

-- Where the camera stands and what it looks at: in the axes of a bay, x to the right, z away from the middle of the hangar.
local EYE = 190
local VIEWS = {
	{ 1, V(0, 1500, 3000), V(0, 0, -300) }, -- the whole yard from under the dome
	{ 1, V(0, EYE, 2900), V(0, 120, 0) }, -- out of a gate to the stage
	{ 1, V(700, 260, 2100), V(-200, 200, 3400) }, -- at the gates
	{ 1, V(0, 72, 290), V(0, 200, 1600) }, -- a pilot on the stage
	{ 3, V(260, EYE, 1000), V(-500, 60, 1700) }, -- the road and the targets
	{ 1, V(0, 330, 2300), V(0, 60, 900) }, -- behind a big mech
	{ 5, V(0, 40, 3900), V(0, 120, 2000) }, -- a pilot in the hall, looking out through the gate
	{ 1, V(0, 5200, 60), V(0, 0, 0) }, -- straight down
}
local shown = 0
RunService:BindToRenderStep("YardView", Enum.RenderPriority.Last.Value, function()
	local index = workspace:GetAttribute("YardView") or 0
	local camera = workspace.CurrentCamera
	if VIEWS[index] and typeof(middle) == "Vector3" then
		local bay = CFrame.new(middle) * CFrame.Angles(0, math.rad(Plan.turn(VIEWS[index][1])), 0)
		camera.CameraType = Enum.CameraType.Scriptable
		camera.CFrame = CFrame.lookAt(bay * VIEWS[index][2], bay * VIEWS[index][3])
	elseif index == 9 then
		-- The player's own lift, as the pilot of a tall mech beside it sees it.
		local mech = own()
		local root = mech and mech.PrimaryPart
		if root then
			local at = V(root.Position.X, yard:GetAttribute("Middle").Y, root.Position.Z)
			camera.CameraType = Enum.CameraType.Scriptable
			camera.CFrame = CFrame.lookAt(at + V(620, 420, 520), at)
		end
	elseif shown ~= 0 then
		camera.CameraType = Enum.CameraType.Custom
	end
	shown = index
end)
-- How fast this device draws each view, only as a hint: other windows run beside it.
workspace:GetAttributeChangedSignal("YardView"):Connect(function()
	local index = workspace:GetAttribute("YardView") or 0
	task.wait(4)
	local frames, sum = 0, 0
	while sum < 5 do
		sum += RunService.RenderStepped:Wait()
		frames += 1
	end
	if workspace:GetAttribute("YardView") == index then
		print(`YARDTEST view {index}: about {math.round(frames / sum)} frames a second`)
	end
end)
