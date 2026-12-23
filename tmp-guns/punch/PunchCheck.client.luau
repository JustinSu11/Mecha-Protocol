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
	return { mark = shown, aim = (aim - mech:GetPivot().Position).Magnitude, cost = cost }
end
