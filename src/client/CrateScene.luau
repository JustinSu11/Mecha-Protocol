--!strict
-- Drops a crate into the player's dock and breaks it open. The server has already decided what is inside, and the
-- light in the cracks always shows the true grade.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Crates = require(Shared:WaitForChild("Crates"))
local Grades = require(Shared:WaitForChild("Grades"))

local CrateScene = {}

-- Seconds for each step. What is left of Crates.OPENING_TIME shows the open crate.
local FALL, WAIT, SPLIT = 0.6, 0.9, 0.6
local FALL_FROM = 120
-- How far each shell moves to the side, in studs.
local SPREAD = 16
-- How far below the mech to look for the dock's deck.
local DECK_BELOW = 20

-- The three pieces of a crate, or nothing if the model isn't complete.
local function shellsOf(crate: Model): (Model?, Model?)
	local left, right = crate:FindFirstChild("Left"), crate:FindFirstChild("Right")
	if left and left:IsA("Model") and right and right:IsA("Model") then
		return left, right
	end
	return nil, nil
end

local function hide(mech: Model, hidden: boolean)
	for _, piece in mech:GetDescendants() do
		if piece:IsA("BasePart") then
			piece.LocalTransparencyModifier = if hidden then 1 else 0
		end
	end
end

-- Plays the opening and returns when it is over, skipped or interrupted. Shows nothing if the mech isn't in its dock
-- or the crate's model isn't there.
function CrateScene.play(id: string, grade: number)
	local player, camera = Players.LocalPlayer, workspace.CurrentCamera
	local mechs, models = workspace:FindFirstChild("Mechs"), ReplicatedStorage:FindFirstChild("CrateModels")
	local mech = mechs and mechs:FindFirstChild(tostring(player.UserId))
	local source = models and models:FindFirstChild(id)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not camera or not mech or not mech:IsA("Model") or not source or not source:IsA("Model") then
		return
	end
	if not character or not humanoid or mech:GetAttribute("Piloted") == true then
		return
	end
	local crate = source:Clone()
	local left, right = shellsOf(crate)
	if not left or not right then
		crate:Destroy()
		return
	end
	local color = Color3.fromHex(Grades.colors[grade])
	for _, piece in crate:GetDescendants() do
		if piece:IsA("BasePart") then
			piece.Anchored = true
			piece.CanCollide = false
			if piece.Name == "Cracks" then
				piece.Color = color
			end
		end
	end

	-- The crate takes the mech's place, with its front toward the player.
	local box, size = mech:GetBoundingBox()
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = { mech, character }
	params.RespectCanCollide = true
	local deck = workspace:Raycast(box.Position, -Vector3.yAxis * (size.Y / 2 + DECK_BELOW), params)
	local floor = if deck then deck.Position else box.Position - Vector3.yAxis * size.Y / 2
	local toPlayer = (character:GetPivot().Position - floor) * Vector3.new(1, 0, 1)
	local front = if toPlayer.Magnitude > 1 then toPlayer.Unit else Vector3.zAxis
	local landed = CFrame.lookAlong(floor, front)
	local leftOffset = crate:GetPivot():ToObjectSpace(left:GetPivot())
	local rightOffset = crate:GetPivot():ToObjectSpace(right:GetPivot())
	local crateSize = crate:GetExtentsSize()
	local middle = floor + Vector3.yAxis * crateSize.Y / 2

	local gui = Instance.new("ScreenGui")
	gui.Name = "CrateScene"
	gui.DisplayOrder = 10
	gui.IgnoreGuiInset = true
	gui.ResetOnSpawn = false
	local skip = Instance.new("TextButton")
	skip.Size = UDim2.fromScale(1, 1)
	skip.BackgroundTransparency = 1
	skip.TextColor3 = Color3.new(1, 1, 1)
	skip.TextStrokeTransparency = 0.5
	skip.Font = Enum.Font.GothamBold
	skip.TextSize = 18
	skip.TextYAlignment = Enum.TextYAlignment.Bottom
	skip.Text = "Tap anywhere to skip\n"
	skip.Parent = gui
	local skipped = false
	skip.Activated:Connect(function()
		skipped = true
	end)

	-- This also closes the hangar windows, and keeps the builder and the rig from taking the camera.
	ProximityPromptService.Enabled = false
	camera.CameraType = Enum.CameraType.Scriptable
	local away = front * (crateSize.Magnitude + SPREAD) + Vector3.yAxis * crateSize.Y * 0.4
	camera.CFrame = CFrame.lookAt(middle + away, middle)
	hide(mech, true)
	crate:PivotTo(landed + Vector3.yAxis * FALL_FROM)
	crate.Parent = workspace
	gui.Parent = player:WaitForChild("PlayerGui")

	local started = os.clock()
	while not skipped and mech.Parent and mech:GetAttribute("Piloted") ~= true and humanoid.Health > 0 do
		local now = os.clock() - started
		if now >= Crates.OPENING_TIME then
			break
		end
		local fallen = math.min(now / FALL, 1)
		crate:PivotTo(landed + Vector3.yAxis * FALL_FROM * (1 - fallen * fallen))
		local open = math.clamp((now - FALL - WAIT) / SPLIT, 0, 1)
		if open > 0 then
			-- Fast at first, then slower.
			local side = SPREAD * (1 - (1 - open) ^ 3)
			left:PivotTo(landed * CFrame.new(-side, 0, 0) * leftOffset)
			right:PivotTo(landed * CFrame.new(side, 0, 0) * rightOffset)
		end
		RunService.PreRender:Wait()
	end

	crate:Destroy()
	gui:Destroy()
	hide(mech, false)
	camera.CameraType = Enum.CameraType.Custom
	ProximityPromptService.Enabled = true
end

return CrateScene
