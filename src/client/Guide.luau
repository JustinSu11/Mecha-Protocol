--!strict
-- The prompts of a new player's first fight, and the marker that shows where to go. The server decides the step.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local FirstFight = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("FirstFight"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local Trigger = require(script.Parent:WaitForChild("Trigger"))
local Ui = require(script.Parent:WaitForChild("Ui"))

local Guide = {}

-- The marker's size in pixels, and how far above the spot it floats, in studs.
local SIZE, ABOVE = 22, 70
-- The crosshair is on the target when it points this close to the target's middle, in studs.
local ON_TARGET = 70

local hasAimed = false

local function readStage(): FirstFight.Stage?
	local stage = Players.LocalPlayer:GetAttribute("Guide")
	if
		stage == "Walk"
		or stage == "Aim"
		or stage == "Break"
		or stage == "Repair"
		or stage == "Crate"
		or stage == "Airlock"
	then
		return stage
	end
	return nil
end

local function readInput(): FirstFight.Input
	local input = UserInputService.PreferredInput
	if input == Enum.PreferredInput.KeyboardAndMouse then
		return "Keys"
	end
	return if input == Enum.PreferredInput.Touch then "Touch" else "Gamepad"
end

local function findMech(name: string): Model?
	local mechs = workspace:FindFirstChild("Mechs")
	local mech = mechs and mechs:FindFirstChild(name)
	return if mech and mech:IsA("Model") then mech else nil
end

-- The step the player is at and what to tell them, or nothing outside of a first fight. Call it often.
function Guide.read(): (FirstFight.Stage?, string)
	local stage = readStage()
	if not stage then
		return nil, ""
	end
	local id = Players.LocalPlayer.UserId
	local own, target = findMech(tostring(id)), findMech(`Target{id}`)
	local isPiloting = own ~= nil and own:GetAttribute("Piloted") == true
	if stage ~= "Aim" then
		hasAimed = false
	elseif own and target and not hasAimed then
		local point = Trigger.aimPoint(own)
		hasAimed = point ~= nil and (point - target:GetPivot().Position).Magnitude < ON_TARGET
	end
	return stage,
		FirstFight.prompt(stage, {
			input = readInput(),
			isPiloting = isPiloting,
			hasAimed = hasAimed,
			isRepairing = own ~= nil and own:GetAttribute("Repairing") == true,
		})
end

function Guide.skip()
	local ask = ReplicatedStorage:FindFirstChild("SkipFirstFight")
	if ask and ask:IsA("RemoteEvent") then
		ask:FireServer()
	end
end

function Guide.start()
	local player = Players.LocalPlayer
	local gui = Instance.new("ScreenGui")
	gui.Name = "GuideMarker"
	gui.IgnoreGuiInset = true
	gui.ResetOnSpawn = false
	local marker = Instance.new("Frame")
	marker.AnchorPoint = Vector2.new(0.5, 0.5)
	marker.Size = UDim2.fromOffset(SIZE, SIZE)
	marker.Rotation = 45
	marker.BackgroundColor3 = Ui.colors.hazard
	marker.BorderSizePixel = 0
	marker.Visible = false
	Ui.stroke(marker, Ui.colors.ink, 3)
	marker.Parent = gui
	gui.Parent = player:WaitForChild("PlayerGui")
	RunService.PreRender:Connect(function()
		local at, camera = player:GetAttribute("GuideAt"), workspace.CurrentCamera
		if typeof(at) ~= "Vector3" or not camera or HangarMenu.isOpen() then
			marker.Visible = false
			return
		end
		local seen = camera:WorldToViewportPoint(at + Vector3.yAxis * ABOVE)
		local screen = camera.ViewportSize
		local x, y = FirstFight.markerAt(seen.X, seen.Y, seen.Z, screen.X, screen.Y)
		marker.Position = UDim2.fromOffset(x, y)
		marker.Visible = true
	end)
end

return Guide
