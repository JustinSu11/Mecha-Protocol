--!strict
-- Shows where the player's guns aim: a white + when at least one can reach it, and a red x when none can.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Barrel = require(Shared:WaitForChild("Barrel"))
local Parts = require(Shared:WaitForChild("Parts"))
local Trigger = require(script.Parent:WaitForChild("Trigger"))

local Crosshair = {}

-- Whether the mech has a gun or fist left, and whether any of them can reach the target.
local function check(mech: Model, target: Vector3): (boolean, boolean)
	local armed = false
	for _, block in mech:GetChildren() do
		local part = Parts.list[block.Name]
		local gun = part and part.gun
		if gun and block:IsA("BasePart") then
			armed = true
			local near = not gun.punch or (target - block.Position).Magnitude <= gun.range
			if near and Barrel.muzzle(mech, block, target) then
				return true, true
			end
		end
	end
	return armed, false
end

function Crosshair.start()
	local player = Players.LocalPlayer
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local gui = Instance.new("ScreenGui")
	gui.Name = "Crosshair"
	gui.ResetOnSpawn = false
	-- The aim spot counts from the very top of the screen.
	gui.IgnoreGuiInset = true
	local mark = Instance.new("TextLabel")
	mark.AnchorPoint = Vector2.new(0.5, 0.5)
	mark.Size = UDim2.fromOffset(32, 32)
	mark.BackgroundTransparency = 1
	mark.Font = Enum.Font.GothamBold
	mark.TextSize = 28
	mark.TextStrokeTransparency = 0.3
	mark.Visible = false
	mark.Parent = gui
	gui.Parent = player:WaitForChild("PlayerGui")

	RunService.PreRender:Connect(function()
		local mech = mechs:FindFirstChild(tostring(player.UserId))
		local spot = Trigger.aimSpot()
		mark.Visible = false
		if not spot or not mech or not mech:IsA("Model") or mech:GetAttribute("Armed") ~= true then
			return
		end
		local target = Trigger.aimPoint(mech)
		if not target then
			return
		end
		local armed, reaches = check(mech, target)
		mark.Visible = armed
		mark.Position = UDim2.fromOffset(spot.X, spot.Y)
		mark.Text = if reaches then "+" else "x"
		mark.TextColor3 = if reaches then Color3.new(1, 1, 1) else Color3.fromRGB(255, 70, 70)
	end)
end

return Crosshair
