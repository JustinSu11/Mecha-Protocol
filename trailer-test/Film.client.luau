--!nocheck
-- Only for filming, in a local copy. Put it in StarterPlayer.StarterPlayerScripts as a LocalScript.
-- In the CLIENT: workspace:SetAttribute("FilmShot", "orbit"). Shots: orbit, low, chase, wide, hud.
-- Prints FILM start <name> and FILM done <name> <frames> <slowest frame in ms>.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")
local UserInputService = game:GetService("UserInputService")
local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui")
local camera = workspace.CurrentCamera
local hidden = {}

-- Turns off every screen and every sign over a head, also ones that turn themselves on again, until show().
local function hide()
	pcall(StarterGui.SetCore, StarterGui, "TopbarEnabled", false)
	pcall(StarterGui.SetCoreGuiEnabled, StarterGui, Enum.CoreGuiType.All, false)
	UserInputService.MouseIconEnabled = false
	local function off(item)
		if item:IsA("ScreenGui") or item:IsA("BillboardGui") then
			if hidden[item] == nil then
				hidden[item] = item.Enabled
			end
			item.Enabled = false
		end
	end
	for _, root in { gui, workspace } do
		for _, item in root:GetDescendants() do
			off(item)
		end
	end
	return RunService.PreRender:Connect(function()
		for _, item in gui:GetChildren() do
			off(item)
		end
	end)
end
local function show(link)
	link:Disconnect()
	for item, was in hidden do
		if item.Parent then
			item.Enabled = was
		end
	end
	table.clear(hidden)
	UserInputService.MouseIconEnabled = true
	pcall(StarterGui.SetCoreGuiEnabled, StarterGui, Enum.CoreGuiType.All, true)
	pcall(StarterGui.SetCore, StarterGui, "TopbarEnabled", true)
end

-- The player's own mech, or else the biggest model with a number for its name near the camera.
local function target()
	local folder = workspace:FindFirstChild("Mechs")
	local own = folder and folder:FindFirstChild(tostring(player.UserId))
	if own then
		return own
	end
	for _, item in workspace:GetDescendants() do
		if item:IsA("Model") and item.Name == tostring(player.UserId) and item.PrimaryPart then
			return item
		end
	end
	return player.Character
end

-- Each shot gives eye, look point and field of view for u from 0 to 1. `at` is the mech's middle, smoothed.
local SHOTS = {
	orbit = { 6, function(u, at, size)
		local a = math.rad(-35 + 70 * u)
		return at + CFrame.Angles(0, a, 0) * Vector3.new(0, size * 0.25, -size * 2.1), at, 40
	end },
	low = { 5, function(u, at, size)
		return at + Vector3.new(size * (0.9 - 0.5 * u), -size * 0.35, -size * (2.2 - 0.6 * u)), at + Vector3.yAxis * size * 0.1, 50
	end },
	chase = { 8, function(u, at, size, facing)
		return at - facing * size * 2 + Vector3.yAxis * size * (0.9 - 0.3 * u) + facing:Cross(Vector3.yAxis) * size * 0.8, at + facing * size, 60
	end },
	wide = { 6, function(u, at, size)
		return at + Vector3.new(size * (6 - 2 * u), size * (3.2 - 0.6 * u), -size * 6), at, 45
	end },
	hud = { 10 },
}

local function run(name)
	local shot = SHOTS[name]
	if not shot then
		return print("FILM no such shot", name)
	end
	local seconds, where = shot[1], shot[2]
	local link = where and hide()
	local oldType, oldFov = camera.CameraType, camera.FieldOfView
	if where then
		camera.CameraType = Enum.CameraType.Scriptable
		task.wait(0.5)
	end
	print("FILM start", name)
	local clock, frames, slowest = 0, 0, 0
	local middle, facing
	local done = Instance.new("BindableEvent")
	RunService:BindToRenderStep("Film", Enum.RenderPriority.Last.Value, function(step)
		clock += step
		frames += 1
		if frames > 1 then
			slowest = math.max(slowest, step)
		end
		local mech = target()
		if where and mech then
			local box, extent = mech:GetBoundingBox()
			local size = math.max(extent.Y, extent.X, 10)
			local ahead = (mech.PrimaryPart and mech.PrimaryPart.CFrame or box).LookVector
			local pull = 1 - math.exp(-6 * step)
			middle = middle and middle:Lerp(box.Position, pull) or box.Position
			facing = facing and facing:Lerp(ahead, pull / 2) or ahead
			local u = math.clamp(clock / seconds, 0, 1)
			local eye, look, fov = where(u * u * (3 - 2 * u), middle, size, facing)
			camera.CameraType = Enum.CameraType.Scriptable
			camera.FieldOfView = fov
			camera.CFrame = CFrame.lookAt(eye, look)
			camera.Focus = CFrame.new(look)
		end
		if clock >= seconds then
			RunService:UnbindFromRenderStep("Film")
			done:Fire()
		end
	end)
	done.Event:Wait()
	print("FILM done", name, frames, math.round(slowest * 1000))
	if where then
		camera.CameraType, camera.FieldOfView = oldType, oldFov
		show(link)
	end
end

workspace:GetAttributeChangedSignal("FilmShot"):Connect(function()
	local name = workspace:GetAttribute("FilmShot")
	if name then
		workspace:SetAttribute("FilmShot", nil)
		run(name)
	end
end)
print("FILM ready")
