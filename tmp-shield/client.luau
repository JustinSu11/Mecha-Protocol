-- Temporary test script, only for a local copy. Watches what a player sees while server.luau tests the shield: the
-- bubble, the sounds and the HUD. Its own mech gets the target's shield on this device only, so the real HUD shows it.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local player = Players.LocalPlayer
local folder = workspace:WaitForChild("Mechs")
local target = folder:WaitForChild("ShieldTarget", 120)
if not target then
	return
end
while not workspace:GetAttribute("ShieldTestMiddle") do
	task.wait()
end
local middle = workspace:GetAttribute("ShieldTestMiddle") + Vector3.new(0, 45, 0)
RunService:BindToRenderStep("ShieldTest", Enum.RenderPriority.Last.Value, function()
	local camera = workspace.CurrentCamera
	camera.CameraType = Enum.CameraType.Scriptable
	camera.CFrame = CFrame.lookAt(middle + Vector3.new(110, 35, 130), middle)
end)

local from = os.clock()
local log = {}
local function note(text)
	local line = string.format("%.2f %s", os.clock() - from, text)
	table.insert(log, line)
	print("SHIELDTEST client", line)
end

local own = folder:FindFirstChild(tostring(player.UserId))
note(if own then "own mech found, the HUD can be tested" else "NO own mech, the HUD can't be tested")
local made = 0
workspace.ChildAdded:Connect(function(item)
	if item.Name == "ShieldBubble" then
		made += 1
	end
end)
local function bubbles()
	local count = 0
	for _, item in workspace:GetChildren() do
		if item.Name == "ShieldBubble" and (item.Position - target.PrimaryPart.Position).Magnitude < 100 then
			count += 1
		end
	end
	return count
end
workspace.Terrain.DescendantAdded:Connect(function(item)
	if item:IsA("Sound") and (item.Name == "ShieldUp" or item.Name == "ShieldBreak") then
		item.Played:Connect(function()
			note(`sound {item.Name}`)
		end)
	end
end)
local function shows(item)
	while item and item:IsA("GuiObject") do
		if not item.Visible then
			return false
		end
		item = item.Parent
	end
	return item ~= nil and (not item:IsA("ScreenGui") or item.Enabled)
end
local function hud()
	for _, item in player.PlayerGui:GetDescendants() do
		if item:IsA("TextLabel") and string.match(item.Text, "^Shield [%d,]+$") and shows(item) then
			return item.Text
		end
	end
	return "none"
end

local last = target:GetAttribute("Shield")
note(`shield {last}, bubbles {bubbles()}`)
local changes = 0
target:GetAttributeChangedSignal("Shield"):Connect(function()
	local now = target:GetAttribute("Shield")
	changes += 1
	if own then
		own:SetAttribute("InMatch", true)
		own:SetAttribute("Shield", now)
	end
	local crossed = (last > 0) ~= (now > 0) or now == 300
	last = now
	if crossed then
		task.wait(0.4)
		note(`shield {now}, now {last}: bubbles {bubbles()}, HUD "{hud()}", {made} bubbles made in {changes} changes`)
		made, changes = 0, 0
	end
end)
if own then
	own:SetAttribute("InMatch", true)
	own:SetAttribute("Shield", last)
	task.wait(1)
	note(`HUD "{hud()}"`)
end
while not workspace:GetAttribute("ShieldTestResult") do
	task.wait(0.5)
end
RunService:UnbindFromRenderStep("ShieldTest")
if own then
	own:SetAttribute("InMatch", nil)
end
workspace:SetAttribute("ShieldTestClient", table.concat(log, "\n"))
print("SHIELDTEST client DONE")
