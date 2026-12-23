-- Test only, never in the repo's src. A LocalScript in StarterPlayer.StarterPlayerScripts, next to PunchCheck.server.luau.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local player = Players.LocalPlayer
local Client = player:WaitForChild("PlayerScripts"):WaitForChild("Client")
local Trigger = require(Client:WaitForChild("Trigger"))
local Shared = ReplicatedStorage:WaitForChild("Shared")
local found = Shared:FindFirstChild("PunchReach")
local PunchReach = found and require(found)
local ask = ReplicatedStorage:WaitForChild("PunchCheck")
local fire = ReplicatedStorage:WaitForChild("Fire")
local mechs = workspace:WaitForChild("Mechs")
-- Far above the presses of the real button.
local press = 1e6

-- What the crosshair shows: "ticks", "red X" or "hidden".
local function mark(): string
	local gui = player.PlayerGui:FindFirstChild("Crosshair")
	local whole = gui and gui:FindFirstChildWhichIsA("Frame")
	if not whole or not whole.Visible then
		return "hidden"
	end
	for _, item in whole:GetDescendants() do
		if item:IsA("Frame") and item.Rotation == 45 then
			return if item.Parent.Visible then "red X" else "ticks"
		end
	end
	return "?"
end

-- Every change of the crosshair and of what PunchReach finds, in ms since the enemy arrived here.
local worst = 0
local seen, since, last, frames = {}, os.clock(), "", 0
mechs.ChildAdded:Connect(function(child)
	if child.Name == "PunchTarget" then
		seen, since, last, frames, worst = {}, os.clock(), "", 0, 0
	end
end)
local function summary(): string
	return `{table.concat(seen, ", ")} ({frames} frames)`
end
local label = Instance.new("TextLabel")
label.Size, label.Position = UDim2.fromOffset(330, 26), UDim2.fromOffset(10, 200)
label.TextSize, label.TextColor3, label.BackgroundColor3 = 18, Color3.new(1, 1, 1), Color3.new()
local gui = Instance.new("ScreenGui")
gui.Name, gui.ResetOnSpawn = "PunchClock", false
label.Parent = gui
gui.Parent = player:WaitForChild("PlayerGui")
game:GetService("RunService").PreRender:Connect(function()
	local mech = mechs:FindFirstChild(tostring(player.UserId))
	if not mech then
		return
	end
	frames += 1
	local finds, lands = 0, 0
	local aim = Trigger.aimPoint(mech)
	for _, arm in mech:GetChildren() do
		if arm.Name == "JunkFist" then
			lands = math.max(lands, arm:GetAttribute("PunchLands") or 0)
			local start = os.clock()
			if PunchReach and aim and PunchReach.find(mech, arm, aim) then
				finds += 1
			end
			worst = math.max(worst, (os.clock() - start) * 1000)
		end
	end
	local now = `{mark()}/{finds} arms`
	if now ~= last then
		last = now
		if #seen < 12 then
			table.insert(seen, `{math.round((os.clock() - since) * 1000)}ms {now}`)
		end
	end
	local swing = workspace:GetServerTimeNow() - (lands - 0.3)
	label.Text = if swing < 1.5 then string.format("punch started %.2f s ago", swing) else "no punch"
end)

-- For the pictures from the side: the camera goes there, the aim stays where the pilot had it.
local aimPoint = Trigger.aimPoint
workspace:GetAttributeChangedSignal("PunchSide"):Connect(function()
	local run = game:GetService("RunService")
	run:UnbindFromRenderStep("PunchSide")
	Trigger.aimPoint = aimPoint
	local away = workspace:GetAttribute("PunchSide")
	local mech = mechs:FindFirstChild(tostring(player.UserId))
	if typeof(away) ~= "Vector3" or not mech then
		return
	end
	local held = aimPoint(mech)
	Trigger.aimPoint = function()
		return held
	end
	local camera = workspace.CurrentCamera
	local look = (camera.CFrame.LookVector * Vector3.new(1, 0, 1)).Unit
	local middle = mech:GetPivot().Position + look * 35
	local from = CFrame.lookAlong(middle, look) * away
	run:BindToRenderStep("PunchSide", Enum.RenderPriority.Last.Value + 1, function()
		camera.CFrame = CFrame.lookAt(from, middle)
	end)
end)
workspace:GetAttributeChangedSignal("PunchTap"):Connect(function()
	local mech = mechs:FindFirstChild(tostring(player.UserId))
	press += 1
	fire:FireServer(Trigger.aimPoint(mech), press)
	task.wait(0.1)
	fire:FireServer()
end)

ask.OnClientInvoke = function(what: string, name: string?)
	local camera = workspace.CurrentCamera
	if what == "look" then
		return (camera.CFrame.LookVector * Vector3.new(1, 0, 1)).Unit
	end
	local mech = mechs:FindFirstChild(tostring(player.UserId))
	local shown, aim = mark(), Trigger.aimPoint(mech)
	workspace:SetAttribute("PunchCase", name)
	local cost = 0
	local arm = mech:FindFirstChild("JunkFist")
	if PunchReach and arm then
		local start = os.clock()
		for _ = 1, 200 do
			PunchReach.find(mech, arm, aim)
		end
		cost = (os.clock() - start) / 200 * 1000
	end
	press += 1
	for _ = 1, if what == "tap" then 1 else 15 do
		fire:FireServer(Trigger.aimPoint(mech), press)
		task.wait(0.1)
	end
	fire:FireServer()
	return { worst = worst, log = summary(), mark = shown, aim = (aim - mech:GetPivot().Position).Magnitude, cost = cost }
end
